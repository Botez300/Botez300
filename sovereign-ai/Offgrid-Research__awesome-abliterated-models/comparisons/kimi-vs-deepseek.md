[← Comparisons](README.md)

# Kimi K3.1 Pro vs DeepSeek V4.1 Flash 1017

**Kimi leads on Artificial Analysis's overall index and on Arena's frontend board. DeepSeek 1017 costs less per task on Artificial Analysis and has the higher publisher-reported DeepSWE v1.1 score.** For downloadable abliterated versions, look for the exact Kimi or 1017 checkpoint rather than a similarly named API listing.

## How do the original models rank?

| Benchmark | Kimi K3.1 Pro | DeepSeek V4.1 Flash 1017 | Source |
|:--|--:|--:|:--|
| Artificial Analysis Intelligence Index v5.0.2 | **47** | 32 (Max) | [Artificial Analysis](https://artificialanalysis.ai/models/comparisons/kimi-k3-1-pro-vs-deepseek-v4-1-flash-1017) |
| WebDev Arena, Frontend rating | **1,699** (Max) | 1,678 (Max) | [Arena](https://arena.ai/leaderboard/code/webdev/frontend) |
| DeepSWE v1.1 | 75.5 | **77.0** | [Publisher baselines](baselines.md) |
| Artificial Analysis cost per index task | $3.68 | **$0.60** (Max) | [Artificial Analysis](https://artificialanalysis.ai/models/comparisons/kimi-k3-1-pro-vs-deepseek-v4-1-flash-1017) |

These rows measure different things. Arena's frontend score comes from model preferences on web development tasks, while the Intelligence Index combines multiple evaluations. The publisher DeepSWE scores can use different harnesses. None of these rows measures the community weight edits.

## Which abliterated model can I download?

| Looking for | Kimi K3.1 Pro Abliterated | DeepSeek 1017 Abliterated |
|:--|:--|:--|
| Model profile | [Kimi K3.1 Pro](../models/kimi-k3.1-pro-abliterated/README.md) | [DeepSeek Flash 1017](../models/deepseek-v4.1-flash-1017-abliterated/README.md) |
| Example Hugging Face build | [Audn penclaw](https://huggingface.co/audnai/penclaw-Kimi-K3.1-pro-unrestricted) | [Huihui 1017 GGUF](https://huggingface.co/huihui-ai/Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF) |
| Apple Silicon | Compare the publisher hardware requirements on the [Kimi profile](../models/kimi-k3.1-pro-abliterated/README.md#downloads) | [1017 MLX build](https://huggingface.co/apetersson/DeepSeek-V4.1-Flash-1017-Abliterated-MLX), with a published 256 GiB Mac configuration |

## How much did the abliterated API versions cost head to head?

In the [hosted API case study](kimi-vs-deepseek-api-run.md), the first pass cost an estimated **$0.0080 for DeepSeek vs $0.0175 for Kimi**, at the rates used for that run. DeepSeek used more output tokens and sent one blank reply at the original 1,500-token cap. The result measures cost and visible replies, not answer quality.
