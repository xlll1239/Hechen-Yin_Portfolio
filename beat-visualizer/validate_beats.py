# -*- coding: utf-8 -*-
"""Validate librosa's beat tracker on synthetic click tracks.

Generates 1 kHz decaying clicks (12 s) at 80-160 BPM, clean and with white noise
at SNR 10 dB, estimates tempo with librosa.beat.beat_track and saves a JSON summary.
"""
import json
import os

import numpy as np
import librosa

SR = 22050
TARGETS = [80, 100, 120, 140, 160]
HERE = os.path.dirname(os.path.abspath(__file__))


def make_clicks(bpm, dur=12.0, noise_snr_db=None):
    n = int(SR * dur)
    y = np.zeros(n, dtype=np.float32)
    period = 60.0 / bpm
    t = 0.0
    while t < dur - 0.05:
        i = int(t * SR)
        L = int(0.025 * SR)
        tt = np.arange(L) / SR
        click = np.sin(2 * np.pi * 1000 * tt) * np.exp(-tt * 120) * 0.8
        y[i:i + L] += click
        t += period
    if noise_snr_db is not None:
        rms_sig = np.sqrt(np.mean(y ** 2))
        rms_noise = rms_sig / (10 ** (noise_snr_db / 20))
        y = y + np.random.default_rng(0).normal(0, rms_noise, n).astype(np.float32)
    return y


def main():
    rows = []
    for bpm in TARGETS:
        clean = make_clicks(bpm)
        noisy = make_clicks(bpm, noise_snr_db=10)
        tc, _ = librosa.beat.beat_track(y=clean, sr=SR)
        tn, _ = librosa.beat.beat_track(y=noisy, sr=SR)
        ec = float(np.atleast_1d(tc)[0])
        en = float(np.atleast_1d(tn)[0])
        row = dict(target=bpm, clean=round(ec, 1),
                   clean_err=round(abs(ec - bpm) / bpm * 100, 2),
                   noisy=round(en, 1),
                   noisy_err=round(abs(en - bpm) / bpm * 100, 2))
        rows.append(row)
        print(row)
    out = os.path.join(HERE, "beat-validation.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)
    print("saved", out)


if __name__ == "__main__":
    main()
