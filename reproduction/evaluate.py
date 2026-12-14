# -*- coding: utf-8 -*-
"""MusicGen 复现结果的客观评估脚本。

指标（对应任务书 2.5）：
1) 旋律匹配度：DTW 对齐的 chroma（色度）余弦相似度 —— 输入参考旋律 vs 生成音频
2) 属性匹配度：BPM（节拍速度）估计 —— 与提示文本中的 BPM 对比
3) 基础统计：时长 / 采样率 / 响度(RMS dB)

用法：python evaluate.py
"""
import os
import json
import numpy as np
import librosa

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 22050  # 统一重采样率（chroma/BPM 分析常用）
HOP = 512

FILES = {
    "melody_output": os.path.join(HERE, "musicgen_outputs", "melody_output.wav"),
    "output_0": os.path.join(HERE, "musicgen_outputs", "output_0.wav"),
    "output_1": os.path.join(HERE, "musicgen_outputs", "output_1.wav"),
    "melody": os.path.join(HERE, "melody.wav"),
}


def load(path):
    y, sr = librosa.load(path, sr=SR, mono=True)
    return y, sr


def chromagram(y, sr=SR):
    """(12, T) 色度图，逐帧 L2 归一化。"""
    C = librosa.feature.chroma_stft(y=y, sr=sr, n_chroma=12, hop_length=HOP)
    C = C / (np.linalg.norm(C, axis=0, keepdims=True) + 1e-8)
    return C


def cosine(a, b):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))


def chroma_dtw_similarity(Ca, Cb):
    """DTW 对齐后的逐帧 chroma 余弦相似度（均值）。

    Ca, Cb: (12, T)。用 DTW 找到最优时间对齐路径，取路径上每对帧的余弦相似度均值。
    越大说明生成的旋律轮廓越贴近参考旋律。
    """
    D, wp = librosa.sequence.dtw(X=Ca, Y=Cb, metric="cosine")
    sims = []
    for i, j in wp:
        sims.append(cosine(Ca[:, i], Cb[:, j]))
    return float(np.mean(sims))


def estimate_bpm(y, sr=SR):
    try:
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        return float(np.atleast_1d(tempo)[0])
    except Exception:
        return None


def rms_db(y):
    r = np.sqrt(np.mean(y ** 2)) + 1e-8
    return float(20 * np.log10(r))


def main():
    results = {"metrics": {}, "files": {}}

    print("=" * 62)
    print("加载音频 ...")
    audios = {}
    for name, path in FILES.items():
        y, sr = load(path)
        audios[name] = y
        dur = len(y) / sr
        results["files"][name] = {
            "duration_s": round(dur, 2),
            "sample_rate_analysis": sr,
            "rms_db": round(rms_db(y), 2),
        }
        print(f"  {name:16s} 时长 {dur:6.1f}s  RMS {rms_db(y):6.2f} dB")

    print("=" * 62)
    print("1) 旋律匹配度：DTW 对齐的 chroma 余弦相似度（越大越贴近旋律）")
    mel_c = chromagram(audios["melody"])
    for name in ["melody_output", "output_0", "output_1"]:
        c = chromagram(audios[name])
        sim = chroma_dtw_similarity(c, mel_c)
        results["metrics"][f"chroma_dtw_cosine_{name}_vs_melody"] = round(sim, 4)
        tag = "<-- 旋律条件生成" if name == "melody_output" else "(文本生成对照)"
        print(f"  {name:16s} vs melody : {sim:+.4f}  {tag}")

    print("=" * 62)
    print("2) 属性匹配度：BPM 估计（对比提示文本中的 120 / 60 bpm）")
    bpm_expected = {"output_0": 120, "output_1": 60}
    for name in ["output_0", "output_1"]:
        bpm = estimate_bpm(audios[name])
        results["metrics"][f"bpm_{name}"] = round(bpm, 2) if bpm else None
        exp = bpm_expected[name]
        print(f"  {name:16s} 估计 BPM = {bpm if bpm else 'N/A':>7}  (提示期望 {exp})")

    out_path = os.path.join(HERE, "evaluation_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("=" * 62)
    print("结果已写入:", out_path)


if __name__ == "__main__":
    main()
