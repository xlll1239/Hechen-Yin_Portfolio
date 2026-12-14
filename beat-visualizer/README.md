# Beat-Driven Music Visualizer

A small audio-reactive animation built from classic signal processing:

- **Radial spectrum bars** — STFT split into 56 log-spaced bands (40 Hz–8 kHz); bar length = band energy. Colour runs blue (low) → pink (high).
- **Centre pulse** — mean energy of 40–200 Hz sets the centre disc radius.
- **Beat rings** — librosa beat tracking; each detected beat starts an expanding, fading ring.

No generative image model is involved; every pixel is computed from the audio.

## Run

```bash
pip install librosa numpy pillow matplotlib
python visualize.py input.wav out.gif --analysis analysis.png --duration 10 --fps 12 --size 420
```

Example (used for the portfolio page):

```bash
python visualize.py ../模型复现/musicgen_outputs/output_0.wav demo.gif --analysis analysis.png
# tempo=117.5 BPM, beats=14
```

## Files

- `visualize.py` — feature extraction + GIF renderer + matplotlib analysis figure
- `demo.gif` — example output (10 s excerpt of a MusicGen clip, 120 BPM prompt)
- `analysis.png` — waveform / onset envelope with detected beats / spectrogram

## Notes

- Offline script (GIF export); not a real-time renderer.
- Sync is at beat/section level, not note level.
- Rendered at 2× and downsampled with LANCZOS for smoother lines.
