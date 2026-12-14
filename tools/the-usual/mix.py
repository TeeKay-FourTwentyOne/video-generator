"""Reconstruct the approved 27-second stereo mix from the retained WAV sources."""
from argparse import ArgumentParser
from pathlib import Path
import hashlib
import json
import subprocess as sp

import numpy as np
from scipy import signal
from scipy.io.wavfile import write
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from trio import trio


def render(inputs, out):
    # Cut points in the approved picture. Each frame is 2,000 samples.
    menu, present, taste, pie, room, bow = [
        f / 24 for f in (67, 170, 295, 429, 478, 576)
    ]
    hit = 443 / 24
    out.mkdir(parents=True, exist_ok=False)
    sr = 48000
    total = 648 / 24

    def db(v):
        return 10 ** (v / 20)

    def rms(x):
        return np.mean(x * x) ** 0.5

    tracks = {
        k: np.zeros((round(total * sr), 2))
        for k in ["room", "crowd", "service", "trio"]
    }
    cues = []

    def src(name):
        f = inputs / name
        return (
            np.frombuffer(
                sp.check_output(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-nostdin",
                        "-i",
                        str(f),
                        "-vn",
                        "-ac",
                        "2",
                        "-ar",
                        str(sr),
                        "-f",
                        "f32le",
                        "-",
                    ]
                ),
                np.float32,
            )
            .reshape(-1, 2)
            .astype(float)
        )

    def cue(track, file, at, ss, dur, level, fi=0.025, fo=0.1, pan=0, hp=75, lp=16500):
        x = src(file)[round(ss * sr) : round((ss + dur) * sr)]
        if not len(x):
            raise ValueError(f"No audio at {ss}s in {file}")
        i = round(at * sr)
        x = x[: len(tracks[track]) - i]
        y = signal.sosfilt(
            signal.butter(2, [hp, lp], fs=sr, btype="bandpass", output="sos"), x, axis=0
        )
        times = np.arange(len(y)) / sr
        env = np.minimum(1, np.minimum(times / fi, (times[-1] - times) / fo))
        if not np.isfinite(y).all() or rms(y) == 0:
            raise ValueError(f"Silent or invalid cue in {file}")
        y = y * env[:, None] * np.sqrt([1 - pan, 1 + pan]) * db(level) / rms(y)
        tracks[track][i : i + len(y)] += y
        cues.append(
            dict(
                stem=track,
                file=file,
                sha256=hashlib.sha256((inputs / file).read_bytes()).hexdigest(),
                at=at,
                ss=ss,
                length=len(y) / sr,
                level=level,
                fi=fi,
                fo=fo,
                pan=pan,
                hp=hp,
                lp=lp,
            )
        )

    cue("crowd", "S01.wav", 0, 0, menu + 0.09, -22, 0.008, 0.125)
    cue("room", "R02B.wav", menu - 0.04, 0, present - menu + 0.28, -29, 0.1, 0.32)
    cue("room", "R03.wav", present - 0.19, 0, 5.97, -30, 0.26, 0.49)
    cue("room", "R02.wav", taste - 0.38, 3.3, 2.63, -33, 0.28, 0.5, lp=8100)
    cue("room", "R03.wav", taste + 1.65, 1.43, 4.44, -37, 0.55, 1.05, pan=-0.2, lp=6500)
    cue(
        "room",
        "R02B.wav",
        pie - 0.67,
        3.48,
        min(2.16, hit - pie + 0.1),
        -38,
        0.46,
        0.56,
        lp=4700,
    )
    cue("service", "R02.wav", menu + 1.12, 1.17, 1.16, -32, 0.06, 0.23)
    cue("service", "R04.wav", taste + 0.235, 0.10, 0.645, -28, 0.06, 0.07)
    cue("service", "R04.wav", taste + 4.695, 4.71, 0.64, -27, 0.08, 0.12)
    cue("service", "R05.wav", max(pie, hit - 0.65), 1.865, 0.63, -32, 0.1, 0.09, 0.22)
    cue("service", "PieOriginal.wav", hit - 0.052, 2.504, 0.35, -21, 0.012, 0.08)
    cue("service", "PieOriginal.wav", hit - 0.025, 1.635, 0.48, -24, 0.007, 0.21)
    cue("service", "R05.wav", hit + 0.062, 2.82, 0.36, -24, 0.016, 0.11, -0.15)
    cue("crowd", "R05B.wav", hit + 0.097, 2.52, 1.47, -22, 0.042, 0.148, 0.16)
    cue("crowd", "R05.wav", hit + 0.009, 0, 1.74, -24, 0.014, 0.23, -0.2)
    cue("crowd", "R06.wav", room, 0, 5.04, -24, 0.056, 0.62, -0.05)
    cue("crowd", "R07.wav", bow - 0.44, 0, 3.02, -28, 0.65, 0.41, 0.12)
    cue("crowd", "R06.wav", bow + 1.49, 4.91, 1.07, -32, 0.1, 0.32, -0.28)
    tr = trio(sr, menu + 0.035, hit, 607 / 24, total)
    tracks["trio"] = tr * db(-29.8) / rms(tr[int(menu * sr) : int(hit * sr)])
    for k, v in tracks.items():
        v[-int(sr * 0.24) :] *= np.linspace(1, 0, int(sr * 0.24))[:, None]
        write(out / f"{k}-v1.wav", sr, v.astype("f"))
    x = sum(tracks.values())
    # Preserve the snappy transients of china and laughter under a short-linked stereo bus compressor.

    m = np.max(abs(x), axis=1)
    peak = maximum_filter1d(m, size=1201)
    g = uniform_filter1d(
        np.minimum(1, (0.26 / np.maximum(peak, 0.0001)) ** 0.48), size=851
    )
    y = x * g[:, None]
    y = 0.83 * np.tanh(y * db(-19.35) / rms(y) / 0.83)
    write(out / "mix-v1.wav", sr, np.round(y * 32767).astype("int16"))
    (out / "mix-v1.json").write_text(
        json.dumps(
            dict(
                cues=cues,
                hit=hit,
                samples=len(y),
                peaks=float(np.max(abs(y))),
                rms=float(20 * np.log10(rms(y))),
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument(
        "inputs", type=Path, help="Folder of original production WAV files"
    )
    parser.add_argument(
        "output", type=Path, help="A new folder for the mix, four stems and cue sheet"
    )
    args = parser.parse_args()
    render(args.inputs, args.output)
