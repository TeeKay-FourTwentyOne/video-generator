"""The Usual: booth trio. F minor music-box cell from the opening of House Special, in six."""
import numpy as np
from scipy import signal


def trio(sr, start, impact, bow, end):
    r = np.random.default_rng(8643)
    a = np.zeros((round(end * sr), 2))

    def put(y, t, pan):
        i = round(sr * t)
        n = min(len(y), len(a) - i)
        if n > 0:
            a[i : i + n] += y[:n, None] * np.sqrt([1 - pan, 1 + pan])

    def note(at, n, d, v, voice="keys", pan=-0.17):
        t = np.arange(int(sr * d)) / sr
        f = 440 * 2 ** ((n - 69) / 12)
        y = np.zeros_like(t)
        if voice == "bass":
            for j, amp in enumerate(
                [1, 0.77, 0.34, 0.13, 0.17, 0.06, 0.08, 0.04, 0.04, 0.018], 1
            ):
                y += (
                    amp
                    * np.sin(
                        2 * np.pi * f * j * (t + 0.00042 * (1 - np.exp(-t * 35)))
                        + r.uniform(-0.6, 0.6)
                    )
                    * np.exp(-t * (1.7 + j * 0.78))
                )
            y += (
                signal.sosfilt(
                    signal.butter(
                        2, [100, 1600], btype="bandpass", fs=sr, output="sos"
                    ),
                    r.normal(size=t.shape),
                )
                * 0.92
                * np.exp(-t * 49)
            )
            pan = 0.05
        elif voice == "vibes":
            y = (
                np.sin(2 * np.pi * f * t) * np.exp(-t * 1.7)
                + 0.32 * np.sin(2 * np.pi * 4.01 * f * t) * np.exp(-t * 6)
                + 0.08 * np.sin(2 * np.pi * 9.96 * f * t) * np.exp(-t * 24)
            ) * (0.88 + 0.12 * np.cos(26 * t))
            pan = 0.27
        else:
            for j, amp in enumerate(
                [1, 0.50, 0.24, 0.13, 0.098, 0.048, 0.039, 0.038, 0.012], 1
            ):
                phase = 2 * np.pi * f * j * (1 + 0.000065 * j * j) * t
                y += (
                    amp
                    * (0.58 * np.cos(phase) + 0.42 * np.cos(phase * 1.0018))
                    * np.exp(-t * (1.67 + j * 0.75))
                )
            y += 0.094 * r.normal(size=t.shape) * np.exp(-78 * t)
        y *= np.minimum(1, t / 0.003) * np.minimum(1, (d - t) / 0.066)
        put(y * v, at, pan)

    # The broken chord C-Ab-F becomes the head. Each response anticipates beat four.
    pulse = (impact - start - 1.25) / 24
    chords = [
        [51, 56, 60, 67],
        [50, 55, 58, 65],
        [49, 53, 58, 63],
        [48, 52, 58, 61],
        [51, 55, 56, 60],
        [50, 53, 56, 60],
        [48, 52, 58, 63],
        [52, 55, 58, 61],
    ]
    bass = [41, 38, 37, 36, 41, 34, 36, 36]
    line = [
        72,
        68,
        65,
        67,
        68,
        72,
        73,
        72,
        68,
        67,
        64,
        60,
        65,
        68,
        72,
        77,
        74,
        68,
        67,
        64,
        63,
        61,
        60,
    ]
    for j, n in enumerate(line):
        at = start + j * pulse + r.normal() * 0.009
        if j % 3 == 0:
            i = j // 3
            note(at, bass[i], pulse * 2.54, 0.49, "bass")
            if i < 7:
                note(at + 2 * pulse, bass[i] + 7, pulse * 0.78, 0.20, "bass")
            for u, tone in enumerate(chords[i]):
                note(
                    at + 0.012 * u + (0 if i % 2 == 0 else 0.54 * pulse),
                    tone,
                    pulse * 1.87,
                    0.155,
                )
        if j % 3 == 1 or j in (2, 8, 14, 19, 21):
            x = np.arange(int(sr * pulse * 0.92)) / sr
            y = signal.sosfilt(
                signal.butter(2, [2900, 10500], btype="bandpass", fs=sr, output="sos"),
                r.normal(size=x.shape),
            )
            put(y * np.sin(x / x[-1] * np.pi) ** 2 * 0.025, at - 0.073, 0.3)
        note(
            at + (pulse * 0.16 if j % 3 == 1 else 0),
            n,
            1.02 if j % 3 == 0 else 0.69,
            0.27 if j % 3 == 0 else 0.19,
            "vibes",
        )
    # a very short answer to the flourish
    if bow:
        for j, n in enumerate([65, 68, 72, 79]):
            note(bow + j * 0.088, n, 0.88, 0.47, "vibes")
        note(bow + 0.26, 41, 0.74, 0.79, "bass")
        for j, n in enumerate([51, 56, 60, 67]):
            note(bow + 0.28 + j * 0.01, n, 0.75, 0.32)
    for c in range(2):
        t = np.arange(int(sr * 0.65)) / sr
        h = r.normal(size=t.shape) * np.exp(-10 * t) * (t > 0.021)
        a[:, c] += (
            signal.fftconvolve(a[:, c], h / np.linalg.norm(h), mode="full")[: len(a)]
            * 0.18
        )
    return signal.sosfilt(signal.butter(3, 6500, fs=sr, output="sos"), a, axis=0)
