#!/usr/bin/env python3
"""Create bounded source contact sheets and motion measurements, without paid QA."""
import argparse, hashlib, json, subprocess
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def sheet(frames, indices, output, title, cols=4, size=(320,180)):
    rows=(len(indices)+cols-1)//cols
    canvas=Image.new('RGB',(cols*size[0],rows*(size[1]+24)+32),(18,23,24)); draw=ImageDraw.Draw(canvas)
    draw.text((10,8),title,fill='white')
    for j,n in enumerate(indices):
        x=(j%cols)*size[0]; y=32+(j//cols)*(size[1]+24)
        img=Image.fromarray(cv2.cvtColor(frames[n],cv2.COLOR_BGR2RGB)).resize(size)
        canvas.paste(img,(x,y)); draw.text((x+7,y+size[1]+4),f'frame {n:03d} | {n/24:.3f} s',fill='white')
    canvas.save(output)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('workspace'); ap.add_argument('shot'); args=ap.parse_args()
    w=Path(args.workspace).resolve(); plan=json.loads((w/'film.json').read_text()); shot=next(x for x in plan['shots'] if x['id']==args.shot)
    receipt=json.loads((w/'operations'/f"{shot['requestId']}.asset.json").read_text()); source=ROOT/receipt['path']
    assert digest(source)==receipt['sha256']
    out=w/'qa'/args.shot; out.mkdir(exist_ok=True)
    cap=cv2.VideoCapture(str(source)); frames=[]
    while True:
        ok,frame=cap.read()
        if not ok: break
        frames.append(frame)
    cap.release(); assert len(frames)==240
    sheet(frames,list(range(0,240,24))+[238,239],out/'overview.jpg',args.shot+' | overview')
    sheet(frames,list(range(216,240)),out/'tail.jpg',args.shot+' | every frame in final second')
    sheet(frames,list(range(24)),out/'head.jpg',args.shot+' | every frame in first second')
    for n in [0,216,228,236,239]: cv2.imwrite(str(out/f'frame-{n:03d}.png'),frames[n])
    gray=[cv2.cvtColor(cv2.resize(f,(640,360)),cv2.COLOR_BGR2GRAY) for f in frames]
    mad=[float(np.abs(gray[i].astype(float)-gray[i-1]).mean()) for i in range(1,len(gray))]
    result={'source':receipt['path'],'clipId':receipt['clipId'],'sha256':receipt['sha256'],'frames':len(frames),'fps':24,'adjacentGrayMeanAbsoluteDifference':mad,'firstSecondMean':float(np.mean(mad[:23])),'lastSecondMean':float(np.mean(mad[-23:])),'wholeMean':float(np.mean(mad)),'reviewStatus':'awaiting-agent-frame-inspection','listening':'not-performed'}
    (out/'measurements.json').write_text(json.dumps(result,indent=2)+'\n')
    subprocess.run(['ffmpeg','-v','error','-n','-ss','8','-i',str(source),'-t','2','-c:v','libx264','-crf','18','-c:a','aac',str(out/'tail-context.mp4')],check=True)
    print(json.dumps({k:result[k] for k in ['clipId','frames','firstSecondMean','lastSecondMean','wholeMean']}))

if __name__=='__main__': main()
