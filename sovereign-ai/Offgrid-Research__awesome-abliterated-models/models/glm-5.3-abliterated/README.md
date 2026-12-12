[← Model index](../../MODELS.md) · [Comparisons](../../comparisons/README.md)

# GLM 5.3 Abliterated

GLM 5.3 Abliterated refers to weight edits of the full Z.ai GLM 5.3 release, or a hosted model listed under that name. GLM 5.3 Flash has its own builds.

[What it’s good for](#what-its-good-for) · [Downloads](#downloads) · [Benchmarks](#original-release-baseline) · [FAQ](#faq)

**Original model:** [zai-org/GLM-5.3](https://huggingface.co/zai-org/GLM-5.3)

## What it’s good for

- **Multi-file coding:** Try full GLM 5.3 for debugging across modules, following a migration plan and tracking changes that need to stay in sync.
- **Terminal-heavy development:** The original GLM 5.3 Max scores 40.9% versus DeepSeek 1017 Max's 32.3% on Artificial Analysis's Terminal-Bench 4.1. DeepSeek leads on FrontierCode-AA 2.0, so choose the benchmark closest to your work.
- **Defensive cybersecurity:** Try it for reviewing changes to authentication or authorization, suggesting narrow patches and checking for regressions. The original GLM 5.3 scored **42.0% pass@1** on the [CWE-bench v2 combined set](../../RANKINGS.md#defensive-cybersecurity-cwe-bench); this isn't a score for the edit.

**Tradeoff:** GLM 5.3 and DeepSeek 1017 tie on the overall Intelligence Index, and DeepSeek costs less per index task. [Compare the results](../../comparisons/glm-vs-deepseek.md) before paying more for routine changes.

**Start with:** Give both models the same failing test and score the fix on whether it passes without unrelated edits. Use [GLM 5.3 Flash](../glm-5.3-flash-abliterated/README.md#what-its-good-for) as a cheaper comparison for simpler tasks.

## Downloads

Community releases related to this model. They are separate from the hosted weights.

| Checkpoint | Format / precision | Weight size | Files |
|:--|:--|--:|:--|
| [audnai/penclaw-GLM-5.3-abliterated](../../models/audnai-penclaw-GLM-5.3-abliterated/README.md) | See card | See card | [View files](https://huggingface.co/audnai/penclaw-GLM-5.3-abliterated/tree/027ae98a6f9dc37093b26759d7b8dbbfed9a97f8) |
| [huihui-ai/Huihui-GLM-5.3-abliterated-GGUF](../../models/huihui-ai-Huihui-GLM-5.3-abliterated-GGUF/README.md) | GGUF | See card | [View files](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-abliterated-GGUF/tree/d91866dea60cef8f1ecbf14619c6b28b965f6cbb) |

[Compare file sizes and formats](../../CHECKPOINTS.md). Weight size is not runtime memory.

## Hosted API

`glm-5.3-abliterated` · Preview

| Input / 1M | Output / 1M | Listed context |
|---:|---:|---:|
| $0.40 | $1.33 | 1,048,576 |

[View this model on RouterHub](https://routerhub.si/models/glm-5.3-abliterated) · [curl and Python quickstart](../../docs/05-api-access.md) · [Catalogue source](https://routerhub.si/models.json)

[Compare the two listings](../../comparisons/glm-vs-flash.md)

## Original release baseline

Scores for **GLM 5.3**, not the community edits or hosted listing above.

| Benchmark | Score | Source |
|:--|--:|:--|
| DeepSWE v1.1 | 66.9 | [Z.ai](https://huggingface.co/zai-org/GLM-5.3/blob/ba32f8c19c8738e2c57c71798c601d477a7bf844/README.md) |
| Terminal-Bench 2.1 | 88.2 | [Z.ai](https://huggingface.co/zai-org/GLM-5.3/blob/ba32f8c19c8738e2c57c71798c601d477a7bf844/README.md) |
| Intelligence Index v5.0.2 (GLM 5.3 (Max)) | 32 | [Artificial Analysis](https://artificialanalysis.ai/models/comparisons/deepseek-v4-1-flash-1017-vs-glm-5-3) |

## FAQ

### Where can I download GLM 5.3 Abliterated?

Huihui publishes a GGUF for the full GLM 5.3 release. Audn publishes a separate checkpoint. See Downloads for the exact Hugging Face cards and files.

### Is GLM 5.3 Uncensored the same as GLM 5.3 Abliterated?

Not necessarily. Abliterated describes a weight edit. Uncensored is a broader label and does not identify the weights or how the model is served.

[Full index](../../MODELS.md) · [Rankings](../../RANKINGS.md)
