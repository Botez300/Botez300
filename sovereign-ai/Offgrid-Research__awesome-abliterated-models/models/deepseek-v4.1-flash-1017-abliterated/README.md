[← Model index](../../MODELS.md) · [Comparisons](../../comparisons/README.md)

# DeepSeek V4.1 Flash 1017 Abliterated

DeepSeek V4.1 Flash 1017 Abliterated has a hosted API ID, plus separate community GGUF and MLX releases based on DeepSeek's 1017 checkpoint.

[What it’s good for](#what-its-good-for) · [Downloads](#downloads) · [Benchmarks](#original-release-baseline) · [FAQ](#faq)

**Original model:** [deepseek-ai/DeepSeek-V4.1-Flash-1017](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017)

## What it’s good for

- **Coding on a budget:** Try it for issue triage, small fixes and generating tests from a short spec. The original 1017 scored 77.0 on DeepSWE v1.1, and its Max setting tied GLM 5.3 at a lower cost per Artificial Analysis task.
- **Repeatable batch work:** Use the exact 1017 ID or a pinned weight revision when comparing runs. Log the runtime, prompt and sampling settings as well as the model name.

**Tradeoff:** Check that a reply actually contains text before parsing it. In the [hosted API case study](../../comparisons/kimi-vs-deepseek-api-run.md), one 1,500-token request returned a blank reply and produced text after a higher-cap retry.

**Start with:** Use the hosted 1017 ID for a small coding trial. For self-hosting, check the exact [GGUF or native build](#downloads); the native checkpoint alone is 510.3 GB.

## Downloads

Community releases related to this model. They are separate from the hosted weights.

| Checkpoint | Format / precision | Weight size | Files |
|:--|:--|--:|:--|
| [huihui-ai/Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF](../../models/huihui-ai-Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF/README.md) | GGUF | See card | [View files](https://huggingface.co/huihui-ai/Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF/tree/73fa239749dfc09e847ea5e1149626d064224d92) |
| [apetersson/DeepSeek-V4.1-Flash-1017-Abliterated-MLX](../../models/apetersson-DeepSeek-V4.1-Flash-1017-Abliterated-MLX/README.md) | MLX oQ2.5e | 422.6 GB | [View files](https://huggingface.co/apetersson/DeepSeek-V4.1-Flash-1017-Abliterated-MLX/tree/48969b50dcd7de17d0598beb6a8e5cb80fee2f4a) |
| [mrfakename/DeepSeek-V4.1-Flash-1017-abliterated](../../models/mrfakename-DeepSeek-V4.1-Flash-1017-abliterated/README.md) | FP8 + FP4 experts | 510.3 GB | [View files](https://huggingface.co/mrfakename/DeepSeek-V4.1-Flash-1017-abliterated/tree/3243710ae2f4f90262503ca27191ec4a73250c5b) |

[Compare file sizes and formats](../../CHECKPOINTS.md). Weight size is not runtime memory.

## Hosted API

`deepseek-v4.1-flash-1017-abliterated` · Preview

| Input / 1M | Output / 1M | Listed context |
|---:|---:|---:|
| $0.30 | $1.25 | 1,000,000 |

[View this model on RouterHub](https://routerhub.si/models/deepseek-v4.1-flash-1017-abliterated) · [curl and Python quickstart](../../docs/05-api-access.md) · [Catalogue source](https://routerhub.si/models.json)

[Compare the two listings](../../comparisons/deepseek-1017-vs-flash.md)

## Original release baseline

Scores for **DeepSeek V4.1 Flash 1017**, not the community edits or hosted listing above.

| Benchmark | Score | Source |
|:--|--:|:--|
| DeepSWE v1.1 | 77.0 | [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/1bae0e1088993b9b82de08f59de5be5a34e42170/README.md) |
| Terminal-Bench 4.0 | 42.3 | [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/1bae0e1088993b9b82de08f59de5be5a34e42170/README.md) |
| Intelligence Index v5.0.2 (DeepSeek V4.1 Flash 1017 (Max)) | 32 | [Artificial Analysis](https://artificialanalysis.ai/models/comparisons/kimi-k3-1-pro-vs-deepseek-v4-1-flash-1017) |

[API cost and token-limit case study](../../comparisons/kimi-vs-deepseek-api-run.md)

## FAQ

### Is DeepSeek 1017 the same as DeepSeek V4.1 Flash?

1017 is a newer revision. DeepSeek reports 77.0 versus 74.2 on DeepSWE v1.1 for the original releases. See the [revision comparison](../../comparisons/deepseek-1017-vs-flash.md).

### Can I run DeepSeek 1017 Abliterated locally?

There are GGUF and MLX builds. They are still very large. Read the publisher's required runtime, memory and disk guidance; an MLX build does not make 1017 a laptop-sized model.

[Full index](../../MODELS.md) · [Rankings](../../RANKINGS.md)
