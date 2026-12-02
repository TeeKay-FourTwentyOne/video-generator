#!/usr/bin/env python3
"""Retain normal-speed comparison and dense decoded frames for the join revision."""
import hashlib,json,subprocess,sys
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw

w=Path(sys.argv[1]); version=sys.argv[2]
qa=w/'qa'/f'continuity-{version}'; out=qa/'before-after.mp4'
assert not out.exists()
paths=[w/'final/v2/film.mp4',w/'edit'/f'scene-{version}.mp4']
caps=[cv2.VideoCapture(str(p)) for p in paths]
enc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1280x392','-r','24','-i','pipe:0','-an','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for join,start in [(1,180),(2,420)]:
 for c in caps:c.set(cv2.CAP_PROP_POS_FRAMES,start)
 for n in range(start,start+120):
  canvas=Image.new('RGB',(1280,392),(15,20,20));d=ImageDraw.Draw(canvas)
  for i,c in enumerate(caps):
   ok,f=c.read();assert ok
   im=Image.fromarray(cv2.cvtColor(cv2.resize(f,(640,360)),cv2.COLOR_BGR2RGB));canvas.paste(im,(i*640,32))
   d.text((i*640+12,10),f'{["V2",version.upper()][i]} | join {join} | edit frame {n} | {n/24:.3f} s',fill='white')
  enc.stdin.write(np.asarray(canvas).tobytes())
enc.stdin.close();assert enc.wait()==0
for c in caps:c.release()
c=cv2.VideoCapture(str(paths[1]))
for boundary in [240,480]:
 indices=list(range(boundary-12,boundary+19))
 for page in range(3):
  batch=indices[page*12:page*12+12]
  canvas=Image.new('RGB',(1600,3*249),(15,20,20));d=ImageDraw.Draw(canvas)
  for j,n in enumerate(batch):
   c.set(cv2.CAP_PROP_POS_FRAMES,n);ok,f=c.read();assert ok
   x=(j%4)*400;y=(j//4)*249
   canvas.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f,(400,225)),cv2.COLOR_BGR2RGB)),(x,y+24))
   d.text((x+8,y+7),f'{version} | frame {n} | {n/24:.3f}s',fill='white')
  canvas.save(qa/f'dense-{boundary}-{page+1}.jpg',quality=95)
c.release()
out.with_suffix('.json').write_text(json.dumps({'fps':24,'frames':240,'durationSeconds':10,'left':str(paths[0].relative_to(w)),'right':str(paths[1].relative_to(w)),'sourceFrameRanges':[[180,300],[420,540]],'audio':'silent diagnostic only','sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'sourceSha256':[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths],'normalSpeedPlayback':'not-performed','listening':'not-applicable','denseInspectionFrames':[[228,259],[468,499]]},indent=2)+'\n')
print('Saved 10-second native-speed comparison and six decoded contact sheets.')
