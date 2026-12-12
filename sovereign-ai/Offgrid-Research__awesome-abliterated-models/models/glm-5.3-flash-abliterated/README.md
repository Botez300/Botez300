[← Model index](../../MODELS.md) · [Comparisons](../../comparisons/README.md)

# GLM 5.3 Flash Abliterated

GLM 5.3 Flash Abliterated is available as a hosted model ID and as separate community GGUF and MLX builds based on Z.ai's GLM 5.3 Flash release.

[What it’s good for](#what-its-good-for) · [Downloads](#downloads) · [Benchmarks](#original-release-baseline) · [FAQ](#faq)

**Original model:** [zai-org/GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash)

## What it’s good for

- **Everyday coding:** Use Flash for test scaffolding, short refactors and explaining smaller diffs. Its listed hosted rate is lower than full GLM 5.3.
- **Documentation passes:** Try it for rewriting a README, extracting a changelog from commits, or turning issue notes into a checklist.

**Tradeoff:** For a difficult issue that spans several files, compare with full GLM 5.3. Z.ai's original Flash scores 63.4 vs 66.9 on DeepSWE v1.1; that isn't a head-to-head test of the edits.

**Start with:** Start with the hosted Flash ID for a few representative tasks. The indexed [MLX build](../grant-ai-GLM-5.3-Flash-Abliterated-MLX-4bit/README.md) has 185.9 GB of weight shards, so the Flash name doesn't mean it's a laptop-sized model.

## Downloads

Community releases related to this model. They are separate from the hosted weights.

| Checkpoint | Format / precision | Weight size | Files |
|:--|:--|--:|:--|
| [huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF](../../models/huihui-ai-Huihui-GLM-5.3-Flash-abliterated-GGUF/README.md) | GGUF | See card | [View files](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF/tree/c43a994637c10f5c376b7a471b3afc7663f80b9b) |
| [grant-ai/GLM-5.3-Flash-Abliterated-MLX-4bit](../../models/grant-ai-GLM-5.3-Flash-Abliterated-MLX-4bit/README.md) | MLX 4-bit | 185.9 GB | [View files](https://huggingface.co/grant-ai/GLM-5.3-Flash-Abliterated-MLX-4bit/tree/cbf4e8bd80e9227aa0a60c19b550bef6b390c04c) |
| [dealignai/GLM-5.3-Flash-UNCENSORED-FP8](../../models/dealignai-GLM-5.3-Flash-UNCENSORED-FP8/README.md) | Block FP8 | 328.3 GB | [View files](https://huggingface.co/dealignai/GLM-5.3-Flash-UNCENSORED-FP8/tree/d5822b068da8ddb301665b48c58718e6e18a2c3a) |
| [AstoriasAI/GLM-5.3-Flash-Abliterated-MXFP4](../../models/AstoriasAI-GLM-5.3-Flash-Abliterated-MXFP4/README.md) | MXFP4 + FP8 | 185.1 GB | [View files](https://huggingface.co/AstoriasAI/GLM-5.3-Flash-Abliterated-MXFP4/tree/a555893101dacdc39e8ad4eb4681eb7755526948) |

[Compare file sizes and formats](../../CHECKPOINTS.md). Weight size is not runtime memory.

## Hosted API

`glm-5.3-flash-abliterated` · Preview

| Input / 1M | Output / 1M | Listed context |
|---:|---:|---:|
| $0.30 | $1.00 | 1,048,576 |

[View this model on RouterHub](https://routerhub.si/models/glm-5.3-flash-abliterated) · [curl and Python quickstart](../../docs/05-api-access.md) · [Catalogue source](https://routerhub.si/models.json)

[Compare the two listings](../../comparisons/glm-vs-flash.md)

## Original release baseline

Scores for **GLM 5.3 Flash**, not the community edits or hosted listing above.

| Benchmark | Score | Source |
|:--|--:|:--|
| DeepSWE v1.1 | 63.4 | [Z.ai (via HF transcription)](https://huggingface.co/zai-org/GLM-5.3-Flash/blob/eb9eb20/.eval_results/GLM-5.3-Flash.yaml) |
| Terminal-Bench 2.1 | 84.3 | [Z.ai (via HF transcription)](https://huggingface.co/zai-org/GLM-5.3-Flash/blob/eb9eb20/.eval_results/GLM-5.3-Flash.yaml) |
| Intelligence Index v5.0.2 (GLM 5.3 Flash (Max)) | 28 | [Artificial Analysis](https://artificialanalysis.ai/models/comparisons/glm-5-3-flash-vs-qwen3-8-27b) |

## FAQ

### Is there a GLM 5.3 Flash Abliterated GGUF?

Yes. Huihui publishes a GGUF build. Grant AI publishes a separate 4-bit MLX port for Apple Silicon. Both are linked under Downloads.

### How does GLM 5.3 Flash compare with GLM 5.3?

On the original releases, Z.ai reports 84.3 versus 88.2 on Terminal-Bench 2.1. Flash has the lower listed hosted rate in the [side-by-side table](../../comparisons/glm-vs-flash.md).

[Full index](../../MODELS.md) · [Rankings](../../RANKINGS.md)
