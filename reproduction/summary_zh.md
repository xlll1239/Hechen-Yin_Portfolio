# MusicGen 复现与评估总结

> 课题：面向音频生成模型的多条件融合与冲突消解方法研究
> 学生：殷和尘（2350999）
> 日期：2026-11-15

---

## 1. 复现内容

以开源 **MusicGen**（Meta，2023）为基线，在 Google Colab（Tesla T4）上复现了两类条件生成：

| 实验 | 模型 | 条件输入 | 产物 |
|------|------|---------|------|
| 文本 → 音乐 | `musicgen-small` (300M) | 文本描述（风格+情绪+BPM） | `output_0.wav`、`output_1.wav` |
| 旋律 + 文本 → 音乐 | `musicgen-melody` | 参考音频色度图(chroma) + 文本 | `melody_output.wav` |

**技术链路**（复现中实际跑通的完整流程）：

```
文本描述 ──→ T5 编码器 ──────────┐
                               ├─→ 交叉注意力 → MusicGen Transformer（自回归预测 token）
参考旋律 ──→ chroma 量化 ───────┘                     │
                                                      ↓
                       EnCodec 解码 ← 离散音频 token 序列
                                                      ↓
                                                    波形输出
```

复现过程中需解决的环境问题（Python 3.13 兼容性）：
- audiocraft 1.3.0 锁定 `av==11.0.0`、`torch==2.1.0` 等旧版本，在 Python 3.13 下无 wheel，需 `--no-deps` 安装并手动补齐依赖；
- 用新版 `av>=13` 替代；
- 注入 `xformers` 最小桩（MusicGen 默认走 torch 自带注意力，实际不需要 xformers 的 CUDA 内核）；
- 修复源码包 `__version__` 缺失问题。

---

## 2. 与参考文献的对应关系

| 编号 | 文献 | 在复现中的角色 |
|------|------|---------------|
| [1] | Copet et al., *Simple and Controllable Music Generation* (MusicGen, NeurIPS 2023) | **复现主体模型**：自回归 Transformer + 交叉注意力条件注入 |
| [2] | Défossez et al., *High Fidelity Neural Audio Compression* (EnCodec, 2022) | 音频编解码器：波形 ↔ 离散 token |
| [10] | Donahue et al., *SingSong* (2023) | 旋律条件（chroma）引导生成的思想来源 |
| [3] | Melechovsky et al., *Mustango* (NAACL 2024) | 后续「多条件融合」要对比/借鉴的代表工作 |
| [5] | Houlsby et al., *Parameter-Efficient Transfer Learning* (Adapter, ICML 2019) | 任务书 2.3「轻量适配器融合」的方法论锚点 |
| [8] | Hu et al., *LoRA* (2021) | 任务书 2.4 PEFT 的可选实现，做对比实验 |
| [6] | Wu et al., *CLAP* (ICASSP 2023) | 音频-文本联合嵌入 → 评估「条件匹配度」 |
| [9] | Huang et al., *MuLan* (2022) | 音乐-文本联合嵌入，同属匹配度评估 |
| [7] | Kilgour et al., *FAD* (2018) | 客观音质指标 → 评估「生成质量」 |

> 说明：文本条件用 **T5 编码器**（对应任务书 2.2「文本语义条件采用 T5 编码器」），旋律条件用 **量化色度图**（对应任务书 2.2「旋律序列条件」）。

---

## 3. 客观评估结果

评估脚本：`evaluate.py`（chroma 相似度 + BPM 估计，本地 CPU 运行，依赖 librosa）。

### 3.1 基础统计

| 文件 | 时长 | 采样率(分析) | 响度 RMS |
|------|------|-------------|----------|
| `output_0.wav` | 30.0 s | 22050 Hz | −12.68 dB |
| `output_1.wav` | 30.0 s | 22050 Hz | −13.39 dB |
| `melody_output.wav` | 30.0 s | 22050 Hz | −13.63 dB |
| `melody.wav`（参考） | 64.0 s | 22050 Hz | −16.09 dB |

### 3.2 属性匹配度（BPM）

| 文件 | 提示文本 BPM | 估计 BPM | 相对误差 |
|------|-------------|---------|---------|
| `output_0.wav` | 120 | **117.45** | 2.1% |
| `output_1.wav` | 60 | **60.09** | 0.15% |

**结论：文本中的速度属性被很好遵循**，BPM 匹配误差 < 3%。这是本次复现最显著、最可量化的正向结果。

### 3.3 旋律匹配度（chroma 余弦相似度）

参考旋律（`melody.wav`）vs 各生成音频：

| 文件 | DTW 逐帧 chroma 相似度 | 均值 chroma 相似度 |
|------|----------------------|-------------------|
| `melody_output.wav`（旋律条件） | 0.769 | 0.905 |
| `output_0.wav`（纯文本：happy rock） | 0.774 | 0.969 |
| `output_1.wav`（纯文本：calm piano） | 0.665 | 0.857 |

**结论：chroma 相似度未能清晰区分「旋律条件生成」与「纯文本生成」。**
- 均值色度只反映调性/音级分布（key/scale），不抓旋律轮廓；
- DTW 逐帧色度虽能对齐时间，但对「旋律跟随」的判别力仍有限（旋律条件 0.769 与纯文本 0.774 几乎持平）。

### 3.4 尚未计算的指标

| 指标 | 作用 | 状态 | 依赖 |
|------|------|------|------|
| **FAD** [7] | 生成音质（Frechet Audio Distance） | 待做 | 需参考数据集 + 音频编码器（GPU） |
| **CLAP** [6] | 文本-音频对齐分数 | 待做 | 需 CLAP 模型（GPU，CPU 慢） |
| 属性识别准确率（BPM/情绪） | 任务书 2.5 | BPM 已做，情绪待做 | 情绪识别需分类模型 |

---

## 4. 结果分析

1. **文本属性（速度）控制可靠**：BPM 误差 < 3%，说明 MusicGen 对文本中的结构化属性（BPM）匹配良好，为课题中「属性标签条件」的编码与评估提供了可行基线。

2. **旋律条件匹配度有限（重要发现）**：即便用 DTW 对齐的 chroma 相似度，旋律条件生成（0.769）与纯文本生成（0.774）也几乎无差别。可能原因：
   - MusicGen 的旋律条件是「软约束」，chroma 只引导整体风格/和声，不强制逐音跟随；
   - 参考旋律是**完整混音歌曲**（含人声/伴奏/鼓），chroma 被和声主导，旋律线被稀释；
   - chroma 指标本身对「旋律轮廓」不敏感。

3. **这一发现恰好支撑了课题的核心动机**：任务书指出「当同时输入多种异构条件时，易出现条件特征冲突、部分约束被模型忽略、生成结果与预期匹配度下降」。本次复现的量化结果（旋律条件匹配度不高于纯文本）即为该问题的直接证据，为「多条件融合与冲突消解」研究提供了**基线和问题锚点**。

---

## 5. 下一步计划

1. **补齐 FAD / CLAP 评估**（Colab GPU 上运行），建立完整的三维评估体系；
2. **改进旋律匹配度指标**：用 demucs 分离出人声/旋律线后再算 chroma，或改用 F0（pyin）主旋律追踪；
3. **进入课题核心**：
   - 三类异构条件（文本/旋律/BPM·情绪属性）统一编码（任务书 2.2）；
   - 交叉注意力层插入融合 Adapter + 条件权重动态调节（任务书 2.3）；
   - PEFT 只训新增模块（任务书 2.4），对标 Mustango [3] / Adapter [5] / LoRA [8]。

---

### 附：复现产物清单

```
模型复现/
├── MusicGen_复现.ipynb        # Colab 复现 notebook（含 Python3.13 兼容处理）
├── evaluate.py                # 客观评估脚本（chroma + BPM）
├── evaluation_results.json    # 评估数值结果
├── melody.wav                 # 旋律参考音频（输入）
└── musicgen_outputs/
    ├── output_0.wav           # 文本→音乐（happy rock, 120 bpm）
    ├── output_1.wav           # 文本→音乐（calm piano, 60 bpm）
    └── melody_output.wav      # 旋律+文本→音乐
```
