"""
Image -> Music Generator (Portfolio Demo)
=========================================
Turns an image + user-specified musical parameters (BPM, mood, genre,
duration, instruments) into music using a pretrained MusicGen model.

Pipeline:
    Image --(BLIP captioning)--> scene description
          + user parameters (BPM, mood, genre, instruments)
          --> composed text prompt
          --> MusicGen (small) autoregressive generation
          --> [optional] tempo-lock (librosa time-stretch to target BPM)
          --> audio output + detected BPM

Runs on GPU if available (recommended: Colab T4), otherwise CPU (slow).
UI language: English.
"""

import numpy as np
import torch
import gradio as gr
import librosa

from transformers import (
    AutoProcessor,
    MusicgenForConditionalGeneration,
    BlipProcessor,
    BlipForConditionalGeneration,
)

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
SAMPLE_RATE = 32000  # MusicGen output sample rate

print(f"[init] device = {DEVICE}")
print("[init] loading MusicGen-small ...")
musicgen_processor = AutoProcessor.from_pretrained("facebook/musicgen-small")
musicgen = MusicgenForConditionalGeneration.from_pretrained(
    "facebook/musicgen-small"
).to(DEVICE).eval()

print("[init] loading BLIP image captioner ...")
blip_processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
blip = BlipForConditionalGeneration.from_pretrained(
    "Salesforce/blip-image-captioning-base"
).to(DEVICE).eval()

print("[init] models ready.")


def caption_image(image) -> str:
    """Describe an image with BLIP (adds visual semantics to the prompt)."""
    if image is None:
        return ""
    try:
        inputs = blip_processor(image, return_tensors="pt").to(DEVICE)
        out = blip.generate(**inputs, max_new_tokens=30)
        return blip_processor.decode(out[0], skip_special_tokens=True).strip()
    except Exception as exc:  # noqa: BLE001
        print("[warn] caption failed:", exc)
        return ""


def estimate_bpm(y: np.ndarray, sr: int):
    try:
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        return float(np.atleast_1d(tempo)[0])
    except Exception:  # noqa: BLE001
        return None


def tempo_words(bpm: float) -> str:
    if bpm < 80:
        return "slow, relaxed"
    if bpm < 110:
        return "medium tempo"
    if bpm < 140:
        return "upbeat"
    return "fast, energetic"


def compose_prompt(caption, bpm, mood, genre, instruments, extra):
    parts = [
        f"{mood} {genre} music",
        f"{tempo_words(bpm)} at {int(bpm)} BPM",
    ]
    if instruments.strip():
        parts.append(f"featuring {instruments.strip()}")
    if caption:
        parts.append(f"evoking the scene of {caption}")
    if extra.strip():
        parts.append(extra.strip())
    return ", ".join(parts)


def generate_music(image, bpm, duration, mood, genre, instruments, tempo_lock, extra):
    bpm = float(bpm)
    duration = float(duration)

    caption = caption_image(image)
    prompt = compose_prompt(caption, bpm, mood, genre, instruments, extra)

    inputs = musicgen_processor(text=[prompt], padding=True, return_tensors="pt").to(DEVICE)
    # MusicGen emits ~50 audio tokens per second
    max_new_tokens = max(64, int(duration * 50))

    with torch.no_grad():
        audio = musicgen.generate(
            **inputs,
            do_sample=True,
            guidance_scale=3.0,
            max_new_tokens=max_new_tokens,
        )
    y = audio[0, 0].detach().cpu().numpy().astype(np.float32)

    detected = estimate_bpm(y, SAMPLE_RATE)
    lock_msg = "off"
    if tempo_lock and detected and detected > 0:
        rate = bpm / detected
        # keep within a reasonable stretch range to avoid artifacts
        rate = float(np.clip(rate, 0.7, 1.4))
        try:
            y = librosa.effects.time_stretch(y, rate=rate)
            detected = estimate_bpm(y, SAMPLE_RATE)
            lock_msg = f"on (rate={rate:.3f})"
        except Exception as exc:  # noqa: BLE001
            print("[warn] tempo-lock failed:", exc)
            lock_msg = "failed"

    # peak-normalize to avoid clipping
    peak = float(np.max(np.abs(y))) + 1e-8
    y = (y / peak) * 0.95

    detected_str = f"{detected:.1f}" if detected else "N/A"
    info = (
        f"Detected image: {caption or '(none)'}\n"
        f"Prompt: {prompt}\n"
        f"Target BPM: {bpm:.0f} | Detected BPM: {detected_str} | Tempo-lock: {lock_msg}\n"
        f"Duration: {duration:.0f}s | Device: {DEVICE}"
    )
    return (SAMPLE_RATE, y), info


MOODS = ["calm", "happy", "melancholic", "epic", "dreamy", "energetic", "mysterious", "romantic"]

with gr.Blocks(title="Image -> Music Generator") as demo:
    gr.Markdown(
        "# Image -> Music Generator\n"
        "Turn an image plus musical parameters (tempo, mood, genre, instruments) into music. "
        "Powered by a pretrained MusicGen-small with image captioning and tempo control."
    )
    with gr.Row():
        with gr.Column(scale=1):
            image_in = gr.Image(type="pil", label="Upload an image")
            bpm_in = gr.Slider(60, 180, value=120, step=1, label="Tempo (BPM)")
            duration_in = gr.Slider(5, 30, value=10, step=1, label="Duration (seconds)")
            mood_in = gr.Dropdown(MOODS, value="calm", label="Mood")
            genre_in = gr.Textbox(value="ambient", label="Genre / Style")
            instruments_in = gr.Textbox(value="piano and strings", label="Instruments")
            lock_in = gr.Checkbox(value=True, label="Tempo-lock (force output to target BPM)")
            extra_in = gr.Textbox(value="", label="Extra description (optional)")
            btn = gr.Button("Generate Music", variant="primary")
        with gr.Column(scale=1):
            audio_out = gr.Audio(label="Generated Music", type="numpy")
            info_out = gr.Textbox(label="Generation Details", lines=5)

    btn.click(
        generate_music,
        inputs=[image_in, bpm_in, duration_in, mood_in, genre_in, instruments_in, lock_in, extra_in],
        outputs=[audio_out, info_out],
    )
    gr.Markdown(
        "_Tip: generation of ~10 s on a T4 GPU takes roughly 20-60 s. "
        "Longer durations cost more time. Tempo-lock time-stretches the audio to hit the target BPM._"
    )


if __name__ == "__main__":
    demo.launch(share=True)
