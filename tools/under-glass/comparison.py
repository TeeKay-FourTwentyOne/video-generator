#!/usr/bin/env python3
"""Silent before/after join reel at the export's actual 24 fps."""
import sys,json,hashlib,subprocess
from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageDraw
w=Path(sys.argv[1]); out=w/'qa/joins-before-after.mp4'; assert not out.exists()
caps=[cv2.VideoCapture(str(w/f'final/{v}/film.mp4')) for v in ['v1','v2']]
enc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1280x392','-r','24','-i','pipe:0','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
for join,start in [(1,204),(2,444)]:
 for c in caps:c.set(cv2.CAP_PROP_POS_FRAMES,start)
 for n in range(start,start+72):
  canvas=Image.new('RGB',(1280,392),(15,20,20));d=ImageDraw.Draw(canvas)
  for i,c in enumerate(caps):
   ok,f=c.read();assert ok
   im=Image.fromarray(cv2.cvtColor(cv2.resize(f,(640,360)),cv2.COLOR_BGR2RGB));canvas.paste(im,(i*640,32));d.text((i*640+12,10),f'{["ORIGINAL","REFINED"][i]} | join {join} | edit frame {n} | {n/24:.3f} s',fill='white')
  enc.stdin.write(np.asarray(canvas).tobytes())
enc.stdin.close();assert enc.wait()==0
for c in caps:c.release()
(out.with_suffix('.json')).write_text(json.dumps({'fps':24,'frames':144,'durationSeconds':6,'left':'final/v1/film.mp4','right':'final/v2/film.mp4','sourceFrameRanges':[[204,276],[444,516]],'audio':'silent diagnostic only','sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'listening':'not-applicable'},indent=2)+'\n')
print('Saved labelled before/after reel: 144 frames, native 24 fps.')
