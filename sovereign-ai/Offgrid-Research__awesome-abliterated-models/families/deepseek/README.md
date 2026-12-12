[← Model index](../../MODELS.md) · [Rankings](../../RANKINGS.md)

# DeepSeek Abliterated and Uncensored Models

**Download DeepSeek V4.1 Flash 1017 Abliterated as [FP8 + FP4 safetensors](../../models/mrfakename-DeepSeek-V4.1-Flash-1017-abliterated/README.md), [GGUF](../../models/huihui-ai-Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF/README.md), or [MLX](../../models/apetersson-DeepSeek-V4.1-Flash-1017-Abliterated-MLX/README.md).** The older V4 Flash `0731` checkpoints are a different release. If you want an API rather than files, choose the exact hosted ID below.

| Release | Hosted profile | Download |
|:--|:--|:--|
| DeepSeek V4.1 Flash **1017** | [1017 Abliterated](../../models/deepseek-v4.1-flash-1017-abliterated/README.md) | [FP8 + FP4](../../models/mrfakename-DeepSeek-V4.1-Flash-1017-abliterated/README.md) · [Huihui GGUF](../../models/huihui-ai-Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF/README.md) · [MLX](../../models/apetersson-DeepSeek-V4.1-Flash-1017-Abliterated-MLX/README.md) |
| DeepSeek V4.1 Flash | [V4.1 Flash Abliterated](../../models/deepseek-v4.1-flash-abliterated/README.md) | [Native FP8 + MXFP4](../../models/s-zaizen-DeepSeek-V4.1-Flash-Abliterated/README.md) · [ds4 GGUF](../../models/bigfat-DeepSeek-V4.1-Flash-Abliterated-GGUF/README.md) |
| DeepSeek V4 Flash **0731** | Separate generation | [prem-research safetensors](../../models/prem-research-DeepSeek-V4-Flash-0731-abliterated/README.md) · [Huihui GGUF](../../models/huihui-ai-Huihui-DeepSeek-V4-Flash-0731-abliterated-GGUF/README.md) |

## DeepSeek Uncensored vs DeepSeek Abliterated API

The hosted catalogue lists separate IDs for each label and revision. `1017` identifies the release in the name; it does not prove that two hosted listings use the same edit.

| Release | Uncensored ID | Abliterated ID |
|:--|:--|:--|
| V4.1 Flash 1017 | [`deepseek-v4.1-flash-1017-uncensored`](https://routerhub.si/models/deepseek-v4.1-flash-1017-uncensored) | [`deepseek-v4.1-flash-1017-abliterated`](../../models/deepseek-v4.1-flash-1017-abliterated/README.md#hosted-api) |
| V4.1 Flash | [`deepseek-v4.1-flash-uncensored`](https://routerhub.si/models/deepseek-v4.1-flash-uncensored) | [`deepseek-v4.1-flash-abliterated`](../../models/deepseek-v4.1-flash-abliterated/README.md#hosted-api) |

## Is a DeepSeek jailbreak the same as a DeepSeek Abliterated model?

**No. A jailbreak refers to an input or interaction; an abliterated checkpoint contains edited weights.** A prompt doesn't give you a model file or change the checkpoint you downloaded. For a local build, look for weight files and a source revision. For an API, choose an exact model ID, not a prompt name. [Compare jailbreak, uncensored and Heretic labels](../../docs/02-abliterated-vs-uncensored.md).

## DeepSeek 1017 vs Kimi K3.1 Pro

Kimi scores **47 vs 32** on the Artificial Analysis Intelligence Index. DeepSeek 1017 (Max) costs **$0.60 vs $3.68** per index task. Both figures are for the original releases in the same [Artificial Analysis comparison](https://artificialanalysis.ai/models/comparisons/kimi-k3-1-pro-vs-deepseek-v4-1-flash-1017). [See the benchmarks, weights and hosted API case study side by side](../../comparisons/kimi-vs-deepseek.md).

## DeepSeek 1017 vs GLM 5.3

They tie at **32** on the Intelligence Index at Max effort. GLM leads on Terminal-Bench 4.1; DeepSeek leads on FrontierCode-AA 2.0. [Compare the exact scores, cost and checkpoint options](../../comparisons/glm-vs-deepseek.md).

## Can I run DeepSeek 1017 Abliterated on a Mac?

There is an MLX build for Apple Silicon. Its publisher documents a 256 GiB Mac and fast local storage. Treat that as one published setup, not a universal minimum. Check the exact checkpoint and its runtime before downloading.

## How much space does DeepSeek 1017 need?

The native build linked above has **510.3 GB of main safetensors shards**. The MLX package has **422.6 GB** of weight files including Engram tables; its publisher reports about **204.7 GiB of resident weights** with those tables offloaded. [Compare exact files and sizes](../../CHECKPOINTS.md#download-size-by-build).
