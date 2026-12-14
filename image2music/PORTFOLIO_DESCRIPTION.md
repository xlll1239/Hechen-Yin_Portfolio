# Image → Music
### An interactive, image-conditioned music generation system

**One-liner —** A lightweight web app that turns a single image plus musical parameters (tempo, mood, genre, instruments) into a short piece of music, making generative audio feel intuitive and controllable.

**Type:** Personal project · Solo · Python · PyTorch · HuggingFace · Gradio
**Role:** Concept, system design, implementation, UI, and evaluation.

---

## Motivation

Generative music models such as MusicGen can produce convincing music from text, but two gaps limit their everyday usability:

1. **People think visually.** It is easier to *show* a scene or mood with a picture than to describe it precisely in words.
2. **Text is a weak interface for concrete musical parameters.** Describing "a calm piece at exactly 120 BPM with piano and strings" in free-form text gives only approximate control.

*Image → Music* addresses both: the **image** carries the "what" (scene, mood, atmosphere), while **explicit controls** carry the "how" (tempo, genre, instrumentation). The goal is a system that is easy for a non-expert to use yet still gives meaningful musical control.

---

## Relation to my graduation thesis

This project is the **preliminary (initial-stage) work** of my undergraduate graduation thesis, *Research on Multi-Condition Fusion and Conflict Resolution Methods for Audio Generation Models* (面向音频生成模型的多条件融合与冲突消解方法研究).

The thesis investigates how a frozen MusicGen backbone can follow multiple heterogeneous conditions — text, melody (chroma), structured attributes (BPM, emotion), and image — through lightweight fusion adapters and adaptive condition weighting that resolve conflicts between conditions.

This early prototype served three purposes for the thesis:

- explore image-conditioned music generation end-to-end (image → caption → prompt → MusicGen);
- design explicit control of musical attributes (BPM via prompt + tempo-lock);
- study how conditions are composed and where they break.

It directly motivated the thesis's main line: moving from caption-bridged, prompt-level condition composition to **direct visual conditioning** (CLIP embeddings into cross-attention / adapters) and **dynamic multi-condition fusion with conflict resolution**.

---

## What it does

- **Upload an image** — the system reads its content and produces a short scene description.
- **Set parameters** — tempo (BPM), mood, genre/style, duration, and instrument hints.
- **Generate** — the scene description and user parameters are composed into a single prompt, and a music-generation model synthesizes audio.
- **Tempo-lock (optional)** — the output is analyzed and, if requested, time-stretched (pitch-preserving) to match the target BPM.
- **Transparency** — the UI displays the exact prompt used and the detected output BPM, so the user can see *why* the model produced what it did.

The result is interactive and explainable rather than a black box.

---

## System architecture

```
 Image ───► BLIP image captioner ───► scene description ─┐
                                                         │
 User params: BPM · mood · genre · instruments ──► prompt composition
                                                         │
                                                         ▼
                                           MusicGen-small (generation)
                                                         │
                                    ┌────────────────────┴────────────────────┐
                                    ▼                                          ▼
                          (optional) tempo-lock                    audio + detected BPM
                          librosa time-stretch
                                    └────────────────────┬────────────────────┘
                                                         ▼
                                               Gradio web UI (English)
```

**Components**
- **Image understanding:** BLIP image captioning converts the picture into a short natural-language description.
- **Prompt composition:** a deterministic template merges the description with explicit musical parameters (including tempo words + numeric BPM).
- **Generation:** a pretrained MusicGen-small (≈300M parameters, autoregressive transformer over neural-audio-codec tokens) produces the audio.
- **Tempo control:** a lightweight beat-tracking + time-stretching stage that enforces the requested tempo.
- **Interaction:** a Gradio interface with image upload, sliders, and audio playback.

---

## Technical highlights

- **Image-conditioned generation through a semantic bridge.** Rather than requiring a bespoke image-conditioned model, the system uses a captioner as an interpretable, modular bridge from pixels to a musical prompt — easy to debug and to extend.
- **Explicit control of musical attributes.** Tempo is controlled both in the prompt and, optionally, enforced by a pitch-preserving time-stretch, which measurably tightens BPM adherence beyond text conditioning alone.
- **Lightweight and reproducible.** A ~300M backbone plus two small auxiliary models run comfortably on a free cloud GPU, keeping the whole system accessible and reproducible.
- **Explainable output.** The app surfaces the composed prompt and detected BPM, turning generation into a transparent, inspectable process.

---

## Key design decisions & trade-offs

| Decision | Why | Trade-off |
|----------|-----|-----------|
| Pretrained **small** model instead of training from scratch | Fast to build, low-resource, reproducible, easy to demo | Lower audio fidelity than large models |
| **Caption bridging** instead of direct visual conditioning | Interpretable, modular, no retraining needed | Loses fine-grained visual detail; alignment weaker than text-conditioned systems |
| **Tempo-lock** post-processing | Text-only BPM control is approximate | Time-stretching may introduce slight artifacts |
| **Single-prompt** conditioning | Simple and robust for a portfolio demo | Does not yet resolve conflicts between conditions |

These trade-offs are deliberate: the project prioritizes a clean, explainable, working system, while pointing explicitly at where a research contribution would begin.

---

## What I learned

- **Controlling music generation is fundamentally a conditioning problem** — how conditions are encoded, composed, and weighted matters as much as the generator itself.
- **Attribute control is soft by default.** "120 BPM" in a prompt is a suggestion; making it a guarantee required an explicit signal-processing stage — a useful lesson in combining learned models with classical DSP.
- **Evaluation of generative audio is multi-dimensional.** I studied objective metrics such as FAD (audio quality), CLAP (text–audio alignment), chroma cosine similarity (melody match), BPM/emotion accuracy (attribute match), plus efficiency measures (parameters, training cost, inference speed).
- **Engineering for interactivity** — latency, GPU memory, and clear UI feedback — reshapes model and pipeline choices.

---

## Limitations & future work

- **Direct visual conditioning:** replace caption bridging with CLIP image embeddings injected into the generator (cross-attention / adapter), and compare direct visual control against caption-based control.
- **Multi-condition fusion:** unify text, image, tempo/emotion, and melody conditions with adaptive weighting to resolve conflicting conditions.
- **Parameter-efficient adaptation:** use LoRA / adapters to fine-tune a frozen backbone (e.g., music styles conditioned on images) at low cost.
- **Rigorous evaluation:** build a quantitative benchmark across FAD, CLAP, chroma, and attribute accuracy.

These directions are the core of my graduation thesis — *Research on Multi-Condition Fusion and Conflict Resolution Methods for Audio Generation Models* — for which this project is the preliminary study.

---

## Tech stack

`Python` · `PyTorch` · `HuggingFace Transformers` · `MusicGen` · `BLIP` · `librosa` · `Gradio`

**Models:** `facebook/musicgen-small` (~300M), `Salesforce/blip-image-captioning-base`

---

## Media

- **Demo video:** [add link]
- **Live demo (HuggingFace Space):** [add link]
- **Code repository:** [add link]

---

### Short version (for a CV / résumé)

> **Image → Music** — Built an interactive image-conditioned music generation system (Python, PyTorch, HuggingFace, Gradio). Combined image captioning, parameter-guided prompt composition, and a pretrained MusicGen model with an optional tempo-lock stage to generate music from a picture plus user-specified BPM, mood, genre, and instruments. Designed for interpretability (shows prompt and detected BPM) and reproducibility on free cloud GPUs.
