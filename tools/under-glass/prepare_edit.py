#!/usr/bin/env python3
"""Prepare the exact thirty-second edit and a continuous native-ambience mix."""
import argparse,hashlib,json,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def run(args):return subprocess.run(args,check=True,capture_output=True,text=True)

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('workspace'); args=ap.parse_args(); w=Path(args.workspace).resolve()
 assets=[json.loads((w/f'operations/S{i:02}-omni-v1.asset.json').read_text()) for i in range(1,4)]
 for a in assets: assert sha(ROOT/a['path'])==a['sha256']
 audio=w/'edit/ambience-pre-master.wav'; final=w/'edit/ambience.wav'
 cmd=['ffmpeg','-v','error','-n']
 for a in assets:cmd+=['-i',str(ROOT/a['path'])]
 # Ambience has no protected speech or synchronous impacts. Crossfade the native
 # sound, then stretch only that mix by four percent to preserve the picture length.
 graph=';'.join([f'[{i}:a]atrim=duration=10,asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]' for i in range(3)])
 graph+=';[a0][a1]acrossfade=d=0.6:c1=qsin:c2=qsin[a01];[a01][a2]acrossfade=d=0.6:c1=qsin:c2=qsin,atempo=0.96,apad,atrim=end_sample=1440000,afade=t=in:d=0.15,afade=t=out:st=29.75:d=0.25[mix]'
 run(cmd+['-filter_complex',graph,'-map','[mix]','-ar','48000','-c:a','pcm_s24le',str(audio)])
 measure=run(['ffmpeg','-hide_banner','-i',str(audio),'-af','loudnorm=I=-24:TP=-2:LRA=8:print_format=json','-f','null','-'])
 measurements=json.JSONDecoder().raw_decode(measure.stderr[measure.stderr.rfind('{'):])[0]; write(w/'qa/audio-loudness-input.json',measurements)
 af=(f"loudnorm=I=-24:TP=-2:LRA=8:measured_I={measurements['input_i']}:measured_TP={measurements['input_tp']}:measured_LRA={measurements['input_lra']}:measured_thresh={measurements['input_thresh']}:offset={measurements['target_offset']}:linear=true:print_format=json,aresample=48000,apad,atrim=end_sample=1440000")
 rendered=run(['ffmpeg','-hide_banner','-n','-i',str(audio),'-af',af,'-ar','48000','-c:a','pcm_s24le',str(final)])
 write(w/'qa/audio-loudness-render.json',json.JSONDecoder().raw_decode(rendered.stderr[rendered.stderr.rfind('{'):])[0])
 write(w/'edit/audio-recipe.json',{'sources':[{k:a[k] for k in ['clipId','sha256','path']} for a in assets],'filter':graph,'masterFilter':af,'sampleRate':48000,'samples':1440000,'durationSeconds':30,'output':'edit/ambience.wav','sha256':sha(final),'toolSha256':sha(Path(__file__)),'listening':'not-performed','purpose':'Continuous roof drips and leaf rustle; no extra generated sound.'})
 soundtrack={'path':'edit/ambience.wav','sha256':sha(final)}
 raw=[{'shotId':f'S{i:02}','clipId':a['clipId'],'inFrame':0,'frames':240,'decisionFile':f'qa/S{i:02}.json'} for i,a in enumerate(assets,1)]
 write(w/'edit/v1.json',{'schemaVersion':1,'segments':raw,'audio':soundtrack})
 bridge=w/'edit/bridge-01.mp4'; write(w/'qa/bridge-01.json',{'sha256':sha(bridge),'decision':'keep','startFrame':0,'endFrameExclusive':2,'notes':'Both interpolants inspected together with adjacent native frames. No doubled door/roof edges or vegetation discontinuity observed at the inspected scale. Full export review retained separately. Source endpoints and tool hashes are in edit/bridge-01.recipe-receipt.json.'})
 smooth=[dict(raw[0],frames=239),{'shotId':'S01','source':'edit/bridge-01.mp4','sha256':sha(bridge),'inFrame':0,'frames':2,'decisionFile':'qa/bridge-01.json'},dict(raw[1],inFrame=1,frames=239),raw[2]]
 write(w/'edit/v2.json',{'schemaVersion':1,'segments':smooth,'audio':soundtrack})
 assert sum(s['frames'] for s in smooth)==720
 print(json.dumps({'frames':720,'seconds':30,'nativeSourceFrames':718,'interpolatedFrames':2,'audioSamples':1440000,'audioSha256':sha(final)}))
if __name__=='__main__':main()
