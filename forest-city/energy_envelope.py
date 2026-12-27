# -*- coding: utf-8 -*-
"""Compute the RMS loudness envelope of "Forest -> City" and save a figure.

Usage:
    python energy_envelope.py [input.mp3] [output.png]
Default input:  ../assets/forest-city.mp3 (relative to this script)
Default output: forest-city-energy.png (in this folder)
"""
import os
import sys

import numpy as np
import librosa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    inp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "assets", "forest-city.mp3")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "forest-city-energy.png")
    y, sr = librosa.load(inp, sr=22050, mono=True)
    hop = sr  # 1-second windows
    rms = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
    rms_db = 20 * np.log10(rms + 1e-8)
    t = np.arange(len(rms))

    fig, ax = plt.subplots(figsize=(7.4, 2.6), dpi=150)
    ax.fill_between(t, rms_db, rms_db.min() - 2, color="#2563eb", alpha=0.18)
    ax.plot(t, rms_db, color="#2563eb", linewidth=1.4)
    ax.set_xlim(0, t[-1])
    ax.set_xlabel("time (s)")
    ax.set_ylabel("RMS (dBFS)")
    ax.set_title("Forest → City — loudness envelope over the 3:25 piece", loc="left", fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#e2e8f0", linewidth=0.6)
    plt.tight_layout()
    plt.savefig(out, dpi=150, bbox_inches="tight")
    print("saved", out)


if __name__ == "__main__":
    main()
