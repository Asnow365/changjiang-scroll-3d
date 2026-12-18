"""Check the assembled file and scene against the actual triangles, not map screenshots."""
from model import *
from scipy.spatial import cKDTree
from ground import height
from collections import Counter
with open(out,'rb') as f:
    magic,v,size,n,tag=struct.unpack('<4sIII4s',f.read(20))
    assert (magic,v,tag)==(b'glTF',2,b'JSON') and size==out.stat().st_size
    doc=json.loads(f.read(n))
    assert struct.unpack('<I4s',f.read(8))[1]==b'BIN\0'
    buf=f.read()
assert len(doc['scenes'])==1 and doc['scenes'][0]['nodes']==[0]
assert len(doc['nodes'])==len(set(u for m in doc['nodes'] for u in m.get('children',[])))+1
def field(index):
    a=doc['accessors'][index];v=doc['bufferViews'][a['bufferView']]
    return np.frombuffer(buf,{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],offset=v['byteOffset'],count=a['count']*int(a['type'][-1] if a['type']!='SCALAR' else 1)).reshape(a['count'],-1)
def mesh(m):
    prim=doc['meshes'][m]['primitives']
    v=field(prim[0]['attributes']['POSITION'])
    f=np.concatenate([field(a['indices']).reshape(-1,3) for a in prim])
    assert f.max()<len(v)
    return v,f
v,f=mesh(0)
assert np.all(v[:,1]==H[v[:,2].astype(int)+1280,v[:,0].astype(int)+3904])
raw=np.load(folder/'terrain.npz')['f']
assert len(raw)==len(f)
pts=np.array([camera(t)[0] for t in np.arange(0,300,.0625)])
ground=np.array([height(x,z) for x,y,z in pts])
print('camera clearance over land',min(pts[:,1]-ground))
assert min(pts[:,1]-ground)>3
scene=json.loads((folder/'objects.json').read_text())
cnt=Counter(q[-1] for q in scene)
print(cnt)
bridges,docks=json.loads((folder/'stops.json').read_text())
for x,z,a,length,y in docks:
    assert height(x,z)>0
    assert height(x+length*cos(a),z+length*sin(a))<.01
trees=cKDTree(pts)
t=[];viol=[];shore=[];s=[]
geometries={i:mesh(i) for i in range(1,len(doc['meshes']))}
actual=len(f)
for n,row in enumerate(scene):
    key,x,y,z,a,r,k=row
    node=doc['nodes'][n+8]
    loc,idx=geometries[node['mesh']]
    actual+=len(idx)
    c=cos(a);d=sin(a)
    if k in ['tree','building','people','bank','boat']:
        t.append((x,z,k,y,n))
    if k=='boat':
        for tt in np.linspace(0,math.tau,23):
            dx=.52*c*sin(tt);dz=.35*d*sin(tt)+.1*cos(tt)
            b=a+.036*cos(tt)
            for j in np.linspace(-4.45 if key.startswith("ship") else -3.1,4.45 if key.startswith("ship") else 3.1,9):
                if height(x+dx+r*j*cos(b),z+dz+r*j*sin(b))>.002:shore.append((n,x,z))
    if k in ['set','bridge'] or trees.query((x,y,z))[0]<30:
        verts=loc@np.array([[c,0,d],[0,1,0],[-d,0,c]])*r+[x,y,z]
        s.append((trees.query(verts)[0].min(),key))
assert not shore,shore[:4]
assert cnt['boat']==93 and cnt['building']==133 and len(docks)==12
print('camera clearance near decorations',sorted(s)[:3], 'instanced triangles',actual)
assert min(s)[0]>2
# Barycentric spot check of all tree roots and shore houses on the final terrain.
cent=res=v[f][:,:,[0,2]].mean(1)
tree=cKDTree(cent)
xy=np.array([[x,z] for x,z,*_ in t])
ix=tree.query(xy,k=18)[1]
c0=v[f[ix]]
p=c0[:,:,0,:]; a=c0[:,:,1,:]-p;b=c0[:,:,2,:]-p
u=xy[:,None,0]-p[:,:,0];w=xy[:,None,1]-p[:,:,2]
det=a[:,:,0]*b[:,:,2]-a[:,:,2]*b[:,:,0]
r0=(u*b[:,:,2]-w*b[:,:,0])/det;r1=(a[:,:,0]*w-a[:,:,2]*u)/det
use=(r0>=-1e-4)&(r1>=-1e-4)&(r0+r1<=1.0001)
assert np.all(np.any(use,1))
h=(p[:,:,1]+r0*a[:,:,1]+r1*b[:,:,1])[np.arange(len(t)),np.argmax(use,1)]
for i,(x,z,k,y,n) in enumerate(t):
    delta=h[i]-height(x,z)
    if abs(delta)>.019:viol.append((k,n,round(x,2),round(z,2),round(delta,3)))
print('unmatched placement samples',len(viol),viol[:35])
assert not viol
print('Boat centres on water. Wharves connect to water. Verified',len(t),'placement heights.')
