"""One self-contained GLB, shared meshes, a downstream camera, moving figures and boats."""
from pathlib import Path
import math, json,struct
from math import sin,cos
import numpy as np
from scipy.interpolate import PchipInterpolator
from ground import H,wet
out=Path('Changjiang.glb')
folder=Path('demo/cache')
# The aim follows a smoothed watercourse at altitude. Drop into the
# river at specific moorings, retaining the true bank coordinates.
from scipy.ndimage import gaussian_filter1d
xy=gaussian_filter1d(np.load(folder/'route.npy'),39.,axis=0,mode='nearest')
# Seconds, route sample, target height, orbit radius, yaw, pitch, optional east & south
K=[
(0,0,6,64,1.55,.29,-3351,635),(5,48,13,152,1.8,.45),
(32,1331,12,151,2.11,.44),(63,2850,13,156,1.64,.49),
(68,3066,9,87,1.08,.39,-1457,-373),(72,3104,4,46,1.52,.238,-1423,-359),
(77,3107,3.12,39,1.61,.21,-1419,-359),(82,3210,12,138,1.73,.43),
(95,3881,9,142,2.05,.49),(108,4454,8,168,2.32,.54),
(124,5230,7,129,1.78,.37),(128,5294,4.2,49,1.12,.214,-95,366),
(133,5300,4,43,1.46,.181,-92,366),(138,5400,7,132,2,.43),
(152,6080,7,113,3.56,.42),(156,6164,3.44,44,3.67,.21,373,-153),
(160,6170,3.52,39,3.93,.183,375,-153),(164,6260,8,148,3.31,.45),
(181,7100,6,110,1.42,.39),(186,7184,3,46,.69,.275,1071,189),
(192,7192,2.68,30,.34,.201,1081,187),(197,7270,9,145,.71,.428),
(207,7722,9,158,1.49,.483),(224,8490,7,139,2.51,.436),
(232,8873,6,89,2.82,.298,2080,-844),(237,9090,8,127,2.54,.46),
(241,9171,4.2,52,2.5,.214,2347,-900),(246,9176,4.1,44,2.83,.168,2352,-899),
(251,9320,8,153,2.31,.426),(262,9846,8,164,2.1,.49),
(271,10270,6,143,1.57,.329),(278,10394,3.58,85,2.09,.13,3261,-501),
(286,10518,6,130,1.7,.33),(295,10618,9,176,1.34,.405),(300,10685,8,167,1.62,.251,3562,-427)]
R=[]
for i,(t,j,h,d,a,b,*pin) in enumerate(K):
 if i:
    t0,j0,h0,d0,a0,b0,*_=K[i-1]
    if j-j0>180:
        # Survey the bends at a much finer interval than the stop list.
        for r in range(j0+58,j-40,58):
            w=(r-j0)/(j-j0)
            x,z=xy[r]
            R.append([t0+w*(t-t0),x,h0+w*(h-h0),z,d0+w*(d-d0),a0+w*(a-a0),b0+w*(b-b0)])
 x,z=pin or xy[j]
 R.append([t,x,h,z,d,a,b])
R=np.array(R)
P=PchipInterpolator(R[:,0],R[:,1:])
def trip(t):return P(t)
def quat(y,x):
 sy,cy=sin(y/2),cos(y/2);sx,cx=sin(x/2),cos(x/2)
 return [cy*sx,sy*cx,-sy*sx,cy*cx]
def camera(t):
    x,y,z,d,a,b=trip(t)
    return [x+d*sin(a)*cos(b),y+d*sin(b),z+d*cos(a)*cos(b)],quat(a,-b)
def main():
    objects=json.loads((folder/'objects.json').read_text())
    src=np.load(folder/'library.npz')
    array=bytearray();vias=[];attrs=[];primitives=[];nodes=[]
    def push(k,v):k.append(v);return len(k)-1
    def view(b,**kw):
        p=push(vias,dict(buffer=0,byteLength=len(b),byteOffset=len(array),**kw))
        array.extend(b);array.extend(b'\0'*(-len(array)%4))
        return p
    def accessor(v,ty,n,code=5126,**kw):
        return push(attrs,dict(bufferView=v,componentType=code,type=ty,count=n,**kw))
    def positions(p):
        v=view(p.astype('<f4').tobytes(),target=34962)
        return accessor(v,'VEC3',len(p),min=p.min(0).tolist(),max=p.max(0).tolist())
    def indices(f):
        size=f.max()>65535
        v=view(f.astype('<u4' if size else '<u2').tobytes(),target=34963)
        return accessor(v,'SCALAR',f.size,5125 if size else 5123)
    def colors(rgb):
        c=rgb.astype('f4')/255
        c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
        ca=np.full((len(c),4),65535,'<u2')
        ca[:,:3]=np.rint(65535*c)
        return accessor(view(ca.tobytes(),target=34962),'VEC4',len(ca),5123,normalized=True)
    def geom(key,fs):
        xyz=fs['p'].reshape(-1,3);rgb=np.repeat(fs['color'],3,0)
        raw=np.zeros((len(xyz),16),'u1')
        raw[:,:12]=xyz.astype('<f4').view('u1').reshape(-1,12);raw[:,12:15]=rgb
        _,ix,faces=np.unique(raw.view('V16').ravel(),return_index=True,return_inverse=True)
        p=xyz[ix];c=rgb[ix]
        f=faces.reshape(-1,3)
        # Share the position/color stream across the silk lights and opaque materials.
        attributes=dict(POSITION=positions(p),COLOR_0=colors(c))
        part=[]
        for mat,mask in [(2,~np.isin(fs['id'],[11,12])),(3,fs['id']==11),(4,fs['id']==12)]:
            if np.any(mask):part.append(dict(attributes=attributes,indices=indices(f[mask]),material=mat))
        return push(primitives,dict(name=key,primitives=part))
    terrain=np.load(folder/'terrain.npz')
    f=terrain['f'];ix,idx=np.unique(f,return_inverse=True)
    idx=idx.reshape(-1,3)
    z,x=np.divmod(ix,7809)
    p=np.stack([x-3904,H[z,x],z-1280],axis=1).astype('f4')
    rgb=terrain['rgb'][z,x]
    lake=wet.ravel()[f].all(1)
    normal=np.zeros_like(p)
    diff=p[idx[:,1]]-p[idx[:,0]]
    n=np.cross(diff,p[idx[:,2]]-p[idx[:,0]])
    for i in range(3):np.add.at(normal,idx[:,i],n)
    normal/=np.linalg.norm(normal,axis=1,keepdims=True)
    attr=dict(POSITION=positions(p),COLOR_0=colors(rgb),NORMAL=accessor(view(normal.tobytes(),target=34962),'VEC3',len(p)))
    water_attr=dict(POSITION=attr['POSITION'])
    g=push(primitives,dict(name='墨染江山',primitives=[dict(attributes=attr,indices=indices(idx[~lake]),material=0),dict(attributes=water_attr,indices=indices(idx[lake]),material=1)]))
    root=dict(name='长江万里图 · 江行万里',children=[],extras=dict(centre=[113.33,30.2],grid='WGS84 eqc lat_ts=30',axes='X east, -Z north, Y elevation, local river plane Y=0',metresPerUnit=250,theme='stylized miniature'))
    nodes.append(root);root['children'].append(push(nodes,dict(name='长江 · 宜宾至东海',mesh=g)))
    kinds={'building':'村舍与楼阁','tree':'松柳与寒林','boat':'舟楫与船夫','bank':'石滩、水禽与芦苇','people':'游人','set':'埠头与乡道'}
    groups={}
    for k,title in kinds.items():
        groups[k]=push(nodes,dict(name=title,children=[]))
        root['children'].append(groups[k])
    mesh={k:geom(k,src[k]) for k in src.files if k in {o[0] for o in objects}}
    print('mesh bytes',len(array),flush=True)
    anim=dict(name='江行万里 · 自西向东',channels=[],samplers=[])
    def grid(dt):
        t=np.arange(0,300+dt*.5,dt,dtype='<f4')
        return t,accessor(view(t.tobytes()),'SCALAR',len(t),min=[0],max=[300])
    def track(i,attr,clock,p):
        a=np.asarray(p,dtype='<f4')
        assert np.isfinite(a).all()
        if attr=='rotation':assert abs(np.linalg.norm(a,axis=1)-1).max()<.00001
        output=accessor(view(a.tobytes()),'VEC'+str(a.shape[1]),len(a))
        samp=push(anim['samplers'],dict(input=clock,output=output,interpolation='LINEAR'))
        anim['channels'].append(dict(sampler=samp,target=dict(node=i,path=attr)))
        nodes[i][attr]=a[0].tolist()
    t,clock=grid(.25);tv,tc=grid(.5)
    nb=npeople=0
    for j,(key,x,y,z,a,s,k) in enumerate(objects):
        v=push(nodes,dict(name=f'{key if k!="set" or not key.startswith("boat") else "towboat"}_{j:04d}',mesh=mesh[key],translation=[x,y,z],scale=[s,s,s],rotation=quat(-a,0)))
        nodes[groups[k]]['children'].append(v)
        if k=='boat':
            phase=2*np.pi*(t+5)/5+nb*2.386
            pos=np.stack([x+.52*cos(a)*np.sin(phase),y+.057*np.sin(2*phase+.3),z+.35*sin(a)*np.sin(phase)+.1*np.cos(phase)],axis=1)
            rot=[quat(-.036*cos(u)-a,-.021*sin(u-.8)) for u in phase]
            track(v,'translation',clock,pos);track(v,'rotation',clock,rot)
            nb+=1
        if k=='people':
            ph=tv*math.tau/5+npeople*4.71
            track(v,'rotation',tc,[quat(-a+.092*cos(u),.024*sin(u-.7)) for u in ph])
            npeople+=1
    camera_node=push(nodes,dict(name='沿江行舟',camera=0))
    root['children'].append(camera_node)
    t,clock=grid(.125)
    loc,rot=zip(*(camera(j) for j in t))
    track(camera_node,'translation',clock,loc);track(camera_node,'rotation',clock,rot)
    def material(name,r=.9,col=[1,1,1,1],**prop):
        return dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=col,metallicFactor=0,roughnessFactor=r),**prop)
    materials=[material('浅绛墨痕'),material('江水',.31,[.317,.36,.342,1]),material('漆木、布衫与枝叶'),material('纸窗',emissiveFactor=[.091,.042,.008]),material('灯笼',emissiveFactor=[.52,.087,.016])]
    notice='Adapted from Mapzen Terrain Tiles (SRTM and contributors), HydroRIVERS v1.0 (HydroSHEDS, Lehner & Grill 2013), EC JRC/Google Global Surface Water v1.4 (Pekel et al. 2016) and Natural Earth. See CREDITS.md.'
    doc=dict(asset=dict(version='2.0',generator='Changjiang | Along the Yangtze',copyright=notice),scene=0,scenes=[dict(name='长江万里图',nodes=[0])],nodes=nodes,animations=[anim],meshes=primitives,accessors=attrs,materials=materials,bufferViews=vias,buffers=[dict(byteLength=len(array))],cameras=[dict(type='perspective',perspective=dict(yfov=2*math.atan(.5/1.56),znear=.14,zfar=12200,aspectRatio=16/7))])
    js=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with out.open('wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,28+len(js)+len(array)))
        f.write(struct.pack('<I4s',len(js),b'JSON'));f.write(js)
        f.write(struct.pack('<I4s',len(array),b'BIN\0'));f.write(array)
    print('nodes',len(nodes),'bytes',out.stat().st_size,'camera',len(loc))
if __name__=='__main__':main()
