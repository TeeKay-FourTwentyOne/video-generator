#!/usr/bin/env python3
"""Local temporary dialogue, original five-second music, foley and recorded door."""
import argparse
import hashlib
import json
import subprocess
import wave
from pathlib import Path
import numpy as np
from scipy import signal

SR=48000
LENGTH=52
LINES=[
    ('presenter-01','Daniel',174,5.55,"Good morning. I'll keep this brief."),
    ('presenter-02','Daniel',182,9.25,'The reporting structure is largely unchanged.'),
    ('presenter-03','Daniel',180,14.65,'Revenue continues to move in the right direction.'),
    ('presenter-04','Daniel',172,21.35,'And, for comparison,'),
    ('presenter-05','Daniel',170,23.75,'the prior year actuals.'),
    ('presenter-06','Daniel',176,31.75,'That brings us to questions.'),
    ('attendee-01','Samantha',170,41.15,'Could you go back one?'),
    ('presenter-07','Daniel',169,43.55,'Of course.'),
]


def wav(path,data):
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR)
        f.writeframes((np.clip(data,-1,1)*32767).astype('<i2').tobytes())


def decode(path):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-f','f32le','-ac','1','-ar',str(SR),'-']),dtype='<f4').copy()


def pan(mono,p=0):
    return mono[:,None]*np.array([np.sqrt((1-p)/2),np.sqrt((1+p)/2)])[None,:]


def add(track,mono,start,gain=1,p=0):
    idx=round(start*SR);n=min(len(mono),len(track)-idx)
    track[idx:idx+n]+=pan(mono[:n]*gain,p)


def build(root, voices=None, version='temp-v1', gain_db=0):
    out=root/'audio'/version
    if (out/'complete.wav').exists(): raise FileExistsError('Choose a new mix version')
    out.mkdir(parents=True,exist_ok=True)
    tracks={name:np.zeros((SR*LENGTH,2),np.float64) for name in ['voices','music','ambience','effects','door']}
    rng=np.random.default_rng(532)
    notes=[]
    for name,voice,rate,start,text in LINES:
        source=(voices/(name+'.mp3')) if voices else out/(name+'.aiff')
        if voices:
            if not source.exists(): raise FileNotFoundError(source)
        elif not source.exists(): subprocess.run(['say','-v',voice,'-r',str(rate),'-o',str(source),text],check=True)
        data=decode(source)
        # Trim the output padding so that the cue is the first syllable.
        active=np.flatnonzero(np.abs(data)>0.003)
        if len(active): data=data[max(0,active[0]-int(.025*SR)):min(len(data),active[-1]+int(.10*SR))]
        rms=np.sqrt(np.mean(data*data));data*=min(.064/max(rms,1e-6),.42/max(np.max(np.abs(data)),1e-6))
        data=signal.sosfilt(signal.butter(2,6000,fs=SR,output='sos'),data)
        # Small room return, kept well below the direct voice.
        room=data.copy()
        for delay,gain in [(0.023,.10),(.047,.06),(.081,.035)]:
            n=int(delay*SR);room[n:]+=data[:-n]*gain
        add(tracks['voices'],room,start,p=.32 if name.startswith('attendee') else -.16)
        notes.append({'id':name,'voice':('ElevenLabs Sarah' if name.startswith('attendee') else 'ElevenLabs Roger') if voices else voice,'rate':None if voices else rate,'start':start,'end':start+len(data)/SR,'text':text,'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'status':'ElevenLabs source; listening pending' if voices else 'temporary local synthesis; listening pending'})
    # An intentionally bland five-second corporate sting, with a short final cadence.
    for start,midi,dur,level in [(0,60,1.25,.033),(1.25,65,1.25,.032),(2.5,67,1.25,.032),(3.75,60,1.25,.033)]:
        t=np.arange(round(dur*SR))/SR
        chord=np.zeros(len(t))
        for interval in [0,4,7,12]:
            hz=440*2**((midi+interval-69)/12)
            chord+=np.sin(2*np.pi*hz*t)*np.exp(-2.4*t)+.12*np.sin(4*np.pi*hz*t)*np.exp(-5*t)
        env=np.minimum(1,t/.016)*np.minimum(1,(dur-t)/.18)
        add(tracks['music'],chord*env,start,level)
    for i,midi in enumerate([72,76,79,76,77,81,79,74,76,72]):
        t=np.arange(round(.45*SR))/SR;hz=440*2**((midi-69)/12)
        note=(np.sin(2*np.pi*hz*t)+.3*np.sin(4*np.pi*hz*t))*np.exp(-10*t)*np.minimum(1,t/.006)
        add(tracks['music'],note,i*.5,.023,p=(i%2-.5)*.25)
    tracks['music'][5*SR:]=0
    # Ventilation has no rhythmic modulation. The long still hold stays otherwise empty.
    noise=rng.normal(0,1,SR*LENGTH)
    air=signal.sosfilt(signal.butter(2,[85,780],btype='bandpass',fs=SR,output='sos'),noise)
    air*=.0028/max(np.sqrt(np.mean(air*air)),1e-9)
    t=np.arange(len(air))/SR
    air+=.0007*np.sin(2*np.pi*120*t)
    tracks['ambience']=pan(air,-.06)
    # Let the door tail be the final event, with room air receding under it.
    tracks['ambience'][int(50.4*SR):int(50.9*SR)]*=np.linspace(1,0,int(.5*SR))[:,None]
    tracks['ambience'][int(50.9*SR):]=0
    timeline=json.loads((root/'sources/picture-v2/timeline.json').read_text())
    for i,cue in enumerate(timeline['clicks']):
        start=cue['frame']/24
        t=np.arange(int(.048*SR))/SR
        click=rng.normal(0,1,len(t))*np.exp(-t*145)
        click=signal.sosfilt(signal.butter(1,1700,btype='highpass',fs=SR,output='sos'),click)
        add(tracks['effects'],click,start,.065,p=-.16)
        # Foot contact occurs at the end of the single permitted action.
        contact=start+cue['durationFrames']/24-.045
        if cue['frame']==540: continue # leap interrupted before contact
        t=np.arange(int(.105*SR))/SR
        hz=1270-620*t/.105
        squeak=np.sin(2*np.pi*np.cumsum(hz)/SR)*(np.sin(np.pi*t/.105)**1.7)
        squeak+=.12*np.sin(2*np.pi*np.cumsum(hz*2.03)/SR)*np.sin(np.pi*t/.105)
        add(tracks['effects'],squeak,contact,.019,p=.15)
    # A small plastic clicker comes to rest, ending before the six-second hold.
    t=np.arange(int(.14*SR))/SR
    putdown=(np.sin(2*np.pi*230*t)+.4*rng.normal(0,1,len(t)))*np.exp(-t*55)
    add(tracks['effects'],putdown,34.5,.045,p=-.16)
    door=decode(root/'audio/recorded-door.mp3')
    door=signal.sosfilt(signal.butter(2,4200,fs=SR,output='sos'),door)
    door*=.22/max(np.max(np.abs(door)),1e-9)
    tail=np.zeros(len(door)+int(.33*SR));tail[:len(door)]=door
    for delay,gain in [(.031,.18),(.073,.10),(.121,.055),(.206,.035)]:
        n=int(delay*SR);tail[n:n+len(door)]+=door*gain
    add(tracks['door'],tail,50.25,p=.4)
    for name in tracks: tracks[name]*=10**(gain_db/20)
    for name,data in tracks.items(): wav(out/(name+'.wav'),data)
    mix=sum(tracks.values())
    assert np.max(np.abs(mix))<.95
    assert not np.any(tracks['music'][5*SR:])
    # 34.75–41.15 is an objectively speech/music/effects-free room hold.
    for name in ['voices','music','effects','door']:
        assert not np.any(tracks[name][int(34.75*SR):int(41.15*SR)]),name
    wav(out/'complete.wav',mix)
    report={'duration':LENGTH,'sampleRate':SR,'temporaryVoices':not bool(voices),'gainDb':gain_db,'cueSheet':notes,'musicEnds':5,'ventilationOnlyHold':[34.75,41.15],'recordedDoorStart':50.25,'peakDbFS':float(20*np.log10(np.max(np.abs(mix)))),'listening':'not performed','stems':list(tracks)}
    (out/'audio-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('workspace',type=Path)
    parser.add_argument('--voices',type=Path);parser.add_argument('--version',default='temp-v1')
    parser.add_argument('--gain-db',type=float,default=0)
    args=parser.parse_args();build(args.workspace,args.voices,args.version,args.gain_db)
