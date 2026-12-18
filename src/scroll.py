"""Render a seamless moving orthographic projection of the entire river.
One matrix per vertex parameterized by world easting along the scroll.
Bands only limit framebuffer memory, all use the same axis and lighting.
"""
from views import *
from math import sin,cos,pi
from scipy.ndimage import gaussian_filter1d
def axis(a):
    x,z=np.load('demo/cache/route.npy').T
    u=np.rint(x*cos(a)-z*sin(a)).astype('i')+4096
    v=-x*sin(a)-z*cos(a)
    mid=np.zeros(8193)
    count=np.zeros(8193)
    np.add.at(mid,u,v);np.add.at(count,u,1)
    on=np.where(count>0)[0]
    q=np.interp(np.arange(8193),on,mid[on]/count[on])
    q=gaussian_filter1d(q,54,mode='nearest').astype('f')
    print('survey',min(u)-4096,max(u)-4096,q.min(),q.max(),max(abs(q[u]-v)),np.abs(np.diff(q)).max(),flush=True)
    q.tofile('demo/cache/river-axis.bin')
def scroll(preview=False):
    a=-pi+.17
    axis(a)
    size=2 if preview else 7
    w=7360*size
    h=200*size
    # Orthographic footprint 7,360 x 200 units, pitched toward the far bank.
    n=320*size if preview else 160*size
    pad=size*6
    d=3200.
    draw=open_city(n+pad*2,h)
    full=Image.new('RGB',(w,h))
    for i in range(0,w,n):
        u=-3680+(i+n/2)/size
        cam=[u*cos(a),7,-u*sin(a),d,a,.687,6,.067,-1.12,.17,d/200,1]
        im=Image.fromarray(draw(cam))
        full.paste(im.crop((pad,0,pad+n,h)),(i,0))
        print(i,flush=True)
    if preview:
        full.save('checks/draft.jpg',quality=94)
    else:
        full.save('Changjiang-Scroll.jpg',quality=94,subsampling=0)
        full.resize((7360,200),Image.Resampling.LANCZOS).save('media/Scroll.jpg',quality=94)
if __name__=='__main__':scroll('preview' in sys.argv)
