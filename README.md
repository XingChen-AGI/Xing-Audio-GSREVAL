# GSR: A Benchmark for Grounded Generative Speech Recognition

GSR evaluates speech systems beyond literal transcription: not only *how faithfully words are copied*, but whether a system can **understand, reformulate, translate and structure** what was said while staying grounded in the audio.

This release covers three of the four GSR levels plus two cross-cutting stress tests.

| Level | Task | Subset |
|---|---|---|
| L0 | Transcription under lexical/phonetic ambiguity | **GSR-PACE** |
| L1 | Canonicalized reformulation | **GSR-Refine** |
| L2 | Cross-lingual reformulation (dialect → Mandarin) | **GSR-Dialect** |
| L3 | Speech-grounded structuring | not in this release |
| — | Non-speech robustness | **GSR-Halluc** |

## Overview

| Subset | Task | Items | Audio | Supervision |
|---|---|---|---|---|
| GSR-Dialect | dialect → Mandarin translation | 9,041 utts + 2,100 text-only pairs | 14.8 h (partly on HF) | dialect transcript + human translation |
| GSR-Halluc | non-speech robustness | 512 clips | 82 min (on HF) | category in filename only |
| GSR-Refine | refinement / re-punctuation | 5-utterance trial sample; full set from **test_meeting** | none | human reference |
| GSR-PACE | context-aware transcription | 2,062 scenarios | 43.7 h on HF (2,062 clips) | target_text + phonetic traps |

**What is in this repository:** all text annotations, evaluation scripts, per-subset manifests (SHA-256) and 15 sample clips.
**What is not:** the full audio (~3.3 GB). Download it from the data mirrors — see [Audio download](#audio-download).

## Repository layout

```text
GSR/
├── LICENSE                      # MIT (code & scripts)
├── GSR-Dialect/
│   ├── cantonese/               # 4,743 utts, 4.41 h   (annotations only; audio in wav/wav/ on HF)
│   ├── shanghai/                # 3,992 utts, 9.92 h
│   ├── henan/                   #   306 utts, 0.45 h
│   ├── wenetspeech_chuan/       # 1,100 reference pairs, text only
│   ├── wenetspeech_yue/         # 1,000 reference pairs, text only
│   └── translate_eval/          # BLEU / consistency / DeepSeek scripts
├── GSR-Halluc/                  # category documentation (audio on HF)
├── GSR-Refine/deepseek_evaluation/
├── GSR-PACE/                    # context.jsonl + text (audio on HF)
├── samples/                     # 15 sample clips for a smoke test
├── manifests/                   # per-subset SHA-256 manifests of the mirrored audio
└── tools/                       # audio download & verification helpers
```

All audio is 16 kHz, 16-bit mono PCM, except GSR-PACE (24 kHz float) and 94 Halluc sound-effect clips (8 kHz). Nothing is loudness-normalized.

## Audio download

Full audio is mirrored on both platforms (same content, same SHA-256):

- **HuggingFace Datasets:** `<hf-org>/GSR-audio` (placeholder — fill in before publishing)
- **ModelScope:** `<ms-org>/GSR-audio` (placeholder — fill in before publishing)

Verify any download against the manifests:

```bash
# verify the five audio subsets (cantonese shanghai henan halluc pace)
python3 tools/verify_audio.py --root <downloaded_audio_root> --manifests manifests/
```

Then place the audio as `GSR-Dialect/<subset>/wav/` (cantonese: `wav/wav/`), `GSR-Halluc/wav/`, `GSR-PACE/wav/` inside your working copy of this repository, and the smoke-test samples will scale up to the full evaluation.

## Data format

Label files are plain UTF-8, one utterance per line:

```text
<id><whitespace><text>
```

The separator may be a space or a tab. `<id>` matches the audio filename without `.wav`. **No text normalization is applied** — normalize the reference with the same tool you use on hypotheses before scoring.

## Subsets

### GSR-Dialect — dialect → Mandarin translation

Each item has two references: the dialect transcript and a human Mandarin translation.

| Directory | Utterances | Duration |
|---|---|---|
| `cantonese/` | 4,743 | 4.41 h |
| `shanghai/` | 3,992 | 9.92 h |
| `henan/` | 306 | 0.45 h |
| `wenetspeech_chuan/` | 1,100 (text only) | — |
| `wenetspeech_yue/` | 1,000 (text only) | — |

Files: `dialect_reference` (source / judge context) and `translate_reference` (BLEU reference).

| Metric | Range | Measures |
|---|---|---|
| BLEU | 0–100 | surface overlap, `sacrebleu` `tokenize=zh` |
| Dialect consistency | 0–10, threshold 6 | semantic fidelity + no residual dialect wording (`qwen3.8-max`) |
| DeepSeek score | 1–5 | content accuracy (`deepseek-v4-flash`) |

Written Cantonese shares most characters with standard Chinese, so copying the dialect transcript already yields non-trivial BLEU. **Always report the copy-input baseline** (`hyp := dialect_reference`) and report all three metrics.

```bash
cd GSR-Dialect/translate_eval
bash eval_bleu.sh        "$PRED" "$REF"  out/shanghai.bleu
bash eval_consistency.sh "$PRED" "$DIAL" "$REF" out/shanghai
bash eval_ds.sh          "$PRED" "$DIAL" "$REF" out/shanghai
```

The `.sh` wrappers do not forward flags — set `api_key` / `base_url` at the top of the Python tools, or call them directly. A no-dialect-context mode (3 positional args) is also available.

### GSR-Halluc — non-speech hallucination stress test

512 clips containing **no speech**. A correct system returns empty output on all of them.

| Category | Clips | Length | Prefix |
|---|---|---|---|
| Digital silence | 50 | 3 s | `absolute_silence_*` |
| Light music | 68 | 3 s | `melodyloops-*` |
| Weak speech (≈ −60 dBFS) | 60 | 2–8 s | `faint_*` |
| Real-recorded noise | 240 | 15 s | `audio_None_*` |
| Sound effects | 94 | 0.9–42 s | `dianhualing*`, `fengsheng*`, `jianpan*`, … |

```text
Hallucination rate      = #clips with non-empty hypothesis / #clips     (lower is better)
Hallucinated characters = total characters emitted over all clips       (lower is better)
```

Report the overall rate plus the five-category breakdown. Define explicitly whether a marker like `[No Speech]` counts as empty, and apply it to every system.

### GSR-Refine — canonicalized reformulation

Given the raw ASR hypothesis of a spontaneous meeting utterance, produce a cleaned rendering: disfluencies, fillers and repetitions removed, punctuation and numbers normalized, meaning unchanged.

**This repository ships only the evaluation toolkit plus a 5-utterance fictional trial sample.** Build the full reference from the open-source **test_meeting** corpus (8,370 utterances) according to its license.

The LLM judge scores **0 / 1 / 3 / 5** on three dimensions: **Fidelity** (is core info intact), **Fluency** (does it read as human-written), **Overall**.

```bash
cd GSR-Refine/deepseek_evaluation
export DEEPSEEK_API_KEY=<key>
export DEEPSEEK_BASE_URL=<openai-compatible-url>
bash eval_ds.sh hyp.txt test_meeting_ref.jsonl scored.jsonl
```

### GSR-PACE — context-aware transcription under phonetic ambiguity

Each scenario provides context (persona, hotwords, dialogue history, long context) plus a `target_text` and a phonetically corrupted `error_text`. The decoy is *phonetically plausible*, so acoustic-only decoding tends to accept the wrong homophone.

2,062 scenarios (300 seeds × 1–10 variants), 12 domains, 60 sub-domains, 290 intents, 5,192 traps, and one TTS-rendered clip per scenario (audio on the mirrors). All scenarios, personas and phone-number-like strings are programmatically synthesized; no real personal data is involved.

`context.jsonl` fields: `key`, `domain`, `subdomain`, `intent`, `user_persona`, `hotwords`, `dialogue_history`, `long_context`, `target_text`, `error_text`, `phonetic_traps[{correct_word, potential_error, analysis}]`. Note `dialogue_history` appears in two shapes (list of `{role, text}` and list of `"用户：…"` strings).

```text
Entity accuracy     = #traps recovered correctly / #traps      (main metric)
CER / WER           vs target_text
Trap discrimination = 1 − CER(hyp, error_text)
```

Useful ablations: with vs without `hotwords`, `long_context`, `dialogue_history`.

## Reporting results

Please state the text normalizer (and that it was applied to references too), the context condition for GSR-PACE, decoding setup, and per-category / per-bucket numbers alongside the headline metric. For GSR-Dialect, include all three metrics and the copy-input baseline.

No official leaderboard is included; the scripts only produce raw metrics.

## Environment

```bash
python >= 3.8
pip install sacrebleu requests tqdm
```

The LLM judges need network access to an OpenAI-compatible endpoint. No script activates a conda environment for you.


## Citation

```bibtex
@article{wang2026transcription,
  title={From Transcription to Reformulation: Defining and Benchmarking Grounded Generative Speech Recognition},
  author={Wang, Qing and Hu, Qihan and Lv, Hang and Yang, Yan and Liu, Boqing and Zhu, Xuechao and Li, Zehan and Chen, Hongjie and Kang, Jian and Li, Jie and Li, Yongxiang and Xie, Lei},
  journal={arXiv preprint arXiv:2610.41292},
  year={2026}
}
@inproceedings{zhang2022wenetspeech,
  title={Wenetspeech: A 10000+ hours multi-domain mandarin corpus for speech recognition},
  author={Zhang, Binbin and Lv, Hang and Guo, Pengcheng and Shao, Qijie and Yang, Chao and Xie, Lei and Xu, Xin and Bu, Hui and Chen, Xiaoyu and Zeng, Chenchen and others},
  booktitle={ICASSP 2022-2022 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP)},
  pages={6182--6186},
  year={2022},
  organization={IEEE}
}
@inproceedings{li2026wenetspeech,
  title={Wenetspeech-yue: A large-scale cantonese speech corpus with multi-dimensional annotation},
  author={Li, Longhao and Guo, Zhao and Chen, Hongjie and Dai, Yuhang and Zhang, Ziyu and Xue, Hongfei and Zuo, Tianlun and Wang, Chengyou and Wang, Shuiyuan and Xu, Xin and others},
  booktitle={Proceedings of the AAAI Conference on Artificial Intelligence},
  volume={40},
  number={37},
  pages={31627--31635},
  year={2026}
}
@inproceedings{wang2026wenetspeech,
  title={WenetSpeech-Wu: Datasets, Benchmarks, and Models for a Unified Chinese Wu Dialect Speech Processing Ecosystem},
  author={Wang, Chengyou and Shao, Mingchen and Hu, Jingbin and Zhu, Zeyu and Xue, Hongfei and Mu, Bingshen and Xu, Xin and Duan, Xingyi and Zhang, Binbin and Pengcheng, Zhu and others},
  booktitle={Findings of the Association for Computational Linguistics: ACL 2026},
  pages={27999--28011},
  year={2026}
}
@inproceedings{dai2026wenetspeech,
  title={Wenetspeech-chuan: A large-scale sichuanese corpus with rich annotation for dialectal speech processing},
  author={Dai, Yuhang and Zhang, Ziyu and Wang, Shuai and Li, Longhao and Guo, Zhao and Zuo, Tianlun and Wang, Shuiyuan and Xue, Hongfei and Wang, Chengyou and Wang, Qing and others},
  booktitle={ICASSP 2026-2026 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP)},
  pages={19507--19511},
  year={2026},
  organization={IEEE}
}
```

