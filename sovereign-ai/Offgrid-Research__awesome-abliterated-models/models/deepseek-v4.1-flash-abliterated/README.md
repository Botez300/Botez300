[← Model index](../../MODELS.md) · [Comparisons](../../comparisons/README.md)

# DeepSeek V4.1 Flash Abliterated

DeepSeek V4.1 Flash Abliterated is the earlier V4.1 Flash listing without the 1017 suffix. The community ds4 GGUF below targets the earlier release.

[What it’s good for](#what-its-good-for) · [Downloads](#downloads) · [Benchmarks](#original-release-baseline) · [FAQ](#faq)

**Original model:** [deepseek-ai/DeepSeek-V4.1-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash)

## What it’s good for

- **Existing V4.1 Flash deployments:** Keep this revision when a workflow already depends on its exact weights, prompts or runtime. A newer checkpoint is a change worth testing, not a drop-in benchmark result.
- **Regression comparisons:** Use the earlier release as a baseline for the 1017 upgrade. DeepSeek reports 74.2 vs 77.0 on DeepSWE v1.1 for the original releases.

**Tradeoff:** For a new coding setup, compare with [1017](../../comparisons/deepseek-1017-vs-flash.md) first. Don't combine pre-1017 and 1017 results under one model name.

**Start with:** Keep the non-1017 ID on established API workflows. If using the [ds4 GGUF](../bigfat-DeepSeek-V4.1-Flash-Abliterated-GGUF/README.md), check its runtime notes; GGUF doesn't guarantee compatibility with every runner.

## Downloads

Community releases related to this model. They are separate from the hosted weights.

| Checkpoint | Format / precision | Weight size | Files |
|:--|:--|--:|:--|
| [bigfat/DeepSeek-V4.1-Flash-Abliterated-GGUF](../../models/bigfat-DeepSeek-V4.1-Flash-Abliterated-GGUF/README.md) | ds4 GGUF Q2 | 365.7 GB | [View files](https://huggingface.co/bigfat/DeepSeek-V4.1-Flash-Abliterated-GGUF/blob/f1e347bb905462eefeedfb4dd35011bac36c10e9/DeepSeek-V4.1-Flash-Abliterated-Q2.gguf) |
| [s-zaizen/DeepSeek-V4.1-Flash-Abliterated](../../models/s-zaizen-DeepSeek-V4.1-Flash-Abliterated/README.md) | FP8 + MXFP4 | 510.3 GB | [View files](https://huggingface.co/s-zaizen/DeepSeek-V4.1-Flash-Abliterated/tree/23da584e06e57ec43c896d286b44b822c9bb0ad6) |

[Compare file sizes and formats](../../CHECKPOINTS.md). Weight size is not runtime memory.

## Hosted API

`deepseek-v4.1-flash-abliterated` · Preview

| Input / 1M | Output / 1M | Listed context |
|---:|---:|---:|
| $0.30 | $1.25 | 1,000,000 |

[View this model on RouterHub](https://routerhub.si/models/deepseek-v4.1-flash-abliterated) · [curl and Python quickstart](../../docs/05-api-access.md) · [Catalogue source](https://routerhub.si/models.json)

[Compare the two listings](../../comparisons/deepseek-1017-vs-flash.md)

## Original release baseline

Scores for **DeepSeek V4.1 Flash**, not the community edits or hosted listing above.

| Benchmark | Score | Source |
|:--|--:|:--|
| DeepSWE v1.1 | 74.2 | [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/1bae0e1088993b9b82de08f59de5be5a34e42170/README.md) |
| Terminal-Bench 4.0 | 31.2 | [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/1bae0e1088993b9b82de08f59de5be5a34e42170/README.md) |

## FAQ

### Which DeepSeek V4.1 Flash GGUF is not 1017?

The bigfat build in Downloads targets the original V4.1 Flash and uses ds4. Do not infer the base revision from the filename alone; some files named V4.1 Flash are conversions of 1017.

### Is DeepSeek V4 Flash 0731 the same as V4.1 Flash?

No. 0731 is a V4 Flash revision. The [DeepSeek family index](../../families/deepseek/README.md) separates V4 Flash, V4.1 Flash and V4.1 Flash 1017.

[Full index](../../MODELS.md) · [Rankings](../../RANKINGS.md)
