#!/usr/bin/env python3
"""Tempo, first beat, level contour and biggest onsets of a music take. usage: music-check.py FILE"""
import subprocess, sys, tempfile, wave
import numpy as np
tmp = tempfile.NamedTemporaryFile(suffix='.wav', delete=False).name
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', sys.argv[1], '-ac', '1', '-ar', '22050', tmp], check=True)
w = wave.open(tmp); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768
hop, n = 256, 1024
fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
flux = np.maximum(0, np.diff(np.log1p(np.abs(np.fft.rfft(fr, axis=1)) * 50), axis=0)).sum(1); flux -= flux.mean()
fps = sr / hop
ac = np.correlate(flux, flux, 'full')[len(flux) - 1:]
cands = sorted(((sum(ac[int(round(60 / b * fps * k))] for k in (1, 2, 4, 8)), b) for b in np.arange(80, 130, 0.25)), reverse=True)
bpm = cands[0][1]; per = 60 / bpm * fps
ph = max(np.arange(0, per, 0.5), key=lambda p: flux[(p + np.arange(0, len(flux) - per, per)).astype(int)].sum())
print('duration', round(len(x) / sr, 2), 'bpm', [float(b) for _, b in cands[:4]], 'first beat', round(ph / fps, 3))
print('dB per 0.5 s:', ' '.join(f'{20 * np.log10(np.sqrt((x[int(t * sr):int((t + .5) * sr)] ** 2).mean()) + 1e-9):.0f}' for t in np.arange(0, len(x) / sr - .5, .5)))
lowband = np.abs(np.fft.rfft(fr, axis=1))[:, :8].sum(1)
print('bass per 2.5 s bar:', ' '.join(f'{lowband[int(t * fps):int((t + 2.5) * fps)].mean():.0f}' for t in np.arange(0, 30, 2.5)))
