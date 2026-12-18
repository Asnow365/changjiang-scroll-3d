"""Verify the exported media without regenerating the world."""
from pathlib import Path
from PIL import Image
import numpy as np
import subprocess,json
assert len(list(Path('media').glob('*.webp')))==4
for f in sorted(Path('media').glob('*.webp')):
    with Image.open(f) as im:
        assert im.size==(992,434) and im.n_frames==80 and im.info['loop']==0
        total=0;frames=[]
        for n in range(im.n_frames):
            im.seek(n)
            frames.append(np.array(im.resize((248,108)),dtype='f'))
            total+=im.info['duration']
        series=np.stack(frames)
        step=np.mean(abs(series-np.roll(series,1,axis=0)),axis=(1,2,3))
        print(f, 'frames',len(frames),'ms',total,'loop step',round(float(step[0]),2),'others',np.percentile(step[1:],[0,50,100]))
        assert total==5000 and step.min()>0 and step[0]<step[1:].max()*1.65
for f,w,h,count in [('Changjiang-Scroll.jpg',51520,1400,46),('media/Wharf.jpg',13440,2464,6)]:
    with Image.open(f) as im:
        assert im.size==(w,h)
        im.load()
        ratios=[]
        for x in range(w//count,w,w//count):
            window=np.array(im.crop((x-12,0,x+12,h)),dtype='f')
            steps=np.mean(abs(np.diff(window,axis=1)),axis=(0,2))
            ratios.append(steps[11]/np.median(steps))
        print(f,w,h,'largest boundary contrast / median',max(ratios))
        assert max(ratios)<1.85
info=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json','Changjiang.mp4']))
v,a=info['streams']
assert v['codec_name']=='h264' and v['width']==1792 and v['height']==784
assert v['nb_frames']=='864' and v['r_frame_rate']=='24/1' and float(v['duration'])==36
assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2 and abs(float(a['duration'])-36)<.03
subprocess.run(['ffmpeg','-v','error','-xerror','-i','Changjiang.mp4','-f','null','-'],check=True)
print('864 frames, H.264 and 48 kHz stereo AAC, 36 seconds, decoded')
