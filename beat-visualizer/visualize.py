# -*- coding: utf-8 -*-
"""
Beat-driven music visualizer.

Pipeline (all classic signal processing, no learned model):
  1. STFT -> log-spaced radial spectrum bars
  2. onset strength -> beat tracking (librosa.beat.beat_track)
  3. low-band energy -> pulsing centre disc
  4. detected beat times -> expanding ring pulses
Outputs:
  - animated GIF of the visual
  - a matplotlib analysis figure (waveform / onset envelope + beats / spectrogram)

Usage:
  python visualize.py input.wav out.gif [--start 0] [--duration 10] [--fps 12] [--size 420]
"""
import argparse
import numpy as np
import librosa
from PIL import Image, ImageDraw

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def lerp(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def load_features(path, start=0.0, duration=10.0):
    sr = 22050
    y, sr = librosa.load(path, sr=sr, mono=True, offset=start, duration=duration)
    hop = 512
    n_fft = 2048

    S = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)

    # log-spaced bands -> radial bars
    n_bars = 56
    edges = np.geomspace(40, 8000, n_bars + 1)
    band_e = np.zeros((n_bars, S.shape[1]), dtype=np.float32)
    for i in range(n_bars):
        mask = (freqs >= edges[i]) & (freqs < edges[i + 1])
        if mask.any():
            band_e[i] = S[mask].mean(axis=0)
    band_e = np.sqrt(band_e)
    band_e = band_e / (np.percentile(band_e, 99.5) + 1e-8)
    band_e = np.clip(band_e, 0, 1.3)

    # onset envelope + beat tracking
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=hop)
    tempo = float(np.atleast_1d(tempo)[0])
    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=hop)

    # low-band energy for the centre pulse
    bmask = (freqs >= 40) & (freqs < 200)
    bass = S[bmask].mean(axis=0)
    bass = bass / (np.percentile(bass, 99) + 1e-8)
    bass = np.clip(bass, 0, 1.2)

    return dict(y=y, sr=sr, hop=hop, S=S, freqs=freqs, band_e=band_e,
                onset_env=onset_env, beat_times=beat_times, tempo=tempo,
                bass=bass, n_bars=n_bars)


def render_gif(f, out_gif, duration=10.0, fps=12, size=420):
    n_bars = f["n_bars"]
    band_e = f["band_e"]
    bass = f["bass"]
    beat_times = f["beat_times"]
    sr, hop = f["sr"], f["hop"]

    W = size * 2
    cx = cy = W / 2.0
    c_low = (56, 189, 248)     # sky blue
    c_high = (244, 114, 182)   # pink

    n_frames = int(duration * fps)
    frames = []
    for vi in range(n_frames):
        t = vi / fps
        ai = min(int(t * sr / hop), band_e.shape[1] - 1)

        img = Image.new("RGBA", (W, W), (11, 16, 32, 255))
        d = ImageDraw.Draw(img)

        # faint guide ring
        rr0 = W * 0.44
        d.ellipse([cx - rr0, cy - rr0, cx + rr0, cy + rr0], outline=(30, 41, 59, 255), width=2)

        # radial spectrum bars
        r0 = W * 0.20
        max_len = W * 0.24
        bar_w = 6
        for i in range(n_bars):
            ang = -np.pi / 2 + 2 * np.pi * i / n_bars
            e = float(band_e[i, ai])
            length = (0.08 + 0.92 * e) * max_len
            x1 = cx + r0 * np.cos(ang)
            y1 = cy + r0 * np.sin(ang)
            x2 = cx + (r0 + length) * np.cos(ang)
            y2 = cy + (r0 + length) * np.sin(ang)
            col = lerp(c_low, c_high, i / (n_bars - 1))
            d.line([x1, y1, x2, y2], fill=col + (255,), width=bar_w)

        # pulsing centre disc (bass energy)
        b = float(bass[ai])
        rad = W * 0.085 + W * 0.045 * b
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                  fill=(17, 24, 39, 255), outline=(226, 232, 240, 255), width=3)

        # expanding rings on beats
        for bt in beat_times:
            age = t - bt
            if 0 <= age < 0.55:
                rr = W * 0.16 + age * W * 0.55
                alpha = int(255 * max(0.0, 1 - age / 0.55))
                overlay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
                od = ImageDraw.Draw(overlay)
                od.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                           outline=(147, 197, 253, alpha), width=4)
                img = Image.alpha_composite(img, overlay)
                d = ImageDraw.Draw(img)

        frames.append(img.convert("RGB").resize((size, size), Image.LANCZOS))

    frames[0].save(out_gif, save_all=True, append_images=frames[1:],
                   duration=int(1000 / fps), loop=0, optimize=True)
    return out_gif


def render_analysis(f, out_png):
    y, sr, hop = f["y"], f["sr"], f["hop"]
    times = librosa.frames_to_time(np.arange(len(f["onset_env"])), sr=sr, hop_length=hop)
    fig, axes = plt.subplots(3, 1, figsize=(10, 6.2), sharex=True,
                             gridspec_kw={"height_ratios": [1, 1, 1.4]})

    t = np.linspace(0, len(y) / sr, len(y))
    axes[0].plot(t, y, linewidth=0.5, color="#334155")
    axes[0].set_ylabel("waveform")
    axes[0].set_title(f"Beat analysis  ·  {f['tempo']:.1f} BPM  ·  {len(f['beat_times'])} detected beats",
                      loc="left", fontsize=11)

    axes[1].plot(times, f["onset_env"], color="#2563eb", linewidth=1.0)
    axes[1].vlines(f["beat_times"], 0, f["onset_env"].max(),
                   color="#f97316", linestyle="--", linewidth=1.0)
    axes[1].set_ylabel("onset strength")

    S_db = librosa.amplitude_to_db(f["S"], ref=np.max)
    axes[2].imshow(S_db, aspect="auto", origin="lower",
                   extent=[0, len(y) / sr, 0, sr / 2], cmap="magma")
    axes[2].set_ylim(0, 8000)
    axes[2].set_ylabel("frequency (Hz)")
    axes[2].set_xlabel("time (s)")

    for ax in axes:
        ax.tick_params(labelsize=8)
    fig.tight_layout()
    fig.savefig(out_png, dpi=130, bbox_inches="tight")
    plt.close(fig)
    return out_png


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("out_gif")
    ap.add_argument("--analysis", default="")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--duration", type=float, default=10.0)
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--size", type=int, default=420)
    args = ap.parse_args()

    feats = load_features(args.input, start=args.start, duration=args.duration)
    render_gif(feats, args.out_gif, duration=args.duration, fps=args.fps, size=args.size)
    print(f"tempo={feats['tempo']:.1f} BPM, beats={len(feats['beat_times'])}, gif={args.out_gif}")
    if args.analysis:
        render_analysis(feats, args.analysis)
        print(f"analysis={args.analysis}")


if __name__ == "__main__":
    main()
