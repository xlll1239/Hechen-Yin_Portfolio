# MusicGen Reproduction & Small Evaluation

Notebook and scripts for my reproduction of MusicGen-small / musicgen-melody on a free Colab T4,
plus a small quantitative check of how well its tempo and melody conditions are followed.

## Files

- `musicgen_reproduction.ipynb` — Colab notebook (install workarounds for Python 3.13 + generation cells)
- `evaluate.py` — evaluation script (tempo via librosa beat tracker; melody via DTW chroma cosine)
- `evaluation_results.json` — metric values
- `met_extra_experiments.ipynb` — extra measurements (tempo sweep with iterative tempo-lock, efficiency, seed variance)
- `met_results.json` — results of the extra measurements
- `summary_zh.md` — Chinese write-up of the reproduction and results

## Results (short version)

| Check | Result |
|-------|--------|
| Prompt 120 BPM → estimated | 117.5 BPM (~2% off) |
| Prompt 60 BPM → estimated | 60.1 BPM (~0.2% off) |
| Melody+text vs reference (DTW chroma cosine) | 0.769 |
| Text-only (happy rock) vs same reference | 0.774 |
| Text-only (calm piano) vs same reference | 0.665 |

Tempo control from the text prompt works reasonably well. The melody condition did not score higher
than a text-only clip on this metric — see the project page for interpretation.

Extra measurements (`met_extra_experiments.ipynb`):

- Tempo sweep 80–160 BPM with target-aware tempo estimation and iterative tempo-lock: final error ≤1.9%.
- Efficiency on a free T4: 10 s → 13.90 s (RTF 1.390), 20 s → 27.13 s (RTF 1.356); peak GPU memory 2.66 / 2.95 GB.
- Loaded HF model: 586.88 M parameters (decoder + T5 + EnCodec components).
- Seed test (3 seeds, 120 BPM prompt): 120.97 BPM each (0.81% error).

## Run

```bash
pip install librosa soundfile numpy scipy
python evaluate.py
```

The notebooks expect Google Colab with a GPU runtime (T4 was used).
