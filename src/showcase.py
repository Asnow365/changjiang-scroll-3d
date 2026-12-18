"""A film along one continuous miniature river, from the Three Gorges to the sea."""
from views import *
from math import sin,cos,pi
import math
out=Path('media')
out.mkdir(exist_ok=True)
P=Path(os.getenv('P','.'))
# Target XYZ, distance, azimuth, depression, time, day/dusk/night, celestial bearing and elevation, lens.
B={
'Gorge':[-1420,3.1,-359,39,1.566,.211,6,.07,1.48,.125,1.51],
'Rope':[-1410,1.73,-360.48,14,1.25,.154,7,.063,1.15,.162,1.52],
'Trackers':[-1420.6,1.96,-363.60,8.78,.72,.147,5,.08,.56,.17,1.49],
'Current':[-1260,3.22,-367,34,1.65,.219,6,.093,1.69,.173,1.5],
'Ridge':[-1461,8,-377,55,.64,.46,6,.08,.32,.127,1.39],
'Dongting':[-93,4.21,366,45,1.26,.194,5,.128,1.42,.117,1.5],
'Crane':[373,3.39,-153,39,-2.49,.192,7,.104,-2.22,.137,1.48],
'Port':[1080,2.68,187,44,.45,.261,6,.135,.67,.132,1.54],
'First':[1077,2.29,190,25,.53,.186,6,.099,.79,.148,1.46],
'Banks':[1076,1.5,185.4,13,.16,.156,10,.137,.41,.18,1.5],
'Meadow':[1105.2,1.55,172.2,13.5,3.14,.241,6,.193,3.34,.141,1.55],
'Evening':[2351,4.05,-899,46,2.66,.179,8,.377,2.47,.082,1.45],
'Lights':[1081,3.02,189,36,-.04,.134,8,.828,.218,.124,1.46],
'Moon':[3261,3.58,-501,85,2.09,.121,6,.857,1.854,.101,1.57],
'Mouth':[3239,3.56,-514,86,1.32,.14,6,.109,1.62,.114,1.45]}
shots=[
 ('Gorge',4,.05,.169,-.055,1.7),
 ('Rope',3,.074,.134,-.038,.51),
 ('Trackers',3,-.128,.077,-.029,.76),
 ('Current',3,.036,-.161,.046,.89),
 ('Dongting',3,.159,.069,-.027,2.41),
 ('Crane',3,-.169,.087,-.046,-2.41),
 ('First',4,.182,-.122,.034,2.2),
 ('Banks',2,-.058,.081,-.025,.78),
 ('Meadow',2,.092,-.086,.038,.46),
 ('Evening',3,-.116,.067,-.036,-2.43),
 ('Lights',3,-.11,-.076,.011,-1.3),
 ('Moon',3,.089,-.192,.017,5.8)]
def lens(name,t,angle,zoom,tilt,travel,u,seconds):
 p=B[name].copy()
 k=u*2-1;k=(1.16-.16*k*k)*k
 p[0]+=cos(p[4])*k*travel;p[2]-=sin(p[4])*k*travel
 p[4]+=angle*k;p[3]*=1-zoom*k;p[5]+=tilt*k;p[6]=seconds+5
 if name=='Evening':p[7]=.23+.24*u
 if name=='Lights':p[7]=.59+.298*u
 return p
def sheet():
    d=open_city(768,336)
    sheet=Image.new('RGB',(3*416,184*len(shots)))
    t=0
    for y,sh in enumerate(shots):
        for x,u in enumerate([0,.5,1]):
            im=Image.fromarray(d(lens(*sh,u,t+u*sh[1])))
            sheet.paste(im.resize((414,181),Image.Resampling.LANCZOS),(416*x,184*y))
        t+=sh[1]
    sheet.save(P/'checks/cine.jpg',quality=94)
def gallery():
    d=open_city(2992,1309)
    for name in B:
        view=Image.fromarray(d(B[name]))
        view.resize((2560,1120),Image.Resampling.LANCZOS).save(out/(name+'.jpg'),quality=94,subsampling=0)
        print(name,flush=True)
def movie():
    w,h=1792,784
    d=open_city(w,h)
    cfg=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-i','demo/river.wav','-map','0:v','-map','1:a','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','16','-threads','2','-maxrate','11800k','-bufsize','15000k','-af','volume=-1dB','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=长江万里图 · 江行万里','Changjiang.mp4']
    enc=subprocess.Popen(cfg,stdin=subprocess.PIPE)
    start=time.time();j=0
    for sh in shots:
        n=sh[1]*24
        for k in range(n):
            cam=lens(*sh,(k+.5)/n,j/24)
            if j%48==0:print(j,round(time.time()-start,2),sh[0],flush=True)
            img=d(cam,lens(*sh,(k+1)/n,(j+.5)/24))
            enc.stdin.write(img.tobytes());j+=1
    enc.stdin.close()
    assert enc.wait()==0 and j==864
    print('film',time.time()-start,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
