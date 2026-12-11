#!/usr/bin/env python3
"""Local v1 editorial recipe. No generation APIs; original downloads remain intact."""
from pathlib import Path
import json,subprocess,hashlib,wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W=Path('data/workspace/ah-humbug-v1');V='v1';E=W/'edit'/V;F=W/'final'/V
E.mkdir(parents=True,exist_ok=True);F.mkdir(parents=True,exist_ok=True)
assert not (F/'film.mp4').exists(),'Choose a new version; preserve prior edits.'
rows={r['shot']:r for r in json.loads((W/'notes/motion-intake-v01.json').read_text())}
fonts=Path('/System/Library/Fonts/Supplemental')
def run(args):subprocess.run(args,check=True,stdout=subprocess.DEVNULL)
def textlayer(name,lines,ys,sizes,base=None):
 im=Image.new('RGBA',(1080,1920),(0,0,0,0)) if base is None else base
 d=ImageDraw.Draw(im)
 for line,y,size in zip(lines,ys,sizes):
  font=ImageFont.truetype(str(fonts/'Impact.ttf'),size)
  while d.textbbox((0,0),line,font=font)[2]>990:
   size-=1;font=ImageFont.truetype(str(fonts/'Impact.ttf'),size)
  d.text((540,y),line,font=font,anchor='mt',fill=(249,246,235,255),stroke_width=3,stroke_fill=(0,0,0,255))
 p=E/(name+'.png');im.save(p);return p
layers={}
layers['s01']=textlayer('s01',['THIS CHRISTMAS…'],[190],[108])
# A fixed soft mask holds the frosted upper window back without altering the source.
mask=Image.new('L',(1080,1920));md=ImageDraw.Draw(mask);md.rectangle((690,0,1080,800),fill=210);mask=mask.filter(ImageFilter.GaussianBlur(65));base=Image.new('RGBA',(1080,1920),(0,0,0,0));base.putalpha(mask)
layers['s02']=textlayer('s02',['IT CAME FROM','OLD MAN SCROOGE’S','COUNTING-HOUSE!'],[65,160,260],[85,82,100],base)
layers['s06a']=textlayer('s06a',['GOODWILL','TO NONE!'],[200,330],[118,130])
layers['s06b']=textlayer('s06b',['TERROR','TO ALL!'],[200,330],[128,140])
layers['s08']=textlayer('s08',['MUST DESTROY','CHRISTMAS!'],[1510,1610],[85,96])
layers['s09']=textlayer('s09',['NO REFUNDS.'],[1560],[100])
# Oversized optical-style title: hand-cut offset white letters, sparse radiating streaks.
im=Image.new('RGBA',(1080,1920),(10,10,10,255));d=ImageDraw.Draw(im)
for x,y in [(0,250),(1080,180),(0,1600),(1080,1750),(120,0),(970,1920)]:d.line((540,970,x,y),fill=(45,45,45),width=3)
textlayer('title',['AAH!','HUMBUG!','A MONSTER','OF A CHRISTMAS!'],[570,850,1325,1425],[260,220,84,84],im)
run(['ffmpeg','-v','error','-n','-loop','1','-framerate','24','-i',str(E/'title.png'),'-vf','format=yuv420p,noise=alls=5:allf=t','-frames:v','96','-c:v','libx264','-preset','fast','-crf','18','-an',str(E/'title.mp4')])
layout=[('S01','s06',0,48),('S02','s02',48,96),('S03','s03',12,36),('S04','s04',24,48),('S05','s05',12,36),('S06','s06',72,72),('S07','s07',12,108),('S08','s08',12,96),('T01',None,0,96),('S09','s08',144,36)]
segments=[];at=0;tracks=[]
for i,(shot,src,start,frames) in enumerate(layout):
 source=W/rows[src]['path'] if src else E/'title.mp4';out=E/f'{i:02d}-{shot}.mp4'
 args=['ffmpeg','-v','error','-n','-i',str(source)]
 overlay=[layers[shot.lower()]] if shot.lower() in layers else []
 if shot=='S06':overlay=[layers['s06a'],layers['s06b']]
 for layer in overlay:args+=['-i',str(layer)]
 chain=f'[0:v]trim=start_frame={start}:end_frame={start+frames},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[v0]'
 for j,layer in enumerate(overlay):
  enabled=":enable='lt(t,1.5)'" if shot=='S06' and j==0 else ":enable='gte(t,1.5)'" if shot=='S06' else ''
  chain+=f';[v{j}][{j+1}:v]overlay=0:0{enabled}[v{j+1}]'
 args+=['-filter_complex',chain,'-map',f'[v{len(overlay)}]','-an','-frames:v',str(frames),'-r','24','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p',str(out)];run(args)
 segment={'label':shot,'shot':shot,'frame':at,'frames':frames,'sourceFrame':start,'source':str(source.relative_to(W)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'render':str(out.relative_to(W))}
 if src:segment['clipId']='clip_'+rows[src]['sha256'];tracks.append({'id':shot+'-native','source':rows[src]['path'],'inFrame':start,'frames':frames,'atFrame':at,'gainDb':-5 if shot in ('S03','S05') else -8,'fadeInFrames':1,'fadeOutFrames':2,'highpassHz':65,'lowpassHz':8500})
 segments.append(segment);at+=frames;print('Rendered',shot,flush=True)
(E/'concat.txt').write_text(''.join("file '"+Path(s['render']).name+"'\n" for s in segments))
run(['ffmpeg','-v','error','-n','-f','concat','-safe','0','-i',str(E/'concat.txt'),'-c','copy',str(E/'picture.mp4')])
# Temporary original mono creature-feature cues, synthesized locally.
rate=48000;n=at*2000;audio=np.zeros(n,dtype=np.float64);rng=np.random.default_rng(421)
def cue(t,length,kind,f=110,amp=.15):
 begin=round(t*rate);count=min(round(length*rate),n-begin);x=np.arange(count)/rate
 if kind=='bell':z=(np.sin(2*np.pi*f*x)+.22*np.sin(2*np.pi*f*2.76*x))*np.exp(-x*4)
 elif kind=='brass':
  phase=2*np.pi*f*x+.006*np.sin(2*np.pi*5*x);z=sum(np.sin(k*phase)/k for k in range(1,9));z*=np.minimum(x/.025,1)*np.exp(-x*2.8)
 elif kind=='theremin':z=np.sin(2*np.pi*(f*x+28*x*x)+.2*np.sin(2*np.pi*6*x))*np.sin(np.pi*x/length)**2
 elif kind=='thud':z=(np.sin(2*np.pi*(70*x-7*x*x))+.2*rng.normal(size=count))*np.exp(-x*12)
 elif kind=='click':z=rng.normal(size=count)*np.exp(-x*110)
 audio[begin:begin+count]+=amp*z
for t,f in [(0,660),(.55,830),(1.1,740)]:cue(t,.8,'bell',f,.075)
for t in [2,6,7.5,9.5,11,14,22]:
 for f in [82.4,116.5,164.8]:cue(t,1.4,'brass',f,.075)
cue(8.25,.5,'thud',amp=.25)
cue(14,4.5,'theremin',185,.055)
for t in [18.6,18.77,19.3,19.49,20.2]:cue(t,.09,'click',amp=.1)
cue(21.2,.7,'bell',880,.065)
for f in [73.4,103.8,146.8]:cue(22,3.6,'brass',f,.11)
cue(26.55,.1,'click',amp=.12);cue(27.1,.75,'brass',82.4,.18)
audio=np.clip(audio,-.85,.85);audio[:240]*=np.linspace(0,1,240);audio[-480:]*=np.linspace(1,0,480)
with wave.open(str(E/'score-temp.wav'),'wb') as out:out.setnchannels(2);out.setsampwidth(2);out.setframerate(rate);out.writeframes((np.repeat(audio[:,None],2,axis=1)*32767).astype('<i2').tobytes())
tracks.append({'id':'local-score','source':str((E/'score-temp.wav').relative_to(W)),'atFrame':0,'gainDb':-3})
mix={'schemaVersion':1,'fps':24,'frames':at,'tracks':tracks,'master':{'targetLufs':-16,'truePeakDbtp':-1.5}}
(E/'mix.json').write_text(json.dumps(mix,indent=2)+'\n')
run(['node','tools/production/mix.mjs',str(W),'edit/v1/mix.json','edit/v1/complete.wav','--report=edit/v1/mix-report.json'])
run(['ffmpeg','-v','error','-n','-i',str(E/'picture.mp4'),'-i',str(E/'complete.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(at/24),str(F/'film.mp4')])
manifest={'schemaVersion':1,'title':'AAH! HUMBUG!','version':V,'fps':24,'frames':at,'width':1080,'height':1920,'durationSeconds':at/24,'segments':segments,'sha256':hashlib.sha256((F/'film.mp4').read_bytes()).hexdigest(),'limitations':['Tiny Tim not yet generated; insert before title in next edit.','Opening reuses calm start of carolers panic take; no shadow effect.','No announcer recording; counting-house line is on-screen text.','Temporary local score and native clip sound; real-time listening pending.'],'recipe':'tools/ah-humbug/rough-cut.py'}
(F/'edit-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Rough cut:',at,'frames',at/24,'seconds',flush=True)
