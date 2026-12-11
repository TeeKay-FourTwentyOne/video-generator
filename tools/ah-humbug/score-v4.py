"""Original continuous B-movie orchestral/theremin score, local instruments only."""
from pathlib import Path
import json,subprocess,wave
import numpy as np
E=Path('data/workspace/ah-humbug-v1/edit/v4');E.mkdir(parents=True,exist_ok=True)
notes=[]
def note(t,d,p,n,v):
 if t<31.75:notes.append(dict(t=t,d=min(d,31.75-t),p=p,n=n,v=v))
# Nervous chromatic strings throughout: minor/diminished ostinato, 144 BPM.
beat=60/144
for i in range(153):
 t=i*beat/2
 if t>=31.75:break
 root=[48,48,46,47][int(t/3.333)%4]
 pitch=root+[0,7,12,13,12,7,6,7][i%8]
 note(t,.19,48,pitch,49 if t<2 else 63)
 if i%4==0:note(t,.7,43,root-12,74)
# Sustained eerie string chords keep the bed connected across every edit.
for t in np.arange(0,31.75,1.6667):
 root=[48,46,47,45][int(t/3.333)%4]
 for n in [root,root+3,root+6,root+11]:note(float(t),1.8,48,n,36)
# Melodramatic horn motif: rising tritone, descending semitones.
for t in [2,6,13.25,14.75,17.75,22.25,26.25]:
 for dt,d,n in [(0,.55,48),(.625,.35,54),(1.04,.35,53),(1.46,.65,48)]:
  for p,octave,v in [(60,12,88),(57,0,80)]:note(t+dt,d,p,n+octave,v)
 for n in [36,42,48]:note(t,.85,61,n,82)
 note(t,1.0,47,36,110)
# Chromatic runs and timpani rolls into the creature and title reveals.
for end in [7.5,17.75,26.25]:
 for j in range(12):note(end-1+j/12,.11,48,60+j,65+j*2)
 for j in range(8):note(end-.8+j*.1,.15,47,36,50+j*7)
for t,n in [(0,84),(.42,88),(.84,87),(1.25,83),(20.5,84),(21,83),(30.3,84)]:note(t,.8,14,n,60)
for dt,n in [(0,48),(.42,54),(.84,55),(1.25,60),(2.1,48)]:
 for x in [0,3,6]:note(26.25+dt,1.1,61,n+x,100)
for n in [36,42,48,60]:note(30.65,1.1,61,n,110)
(E/'score-notes.json').write_text(json.dumps(notes))
subprocess.run(['swift','tools/ah-humbug/score-v3.swift',str(E/'score-notes.json'),str(E/'orchestra.caf')],check=True)
raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(E/'orchestra.caf'),'-ac','1','-ar','48000','-f','f32le','-'])
a=np.frombuffer(raw,dtype='<f4').astype(float);a/=max(abs(a).max(),.001);a*=.45
sr=48000;t=np.arange(len(a))/sr
# Theremin portamento with generous vibrato, continuous but shaped into phrases.
f=310*2**((3*np.sin(2*np.pi*t/8)+2*np.sin(2*np.pi*t/3.7))/12)*(1+.014*np.sin(2*np.pi*5.7*t))
phase=2*np.pi*np.cumsum(f)/sr
theremin=(np.sin(phase)+.12*np.sin(2*phase))*.055*(.5+.5*np.sin(np.pi*t/4)**2)
a+=theremin
# Short mono room slap, limited bandwidth, gentle saturation for period recording texture.
for delay,g in [(.071,.16),(.119,.1),(.181,.06)]:
 k=int(delay*sr);a[k:]+=a[:-k].copy()*g
# Keep music audible under Tim but duck it to preserve the native shout.
duck=np.ones(len(a));start,end=13.85,17.8
mask=(t>=start)&(t<end);duck[mask]=.28
ramp=.15
mask=(t>=start-ramp)&(t<start);duck[mask]=1-.72*(t[mask]-(start-ramp))/ramp
mask=(t>=end)&(t<end+ramp);duck[mask]=.28+.72*(t[mask]-end)/ramp
a*=duck;a=np.tanh(a*1.2)*.8;a[:480]*=np.linspace(0,1,480);a[-2400:]*=np.linspace(1,0,2400)
with wave.open(str(E/'score.wav'),'wb') as o:o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes())
print('Original continuous score rendered',len(notes),'notes')
