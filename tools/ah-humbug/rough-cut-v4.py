"""Tim after S06, continuous original local score. Preserve every v3 picture segment."""
from pathlib import Path
import json,subprocess,shutil,hashlib
W=Path('data/workspace/ah-humbug-v1');E=W/'edit/v4';F=W/'final/v4';F.mkdir(parents=True,exist_ok=True)
assert not (F/'film.mp4').exists()
def run(a):subprocess.run(a,check=True,stdout=subprocess.DEVNULL)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
base=json.loads((W/'final/v3/edit-manifest.json').read_text());old={s['shot']:s for s in base['segments']};replacement=json.loads((W/'notes/motion-intake-s07-v02.json').read_text())
segments=[];tracks=[];at=0;preservation=[]
for i,shot in enumerate(['S01','S02','S03','S04','S05','S06','S10','S07','S08','T01','S09']):
 s=dict(old[shot]);s['frame']=at;dest=E/f'{i:02d}-{shot}.mp4'
 shutil.copy2(W/s['render'],dest);preservation.append({'shot':shot,'v3':s['render'],'v4':str(dest.relative_to(W)),'sha256':sha(dest),'byteIdentical':sha(dest)==sha(W/s['render'])})
 s['render']=str(dest.relative_to(W));segments.append(s)
 if shot!='T01':tracks.append(dict(id=shot+'-native',source=s['source'],inFrame=s['sourceFrame'],frames=s['frames'],atFrame=at,gainDb=-2 if shot=='S10' else -5 if shot in ['S03','S05'] else -8,fadeInFrames=1,fadeOutFrames=2,highpassHz=65,lowpassHz=8500))
 at+=s['frames']
(E/'concat.txt').write_text(''.join("file '"+Path(s['render']).name+"'\n" for s in segments))
run(['ffmpeg','-v','error','-n','-f','concat','-safe','0','-i',str(E/'concat.txt'),'-c','copy',str(E/'picture.mp4')])
tracks.append(dict(id='original-continuous-score',source='edit/v4/score.wav',atFrame=0,gainDb=-5,highpassHz=70,lowpassHz=7500))
(E/'mix.json').write_text(json.dumps(dict(schemaVersion=1,fps=24,frames=at,tracks=tracks,master=dict(targetLufs=-16,truePeakDbtp=-1.5)),indent=2))
run(['node','tools/production/mix.mjs',str(W),'edit/v4/mix.json','edit/v4/complete.wav','--report=edit/v4/mix-report.json'])
run(['ffmpeg','-v','error','-n','-i',str(E/'picture.mp4'),'-i',str(E/'complete.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(at/24),str(F/'film.mp4')])
base.update(version='v4',segments=segments,sha256=sha(F/'film.mp4'),baseVersion='v3',recipe='tools/ah-humbug/rough-cut-v4.py',musicRecipe=['tools/ah-humbug/score-v4.py','tools/ah-humbug/score-v3.swift'])
base['limitations']=['Opening reuses calm carolers footage without shadow.','Announcer not recorded; counting-house line remains on screen.','Real-time listening and director review pending.']
(F/'edit-manifest.json').write_text(json.dumps(base,indent=2));(W/'qa/v4-preservation.json').write_text(json.dumps(preservation,indent=2))
print('v4 complete:',at,'frames')
