#!/usr/bin/env python3
"""Smooth signed camera trajectory and transfer outgoing texture through each join.

Uses only the three original ten-second sources. Keeps 720 unique timeline
positions; no held frames, cutaways, fades or added provider generations.
"""
import argparse,hashlib,json,subprocess
from pathlib import Path
import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
WIDTH,HEIGHT=1280,720

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def smoothstep(t):return t*t*t*(t*(t*6-15)+10)
def read_video(p):
 c=cv2.VideoCapture(str(p));out=[]
 while True:
  ok,f=c.read()
  if not ok:break
  out.append(f)
 c.release();assert len(out)==240 and out[0].shape==(HEIGHT,WIDTH,3)
 return out

def estimate_motion(frames):
 gray=[cv2.cvtColor(cv2.resize(f,(640,360)),cv2.COLOR_BGR2GRAY) for f in frames]
 mask=np.zeros((360,640),np.uint8);mask[15:200,15:625]=255;mask[200:270,260:380]=255
 mats=[np.eye(3)];metrics=[]
 for i in range(1,len(frames)):
  p=cv2.goodFeaturesToTrack(gray[i-1],700,.008,6,mask=mask)
  q,st,err=cv2.calcOpticalFlowPyrLK(gray[i-1],gray[i],p,None,winSize=(21,21),maxLevel=3)
  valid=(st[:,0]==1)&(err[:,0]<25);p=p[valid].reshape(-1,2);q=q[valid].reshape(-1,2)
  M,inliers=cv2.estimateAffinePartial2D(p,q,method=cv2.RANSAC,ransacReprojThreshold=1.1,maxIters=2000)
  if M is None:raise RuntimeError(f'Camera tracking failed at {i}')
  H=np.eye(3);H[:2]=M;H[:2,2]*=2;mats.append(H)
  center=np.array([WIDTH/2,HEIGHT/2,1.]);v=H @ center-center
  metrics.append({'frame':i,'scalePercent':float((np.hypot(H[0,0],H[1,0])-1)*100),'centerDx':float(v[0]),'centerDy':float(v[1]),'rotationDegrees':float(np.degrees(np.arctan2(H[1,0],H[0,0]))),'inliers':int(inliers.sum())})
 return mats,metrics

def gauss_smooth(a,sigma):
 radius=int(np.ceil(sigma*3));x=np.arange(-radius,radius+1);k=np.exp(-.5*(x/sigma)**2);k/=k.sum()
 # Extrapolate endpoint trends; avoid a false stop at the end of the window.
 before=np.median(np.diff(a[:8],axis=0),axis=0);after=np.median(np.diff(a[-8:],axis=0),axis=0)
 padded=np.vstack([a[0]+np.arange(-radius,0)[:,None]*before,a,a[-1]+np.arange(1,radius+1)[:,None]*after])
 return np.stack([np.convolve(padded[:,j],k,'valid') for j in range(a.shape[1])],axis=1)

def camera_warps(increments,half_window,sigma):
 warps=[np.eye(3) for _ in increments]; windows=[];center=np.array([WIDTH/2,HEIGHT/2,1.])
 for boundary in [240,480]:
  lo,hi=boundary-half_window,boundary+half_window; cumulative=[np.eye(3)]
  for i in range(lo+1,hi+1):cumulative.append(increments[i] @ cumulative[-1])
  params=[]
  for C in cumulative:
   pos=C @ center;params.append([pos[0],pos[1],np.log(np.hypot(C[0,0],C[1,0])),np.arctan2(C[1,0],C[0,0])])
  params=np.array(params);filtered=gauss_smooth(params,sigma);envelope=np.sin(np.linspace(0,np.pi,len(params)))**2
  target=params+(filtered-params)*envelope[:,None]
  for j,n in enumerate(range(lo,hi+1)):
   x,y,lscale,ang=target[j];s=np.exp(lscale);C=np.eye(3);C[:2,:2]=s*np.array([[np.cos(ang),-np.sin(ang)],[np.sin(ang),np.cos(ang)]]);C[:2,2]=np.array([x,y])-C[:2,:2] @ center[:2]
   warps[n]=C @ np.linalg.inv(cumulative[j])
  windows.append({'boundary':boundary,'startFrame':lo,'endFrameInclusive':hi,'raw':params.tolist(),'target':target.tolist(),'sigmaFrames':sigma})
 return warps,windows

def zoom_matrix(z):return np.array([[z,0,(1-z)*WIDTH/2],[0,z,(1-z)*HEIGHT/2],[0,0,1.]])
def choose_zoom(warps):
 corners=np.array([[0,0,1],[WIDTH-1,0,1],[0,HEIGHT-1,1],[WIDTH-1,HEIGHT-1,1.]]).T
 def valid(z):
  for W in warps:
   p=np.linalg.inv(zoom_matrix(z) @ W) @ corners
   if np.min(p[0])<2 or np.max(p[0])>WIDTH-3 or np.min(p[1])<2 or np.max(p[1])>HEIGHT-3:return False
  return True
 lo,hi=1.,1.06
 if not valid(hi):raise RuntimeError('Correction exceeds bounded six-percent crop')
 for _ in range(24):
  mid=(lo+hi)/2
  if valid(mid):hi=mid
  else:lo=mid
 return max(1.02,hi+.003)

def render(w,version,half_window,sigma,appearance_frames):
 out=w/'edit'/f'scene-{version}.mp4';receipt=out.with_suffix('.receipt.json');assert not out.exists() and not receipt.exists()
 assets=[json.loads((w/f'operations/S{i:02}-omni-v1.asset.json').read_text()) for i in range(1,4)];frames=[]
 for a in assets:
  p=ROOT/a['path'];assert sha(p)==a['sha256'];frames.extend(read_video(p))
 increments,metrics=estimate_motion(frames);warps,windows=camera_warps(increments,half_window,sigma);zoom=choose_zoom(warps)
 print(json.dumps({'phase':'tracked','frames':len(frames),'zoom':zoom,'windowFrames':half_window*2+1,'appearanceFrames':appearance_frames}),flush=True)
 qa=w/'qa'/f'continuity-{version}';qa.mkdir(exist_ok=False)
 yy,xx=np.mgrid[:HEIGHT,:WIDTH].astype(np.float32);gray=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in frames]
 dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);dis.setFinestScale(0)
 fields={};strengths={};errors=[]
 for boundary in [240,480]:
  reference=gray[boundary-1]
  for i in range(appearance_frames+1):
   n=boundary+i;back=dis.calc(gray[n],reference,None);forward=dis.calc(reference,gray[n],None)
   fx=cv2.remap(forward[...,0],xx+back[...,0],yy+back[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
   fy=cv2.remap(forward[...,1],xx+back[...,0],yy+back[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
   err=np.sqrt((fx+back[...,0])**2+(fy+back[...,1])**2)
   confidence=cv2.GaussianBlur(np.clip((3.0-err)/2.0,0,1),(7,7),1.2)
   strengths[n]=(1-smoothstep(i/appearance_frames))*confidence
   fields[n]=(boundary-1,back);errors.append({'frame':n,'fbErrorMedian':float(np.median(err)),'confidenceMean':float(confidence.mean())})
  print(json.dumps({'phase':'appearance-fields','boundary':boundary}),flush=True)
 log=(qa/'encode.log').open('wb');enc=subprocess.Popen(['ffmpeg','-v','error','-n','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','pipe:0','-an','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(out)],stdin=subprocess.PIPE,stderr=log)
 try:
  for n,frame in enumerate(frames):
   inv=np.linalg.inv(zoom_matrix(zoom) @ warps[n]);mx=(inv[0,0]*xx+inv[0,1]*yy+inv[0,2]).astype(np.float32);my=(inv[1,0]*xx+inv[1,1]*yy+inv[1,2]).astype(np.float32)
   native=cv2.remap(frame,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
   if n in fields:
    ref,back=fields[n];bx=cv2.remap(back[...,0],mx,my,cv2.INTER_LINEAR);by=cv2.remap(back[...,1],mx,my,cv2.INTER_LINEAR)
    transported=cv2.remap(frames[ref],mx+bx,my+by,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    weight=cv2.remap(strengths[n],mx,my,cv2.INTER_LINEAR)[...,None]
    native=np.clip(np.rint(native.astype(np.float32)+(transported.astype(np.float32)-native)*weight),0,255).astype(np.uint8)
   enc.stdin.write(native.tobytes())
   if n in [216,228,238,239,240,241,242,244,248,252,256,264,456,468,478,479,480,481,482,484,488,492,496,504]:cv2.imwrite(str(qa/f'frame-{n:03d}.png'),native)
  enc.stdin.close();assert enc.wait()==0
 finally:log.close()
 details={'schemaVersion':1,'version':version,'sources':[{k:a[k] for k in ['clipId','sha256','path']} for a in assets],'sourceFrameMapping':[{'startEditFrame':0,'frames':240,'shot':'S01','sourceStartFrame':0},{'startEditFrame':240,'frames':240,'shot':'S02','sourceStartFrame':0},{'startEditFrame':480,'frames':240,'shot':'S03','sourceStartFrame':0}],'frames':720,'fps':24,'width':WIDTH,'height':HEIGHT,'zoom':zoom,'cameraWindows':windows,'appearanceFrames':appearance_frames,'appearanceMethod':'Outgoing native frame transported with full-resolution backward optical flow, forward/back consistency confidence and quintic fade of the correction. Target picture is sampled once after combining camera and flow maps.','motion':metrics,'flowErrors':errors,'toolSha256':sha(__file__),'outputSha256':sha(out),'audioProcessed':False,'normalSpeedPlayback':'not-performed','artisticApproval':False}
 receipt.write_text(json.dumps(details,indent=2)+'\n');print(json.dumps({'output':str(out.relative_to(w)),'sha256':sha(out),'frames':720,'zoom':zoom}),flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('workspace');p.add_argument('version');p.add_argument('--half-window',type=int,default=30);p.add_argument('--sigma',type=float,default=10);p.add_argument('--appearance-frames',type=int,default=18);a=p.parse_args();render(Path(a.workspace).resolve(),a.version,a.half_window,a.sigma,a.appearance_frames)
