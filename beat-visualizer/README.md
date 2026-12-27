# Beat-Driven Audio Visualizer

An audio-reactive visual built from classic signal processing:

- **Radial spectrum bars** — STFT split into 56 log-spaced bands (40 Hz–8 kHz); bar length = band energy. Colour runs blue (low) → pink (high).
- **Centre pulse** — mean energy of 40–200 Hz sets the centre disc radius.
- **Beat rings** — librosa beat tracking; each detected beat starts an expanding, fading ring.

No generative image model is involved; every pixel is computed from the audio.

## Files

- `visualize.py` — offline Python pipeline: feature extraction, GIF renderer, matplotlib analysis figure
- `validate_beats.py` — validation of the beat tracker on synthetic click tracks (80–160 BPM, clean & noisy)
- `web-visualizer.html` — real-time browser implementation (Web Audio API `AnalyserNode` + Canvas 2D, no dependencies)
- `demo.gif`, `analysis.png` — example outputs

## Run

```bash
pip install librosa numpy pillow matplotlib
python visualize.py input.wav out.gif --analysis analysis.png --duration 10 --fps 12 --size 420
python validate_beats.py
```

Open `web-visualizer.html` in Chrome/Edge, load an audio file and press Play for the real-time version.

## Notes

- The offline script is a GIF renderer; the Web Audio version is real-time.
- Sync is at beat/section level, not note level.
- Validation: synthetic click tracks at 80/100/120/140/160 BPM estimated with errors of 0.6%–2.5% (clean and SNR 10 dB noise).
