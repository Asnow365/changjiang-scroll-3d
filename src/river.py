"""Follow the connected HydroRIVERS trunk to Jiangyin, then use the observed estuarine channels."""
import json
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from PIL import Image
out=Path('demo/cache');out.mkdir(exist_ok=True,parents=True)
def project(p):
 return (np.array(p)-[113.33,30.2])*[385.6220278533,-445.2779631731]
features=json.load(open('data/rivers.geojson'))['features']
D={f['properties']['HYRIV_ID']:f for f in features}
i=40742573
p=[];n=0
while i:
 f=D[i]
 v=f['geometry']['coordinates']
 if p:assert np.linalg.norm(np.subtract(v[0],p[-1]))<.01
 p.extend(v);n+=1
 i=f['properties']['NEXT_DOWN']
print('HydroRIVERS',n,p[0],p[-1],flush=True)
# Sparse control points keep routing in the southern arm by Chongming.
p.extend([[120.39,31.97],[120.55,32.04],[120.72,31.975],[120.94,31.748],[121.21,31.59],[121.46,31.447],[121.65,31.37],[121.94,31.20],[122.24,31.04],[122.57,30.94]])
guide=project(p)+[3904,1280]
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))]
w=np.asarray(Image.open('data/w.tif'))
sea=np.asarray(Image.open('data/sea.tif')).astype(bool)
line=np.zeros(w.shape,'u1')
x,z=np.rint([np.interp(np.arange(0,s[-1],.3),s,c) for c in guide.T]).astype(int)
line[z,x]=1
# Work within 7.5 km of the surveyed network. Favour high-occurrence water.
dist=nd.distance_transform_cdt(1-line,metric='chessboard')
nodes=np.nonzero((dist<31)&(dist>=0))
index=np.full(dist.shape,-1,'i')
index[nodes]=np.arange(len(nodes[0]))
pen=.38+np.minimum(dist[nodes],40)**1.75*.006+3.3*np.clip(1.04-w[nodes]/98,0,1)**2
pen[sea[nodes]]=.26+.011*dist[nodes][sea[nodes]]**2
E=[]
for i,j in [(0,1),(1,1),(1,0),(1,-1)]:
 src,dst=np.arange(len(pen)),index[nodes[0]+i,nodes[1]+j]
 src,dst=src[dst>=0],dst[dst>=0]
 E.append((src,dst,(pen[src]+pen[dst])*np.hypot(i,j)))
A,B,C=map(np.concatenate,zip(*E))
graph=csr_matrix((C,(A,B)),shape=(len(pen),len(pen)))
start=index[z[0],x[0]];end=index[z[-1],x[-1]]
_,prev=dijkstra(graph,directed=False,indices=start,return_predecessors=True)
q=[end]
while q[-1]!=start:
 q.append(prev[q[-1]])
 assert q[-1]>=0
z,x=map(lambda t:t[q[::-1]],nodes)
v=np.stack((x-3904,z-1280),-1).astype('f')
route=nd.gaussian_filter1d(v,1.23,axis=0,mode='nearest')
print('dry centre samples',((w[z,x]<32)&~sea[z,x]).sum(),'of',len(x))
s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(route,axis=0),axis=1))]
route=np.stack([np.interp(np.arange(s[-1]),s,c) for c in route.T],-1)
print('length km',s[-1]/4)
np.save(out/'route.npy',route)
# GSW water frequency and the geometrically continuous channel are kept separately.
# Artistically widen the thread to read behind miniature boats.
wet=((w>=52)|sea)
print('water cells before widening',wet.sum(),flush=True)
sz=np.interp(x-3904,[-3904,-2380,-1030,-805,-100,1520,2550,2950,3904],[3.3,3.4,4.6,5.5,5.8,6.2,7,10,15])
sz+=1.22*np.sin(np.arange(len(x))*.053)**2
for r in range(3,18):
 a,z0=np.where(np.hypot(*np.mgrid[-r:r+1,-r:r+1])<=r)
 mask=sz.astype(int)==r
 wet[z[mask,None]+z0-r,x[mask,None]+a-r]=True
print('water cells in diorama',wet.sum())
np.save(out/'wet.npy',wet)
