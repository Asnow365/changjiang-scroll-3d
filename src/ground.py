"""Continuous, conforming terrain. 250 m horizontal unit, with artistic relief exaggeration."""
import numpy as np
from scipy import ndimage as nd
from pathlib import Path
from PIL import Image
from scipy.spatial import cKDTree
DT=np.dtype([('p','<f4',(3,3)),('color','u1',3),('id','u1'),('uv','<i2',6),('g','<f4')])
W,Z=3904,1280
raw=np.asarray(Image.open('data/d.tif'),np.float32)
route=np.load('demo/cache/route.npy')
wet=np.load('demo/cache/wet.npy')
# Cross-valley baseline inferred from the terrain at the trunk samples.
def terrain():
 x=np.arange(-W,W+1)
 b=np.interp(x,[-3904,-3350,-3120,-2910,-2716,-2535,-2296,-2084,-1895,-1632,-1297,-974,-744,-535,-352,-168,-11,271,344,578,785,1093,1377,1571,2507,3904],[312,270,230,196,170,150,136,115,100,84,71,57,35,31,24,20,19,17,15,10,9,8,5,2,0,0])
 h=np.maximum(0,raw-b.astype('f'))
 h=h/101+np.sqrt(h)*.063
 # A lip at the high-water line, keeping shoals pale and low.
 distance=nd.distance_transform_cdt(~wet,metric='chessboard').astype('f')
 h=.117+h*(.39+.61*np.minimum(1.,distance*.227))
 h[wet]=0
 return h.astype('f')
H=terrain()
sites=[(-3351,635),(-2600,281),(-2390,238),(-1900,-227),(-1461,-375),(-1413,-358),(-1327,-386),(-1231,-374),(-1155,-375),(-972,-319),(-867,-287),(-805,-249),(-788,-217),(-418,-45),(-101,358),(-84,329),(368,-159),(675,-16),(1030,209),(1096,190),(1090,155),(1435,-132),(1932,-512),(2080,-844),(2104,-906),(2352,-904),(2679,-778),(2869,-774),(3142,-623),(3200,-526)]
tree=cKDTree(route)
def detail(x,z):
 return any((x-i)**2+(z-j)**2<34**2 for i,j in sites) or tree.query([x,z])[0]<15
def grid():
 # Sixteen-post tiles, progressively denser at shore, settlements and on the massif.
 # Neighbours share every boundary vertex, even across level changes.
 tz,tx=np.mgrid[-1280:1280:16,-3904:3904:16]+8
 def fold(a,fn):
    return fn(a[:-1,:-1].reshape(160,16,488,16),axis=(1,3))
 high=fold(H,np.max)
 shore=nd.maximum_filter(fold(wet,np.max),3)&(~nd.minimum_filter(fold(wet,np.min),3))
 distance=tree.query(np.stack((tx,tz),-1))[0]
 near=distance<26.6
 for x,z in sites:near|=(np.hypot(tx-x,tz-z)<46)
 mid=(distance<69)&((tx<-740)|(high>1.45))
 stride=np.where(near,1,np.where(mid|((distance<60)&shore),2,np.where((distance<151)|(shore&(distance<220)),4,np.where((high>5)|(distance<344)|shore,8,16))))
 ts=[]
 def ind(i,j):return (i+1280)*7809+j+3904
 for step in (1,2,4,8,16):
    mask=stride==step
    sides=[np.minimum(stride,np.roll(stride,n,axis=m)) for n,m in [(1,1),(-1,0),(-1,1),(1,0)]]
    diff=np.any([b<stride for b in sides],0)
    row=tz[mask&~diff]-8;col=tx[mask&~diff]-8
    a=ind(row,col)[:,None]+np.array([i*7809+j for i in range(0,16,step) for j in range(0,16,step)])
    a=a.ravel()
    ts.append(np.stack((a,a+7809*step,a+7810*step,a,a+7810*step,a+step),1).reshape(-1,3))
    border=[]
    for i,j in np.argwhere(mask&diff):
        pitch=[int(s[i,j]) for s in sides]
        orig=int(ind(tz[i,j]-8,tx[i,j]-8))
        for u in range(0,16,step):
            for v in range(0,16,step):
                a=orig+u*7809+v
                r=[pitch[0] if v==0 else step,pitch[1] if u+step==16 else step,pitch[2] if v+step==16 else step,pitch[3] if u==0 else step]
                poly=[a+q*7809 for q in range(0,step,r[0])]
                poly +=[a+step*7809+q for q in range(0,step,r[1])]
                poly +=[a+step*7810-q*7809 for q in range(0,step,r[2])]
                poly +=[a+step-q for q in range(0,step,r[3])]
                if len(poly)==4:border.extend([(poly[0],poly[1],poly[2]),(poly[0],poly[2],poly[3])])
                else:border.extend([(a+3905*step,b,poly[(n+1)%len(poly)]) for n,b in enumerate(poly)])
    if border:ts.append(np.asarray(border))
    print('terrain stride',step,mask.sum(),flush=True)
 return np.concatenate(ts).astype('i4')
def dye():
 # Tinted paper, warm flat washes and directional dry-brush marks.
 rng=np.random.default_rng(1350)
 def sample(s):return nd.gaussian_filter(rng.standard_normal(H.shape,dtype='f'),s)*s*3.5
 h=nd.gaussian_filter(H,1.23)
 dz,dx=np.gradient(h)
 shade=np.clip(dx*.67-dz*.44,-.49,.33)
 k=sample(4.1)
 erode=(h-nd.gaussian_filter(h,6.2))
 roughness=np.sqrt(dx**2+dz**2)
 slope=np.clip(roughness*2.4,0,1)
 p=np.clip((h-.16)*.53,0,1)
 tone=179-14*sample(1.43)-11*k+51*shade-24*slope+12*erode-22*p
 # Dots gather in branching ridge bands. Uninked dry slopes catch the light.
 moss=np.clip(1.61*(sample(.72)+.66*k-1.18),0,1)*np.clip(.21+p,0,1)
 tone=np.clip(tone-67*moss,54,228)
 rgb=tone[:,:,None]*np.float32([1.052,.978,.833])
 rgb+=p[:,:,None]*np.float32([-4,0,6])
 rgb[wet]=[145,139,125]
 rgb[wet&nd.maximum_filter(~wet,3)]=[129,124,109]
 return np.clip(rgb,0,255).astype('u1')
def build():
 p=Path('demo/cache');p.mkdir(exist_ok=True,parents=True)
 f=grid()
 rgb=dye()
 v=np.unique(f)
 print(len(v),'vertices',len(f),'faces')
 # The only free boundary is the 1952 x 640 km perimeter.
 edge=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
 key=np.min(edge,axis=1).astype('i8')*H.size+np.max(edge,axis=1)
 e,c=np.unique(key,return_counts=True)
 assert c.max()==2
 edge=e[c==1]
 x,z=edge//H.size,edge%H.size
 assert np.all(((x%7809==z%7809)&np.isin(x%7809,[0,7808]))|((x//7809==z//7809)&np.isin(x//7809,[0,2560])))
 assert len(v)-len(e)+len(f)==1
 print('boundary edges',len(edge),'Euler 1, conforming')
 np.savez(p/'terrain.npz',f=f,rgb=rgb)
 with (p/'t.bin').open('wb') as stream:
    for m in range(0,len(f),150000):
        ind=f[m:m+150000]
        batch=np.zeros(len(ind),DT)
        z,x=np.divmod(ind,7809)
        batch['p']=np.stack((x-3904,H[z,x],z-1280),axis=-1)
        g=rgb[z,x]
        batch['uv'].view('u1').reshape(-1,12)[:,:9]=g.reshape(-1,9)
        batch['color']=g.mean(1)
        water=wet[z,x].all(1)
        batch['id']=np.where(water,2,5)
        batch.tofile(stream)
def height(x,z):
 x+=3904;z+=1280
 i=int(z);j=int(x);a=x-j;b=z-i
 return float(H[i,j])*(1-max(a,b))+float(H[i+1,j+1])*min(a,b)+float(H[i,j+1])*max(0,a-b)+float(H[i+1,j])*max(0,b-a)
if __name__=='__main__':build()
