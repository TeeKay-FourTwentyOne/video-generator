#!/usr/bin/env python3
"""Verify native delivery timing and create exact exported-frame join evidence."""
import argparse,hashlib,json,subprocess
from pathlib import Path
import cv2
from review_sources import sheet

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('workspace');p.add_argument('version');a=p.parse_args();w=Path(a.workspace).resolve();f=w/'final'/a.version/'film.mp4';q=w/'qa'/f'joins-{a.version}';q.mkdir(exist_ok=False)
 result=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp_time','-of','json',str(f)],check=True,capture_output=True,text=True)
 times=[float(x['best_effort_timestamp_time']) for x in json.loads(result.stdout)['frames']]
 assert len(times)==720;err=max(abs(t-i/24) for i,t in enumerate(times));assert err<0.00001
 cap=cv2.VideoCapture(str(f));frames=[]
 while True:
  ok,frame=cap.read()
  if not ok:break
  frames.append(frame)
 cap.release();assert len(frames)==720
 for n in [240,480]:
  for side,ix in [('before',list(range(n-12,n))),('after',list(range(n,n+12)))]:
   sheet(frames,ix,q/f'join-{n}-{side}.jpg',f'Export {a.version} | join {n} | {side}',cols=4,size=(480,270))
  for i in range(n-2,n+3):cv2.imwrite(str(q/f'frame-{i:03d}.png'),frames[i])
  subprocess.run(['ffmpeg','-v','error','-n','-ss',str(n/24-1),'-i',str(f),'-t','2','-c:v','libx264','-crf','18','-c:a','aac',str(q/f'context-{n}.mp4')],check=True)
 sheet(frames,list(range(0,720,48))+[719],q/'overview.jpg',f'UNDER GLASS | {a.version} | 30 seconds',cols=4,size=(480,270))
 evidence={'sha256':sha(f),'frames':len(frames),'fps':24,'width':frames[0].shape[1],'height':frames[0].shape[0],'durationSeconds':30,'maximumTimestampErrorSeconds':err,'nominalJoins':[240,480],'physicalSegmentBoundaries':[239,241,480] if a.version=='v2' else [240,480],'pictureFades':False,'cutaways':False,'sourceMapping':json.loads((w/'edit'/f'{a.version}.json').read_text())['segments'],'decodedFrames':True,'normalSpeedPlayback':'not-performed','audioListening':'not-performed','directorApproval':'pending'}
 (q/'verification.json').write_text(json.dumps(evidence,indent=2)+'\n');print(json.dumps({k:v for k,v in evidence.items() if k!='sourceMapping'}))
if __name__=='__main__':main()
