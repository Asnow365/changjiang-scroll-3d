"""The wharves at Jiujiang, at a larger scale than the landscape scroll."""
from views import *
from math import sin,cos
def shore(preview=False):
    s=12 if preview else 112
    count=6;band=20*s;pad=int(1.1*s);h=22*s
    d=411.
    draw=open_city(band+2*pad,h)
    whole=Image.new('RGB',(count*band,h))
    a=-.14
    for i in range(count):
        u=(i+.5-count/2)*20
        cam=[1064+u*cos(a),2.62,193-u*sin(a),d,a,.235,7,.074,.66,.142,d/22,1]
        im=Image.fromarray(draw(cam))
        whole.paste(im.crop((pad,0,pad+band,h)),(i*band,0))
    whole.save('checks/isle.jpg' if preview else 'media/Wharf.jpg',quality=95,subsampling=0)
if __name__=='__main__':shore('preview' in sys.argv)
