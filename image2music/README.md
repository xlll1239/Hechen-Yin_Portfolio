# Image -> Music Generator

A small interactive system that turns **an image plus musical parameters** into music.
Built as a portfolio demo for a Music Technology graduate-school application.

Upload a picture, set the **BPM, mood, genre, duration and instruments**, and the system
generates a short piece of music that reflects both the visual scene and your parameters.

---

## Demo (what it does)

- **Image understanding:** a BLIP captioner reads the uploaded image and produces a short
  scene description (e.g. *"a sunset over the ocean"*).
- **Prompt composition:** the scene description is combined with the user's BPM, mood,
  genre and instrument hints into a single natural-language prompt.
- **Music generation:** a pretrained **MusicGen-small** model (autoregressive transformer
  over neural-audio-codec tokens) generates the audio.
- **Tempo control (optional):** a "tempo-lock" stage estimates the generated BPM and
  time-stretches the audio (pitch-preserving, via `librosa`) to hit the requested BPM.

## Architecture

```
             ┌─────────────────────┐
  Image ───► │ BLIP image captioner │──► scene description ─┐
             └─────────────────────┘                       │
                                                           ▼
  User params: BPM, mood, genre, instruments ──►  prompt composition
                                                           │
                                                           ▼
                                             MusicGen-small (generation)
                                                           │
                                        ┌──────────────────┴──────────────────┐
                                        ▼                                     ▼
                              (optional) tempo-lock                 audio + detected BPM
                              librosa time-stretch
                                        └──────────────────┬──────────────────┘
                                                           ▼
                                                   Gradio web UI
```

## Features

- English web UI (Gradio) with image upload and parameter controls.
- Image-conditioned generation via semantic captioning.
- Explicit **BPM control** via an optional pitch-preserving tempo-lock.
- Shows the composed prompt and the detected output BPM for transparency.
- Runs on a free Colab **T4 GPU** (or CPU, slower).

## Quick start

### Option A — Google Colab (recommended, free GPU)

1. Open `colab_launcher.ipynb` in [Google Colab](https://colab.research.google.com/).
2. Runtime -> Change runtime type -> **GPU (T4)**.
3. Run the cells. A public Gradio link (`*.gradio.live`) will appear.

### Option B — Local

```bash
pip install -r requirements.txt
python app.py
```

Then open the printed local URL. A GPU is strongly recommended.

## Models

| Component | Model | Size |
|-----------|-------|------|
| Music generation | `facebook/musicgen-small` | ~300M |
| Image captioning | `Salesforce/blip-image-captioning-base` | ~230M |

## Notes & limitations

- This demo uses a **pretrained** model with **semantic (caption-based) image conditioning**;
  the image does not directly inject features into the generator. Direct visual-conditioning
  (e.g. projecting CLIP embeddings into the conditioning space, or training a lightweight
  image-conditioning adapter) is the natural next research step.
- MusicGen's BPM adherence from text alone is approximate; the optional tempo-lock enforces
  the target tempo by time-stretching.
- Generated music is for research/demo use. MusicGen weights are released under a
  **non-commercial** license; do not use outputs commercially.

## Tech stack

`Python` · `PyTorch` · `HuggingFace Transformers` · `MusicGen` · `BLIP` · `librosa` · `Gradio`

## Roadmap (research direction)

- Replace caption bridging with **direct visual conditioning** (CLIP embedding -> cross-attention
  / adapter), to study whether direct visual control beats caption-based control.
- Add **multi-condition fusion** (text + image + BPM/emotion + melody) with adaptive weighting
  to resolve condition conflicts.
- Parameter-efficient fine-tuning (LoRA / adapters) to keep the base model frozen.

---

## Relation to my graduation thesis

This project is the **preliminary work** of my graduation thesis, *Research on Multi-Condition Fusion and Conflict Resolution Methods for Audio Generation Models* — the early exploration of image-conditioned generation and explicit attribute control that motivated the thesis's direction (direct visual conditioning + multi-condition fusion with conflict resolution).
