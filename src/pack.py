import json,base64,ctypes as c,os,struct,gzip,io
from pathlib import Path
from model import trip
import numpy as np
from PIL import Image
def shade():
    img=np.empty((4096,4096),'u2')
    lib=c.CDLL(os.getenv('SHADE_LIB','./paint.so'))
    lib.startCity(24,24)
    lib.storeShade.argtypes=[c.c_void_p]
    lib.storeShade(img.ctypes.data)
    np.save('demo/shade.npy',img)
if __name__=="__main__" and not Path('demo/shade.npy').exists():shade()
def b64(a):return base64.b64encode(a).decode()
def pack():
    tpl=Path('src/tour.html').read_text()
    raw=Path('Changjiang.glb').read_bytes()
    doc=json.loads(raw[20:20+struct.unpack('<I',raw[12:16])[0]])
    sh=np.load('demo/shade.npy')
    # Quantize shadows for this display-only layer. PNG is independent of terrain geometry.
    rgb=np.zeros((4096,4096,3),'u1')
    rgb[:,:,0]=sh>>8;rgb[:,:,1]=sh&248
    png=io.BytesIO();Image.fromarray(rgb).save(png,format='PNG',compress_level=3)
    p=Path('media/First.jpg')
    img=Image.open(p);img.thumbnail((1500,800));poster=io.BytesIO();img.save(poster,format='JPEG',quality=90)
    data=dict(POSTER=b64(poster.getvalue()),CREDITS=doc['asset']['copyright'],TRIP=json.dumps(np.round(trip(np.arange(0,300.01,.25)),5).tolist(),separators=(',',':')),SHADE=b64(png.getvalue()),MODEL=b64(gzip.compress(raw,4,mtime=0)))
    for k,v in data.items():
        assert '@'+k+'@' in tpl
        tpl=tpl.replace('@'+k+'@',v)
    Path('Changjiang.html').write_text(tpl)
    print('standalone viewer',len(tpl))
if __name__=='__main__' and os.getenv('SKIP_PACK')!='1':pack()
