#!/usr/bin/env python3
"""Inspect the delivered encode at slide joins against native DrawingML renders."""
import argparse
import hashlib
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def check(root, version):
    delivery = json.loads((root / 'final' / version / 'delivery.json').read_text())
    movie = root / delivery['output']
    digest = hashlib.sha256(movie.read_bytes()).hexdigest()
    assert digest == delivery['sha256']
    assert delivery['expected']['frames'] == 1248
    timeline = json.loads((root / 'sources/picture-v2/timeline.json').read_text())
    boundaries = [s['frame'] for s in timeline['segments'][1:]]
    indices = sorted({0, 900, 1247, *[n for b in boundaries for n in (b-1, b)]})
    folder = root / 'qa' / ('decoded-' + version)
    folder.mkdir(exist_ok=False)
    select = '+'.join(f'eq(n,{n})' for n in indices)
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-i', str(movie), '-vf',
                    'select=' + select.replace(',', r'\,'), '-fps_mode', 'vfr',
                    str(folder / 'frame-%03d.png')], check=True)
    rows = []
    sheet = Image.new('RGB', (1280, math.ceil(len(indices)/2)*390), '#e7ebee')
    draw = ImageDraw.Draw(sheet)
    for i, frame in enumerate(indices):
        decoded = Image.open(folder / f'frame-{i+1:03d}.png').convert('RGB')
        slide = timeline['images'][frame]['slide']
        native = Image.open(root / 'render/keynote-v2' / f'slide-{slide:03d}.png').convert('RGB')
        assert decoded.size == native.size == (1920, 1080)
        error = np.asarray(decoded, dtype=np.float32)-np.asarray(native, dtype=np.float32)
        mse = float(np.mean(error**2))
        psnr = 10*math.log10(255**2/mse) if mse else 100.0
        rows.append({'editFrame': frame, 'sourceSlide': slide, 'psnrDb': psnr,
                     'meanAbsoluteRgbError': float(np.mean(np.abs(error)))})
        x, y = (i % 2)*640, (i // 2)*390
        sheet.paste(decoded.resize((640, 360)), (x, y))
        draw.text((x+8, y+367), f'Frame {frame} / {frame/24:.3f} s', fill='#22343d')
    sheet.save(folder / 'contact.jpg', quality=93)
    result = {'filmSha256': digest, 'frames': 1248, 'comparison':
              'Decoded final encode versus native Keynote-rendered PNG; no pixel identity claim',
              'minPsnrDb': min(r['psnrDb'] for r in rows), 'samples': rows,
              'visualInspection': 'pending', 'listening': 'not-claimed'}
    (folder / 'comparison.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'sha256': digest, 'sampledFrames': len(rows),
                      'minPsnrDb': result['minPsnrDb'], 'contact': str(folder/'contact.jpg')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('workspace', type=Path)
    parser.add_argument('version')
    args = parser.parse_args()
    check(args.workspace, args.version)
