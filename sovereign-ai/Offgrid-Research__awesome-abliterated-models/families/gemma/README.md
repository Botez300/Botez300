[← Model index](../../MODELS.md) · [Rankings](../../RANKINGS.md)

# Gemma 4 26B Abliterated and Uncensored Models

**For Gemma 4 26B Abliterated local weights, choose a Heretic checkpoint in a format your runtime supports.** The hosted Gemma 4 26B Uncensored listing is separate from these weights.

| Format | Build |
|:--|:--|
| Safetensors | [Coder3101 Gemma 4 26B Heretic](../../models/coder3101-gemma-4-26B-A4B-it-heretic/README.md) |
| GGUF | [SC117 Gemma 4 26B QAT Heretic](../../models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md) |
| NVFP4 | [AEON-7 SuperGemma 4 26B](../../models/AEON-7-supergemma4-26b-abliterated-multimodal-nvfp4/README.md) |
| MLX MXFP4 | [TheCluster Gemma 4 26B Heretic](../../models/TheCluster-Gemma-4-26B-A4B-Heretic-MLX-mxfp4/README.md) |
| Hosted API | [Gemma 4 26B Uncensored](../../models/gemma-4-26b-uncensored/README.md) |

## How does the original Gemma 4 26B score?

Google reports **82.6 on MMLU-Pro** and **82.3 on GPQA Diamond** for the instruction-tuned 26B A4B model. These are [release baselines](../../comparisons/baselines.md), not scores for every Gemma edit or quantization.

## Is Gemma 4 26B good for roleplay?

It's a practical local option to try for character dialogue and interactive fiction. Start with the Q4 GGUF if it fits your runtime and hardware. The broad benchmark scores above aren't creative-writing ratings. Use the [five-turn roleplay check](../../docs/choose-a-model.md#which-local-model-should-i-try-for-roleplay) to judge voice, continuity and repetition on the build you actually download.

## Does 4B active mean I need room for only 4B weights?

No. A4B describes active parameters per token. Runtime memory depends on the quantization, the weights loaded or offloaded, the context length, and whether you load the image projector. For GGUF builds, read the file list and count all required files, not just the largest shard.

For scale, the indexed **BF16 shards total 51.6 GB**. The SC117 **Q4 GGUF** is **14.2 GB** without the optional image projector. See the [format and size table](../../CHECKPOINTS.md#download-size-by-build) for the NVFP4 and MLX builds.
