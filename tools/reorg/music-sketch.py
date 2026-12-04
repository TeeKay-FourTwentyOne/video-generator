#!/usr/bin/env python3
"""Locally synthesized calypso sketch for Reorg: a tempo grid to cut picture against.

96 BPM, 4/4, one bar = 2.5 s, twelve bars = 30 s. Proposed reorg hits fall on
bar lines: bar 3 (5.0 s), bar 6 (12.5 s), bar 10 (22.5 s). No provider calls.
usage: music-sketch.py OUT_DIR
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

SR, BPM, BARS = 44100, 96, 12
BAR = 240 / BPM
STEP = BAR / 16
N = int(SR * BAR * BARS)
rng = np.random.default_rng(5)
NOTE = {n: i for i, n in enumerate(['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'])}


def hz(name):
    return 440 * 2 ** ((NOTE[name[:-1]] + 12 * (int(name[-1]) + 1) - 69) / 12)


def put(buf, t, sig, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[:N - i] * gain
    buf[0, i:i + len(sig)] += sig * (1 - max(0, pan))
    buf[1, i:i + len(sig)] += sig * (1 + min(0, pan))


def steelpan(f, dur=0.6, roll=False):
    t = np.arange(int(SR * dur)) / SR
    bend = 1 + 0.004 * np.exp(-t * 30)
    s = sum(a * np.sin(2 * np.pi * f * h * bend * t + p) * np.exp(-t * d)
            for h, a, d, p in ((1, 1.0, 5.5, 0), (2, 0.55, 8, 0.3), (3.01, 0.14, 13, 1.1), (4, 0.3, 11, 0.5), (5.98, 0.06, 20, 0)))
    s *= np.minimum(1, t / 0.003)
    if roll:
        s = sum(np.roll(s, int(SR * 0.085 * k)) * (t >= 0.085 * k) * 0.8 for k in range(int(dur / 0.085) - 3))
        s *= np.minimum(1, (dur - t) / 0.25)
    return s


def bass(f, dur=0.5):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 4) * np.minimum(1, t / 0.005)


def noise(dur, decay, lo=0.0):
    n = rng.standard_normal(int(SR * dur)) * np.exp(-np.arange(int(SR * dur)) / SR * decay)
    return n - lo * np.convolve(n, np.ones(24) / 24, 'same')


def bell(f=820, dur=0.18):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 1.47 * t)) * np.exp(-t * 28)


def drum(f, dur=0.22):
    t = np.arange(int(SR * dur)) / SR
    return np.sin(2 * np.pi * f * (1 + 0.8 * np.exp(-t * 40)) * t) * np.exp(-t * 16)


CHORDS = ['C', 'C', 'C', 'F', 'G', 'C', 'F', 'G', 'C', 'F', 'G', 'C']
MEL = {'C': ['E4', 'G4', 'C5', 'G4', 'E5', 'D5', 'C5'], 'F': ['F4', 'A4', 'C5', 'A4', 'F5', 'E5', 'C5'], 'G': ['G4', 'B4', 'D5', 'B4', 'F5', 'D5', 'B4']}
THIRD = {'C': ['C4', 'E4', 'G4', 'E4', 'C5', 'B4', 'G4'], 'F': ['C4', 'F4', 'A4', 'F4', 'C5', 'C5', 'A4'], 'G': ['D4', 'G4', 'B4', 'G4', 'D5', 'B4', 'G4']}
STAB = {'C': ['E3', 'G3', 'C4'], 'F': ['F3', 'A3', 'C4'], 'G': ['F3', 'G3', 'B3']}
ROOT = {'C': ('C2', 'G2'), 'F': ('F2', 'C3'), 'G': ('G2', 'D3')}
RHY = [0, 3, 6, 8, 10, 12, 14]
BELL = [0, 3, 4, 6, 8, 11, 12, 14]

out = np.zeros((2, N))
for b, ch in enumerate(CHORDS):
    t0 = b * BAR
    full, warm, last = b >= 2, b >= 5, b == BARS - 1
    thin = 0.55 if b < 2 else 1.0
    if last:
        for n_ in ('C4', 'E4', 'G4', 'C5'):
            put(out, t0, steelpan(hz(n_), 1.9, roll=True), 0.16)
        put(out, t0, bass(hz('C2'), 1.5), 0.5)
        put(out, t0 + 8 * STEP, steelpan(hz('C5'), 1.2), 0.3)
        put(out, t0 + 8 * STEP, steelpan(hz('C4'), 1.2), 0.25)
        continue
    for k, s in enumerate(RHY):
        put(out, t0 + s * STEP, steelpan(hz(MEL[ch][k])), 0.30 * thin, -0.2)
        if warm:
            put(out, t0 + s * STEP, steelpan(hz(THIRD[ch][k])), 0.17, 0.3)
    for s in range(16):
        put(out, t0 + s * STEP, noise(0.05, 70, 1.0), (0.05 if s % 4 == 2 else 0.028) * (1 if full else 0.6), 0.4)
    if full:
        r, f5 = ROOT[ch]
        for s, n_ in ((0, r), (6, f5), (8, r), (14, f5)):
            put(out, t0 + s * STEP, bass(hz(n_)), 0.5)
        for s in BELL:
            put(out, t0 + s * STEP, bell(), 0.05, -0.5)
        for s in (2, 6, 10, 14):
            for n_ in STAB[ch]:
                put(out, t0 + s * STEP, steelpan(hz(n_), 0.3), 0.08, 0.5)
        for s in (0, 8):
            put(out, t0 + s * STEP, drum(62, 0.25), 0.5)
    if warm:
        for s, f in ((6, 210), (7, 210), (14, 160), (15, 250)):
            put(out, t0 + s * STEP, drum(f, 0.18), 0.16, 0.2)
    if b + 1 in (2, 5, 9):   # pickup fill into each reorg bar
        for k in range(6):
            put(out, t0 + (10 + k) * STEP, drum(180 + 30 * k, 0.14), 0.14 + 0.03 * k)
for b in (2, 5, 9):          # the reorg hits
    put(out, b * BAR, noise(1.2, 3.5, 0.9), 0.12)
    put(out, b * BAR, drum(48, 0.5), 0.7)
wet = np.zeros_like(out)
for d, g in ((0.031, 0.3), (0.047, 0.24), (0.073, 0.18), (0.113, 0.12)):
    k = int(d * SR)
    wet[:, k:] += out[::-1, :-k] * g
mix = out + 0.5 * wet
mix = np.tanh(mix * 1.4)
mix *= 10 ** (-3 / 20) / np.abs(mix).max()
dest = Path(sys.argv[1]); dest.mkdir(parents=True, exist_ok=True)
with wave.open(str(dest / 'calypso-sketch-v1.wav'), 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix.T * 32767).astype('<i2').tobytes())
grid = {'bpm': BPM, 'meter': '4/4', 'barSeconds': BAR, 'bars': BARS, 'key': 'C major', 'chords': CHORDS,
        'proposedReorgHits': [{'bar': 3, 'time': 5.0}, {'bar': 6, 'time': 12.5}, {'bar': 10, 'time': 22.5}],
        'finalChord': {'bar': 12, 'time': 27.5}, 'lastStab': 28.75,
        'rms_dbfs': round(float(20 * np.log10(np.sqrt((mix ** 2).mean()))), 1)}
(dest / 'tempo-grid.json').write_text(json.dumps(grid, indent=2) + '\n')
print(json.dumps(grid))
