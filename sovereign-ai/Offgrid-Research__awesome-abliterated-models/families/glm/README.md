[← Model index](../../MODELS.md) · [Rankings](../../RANKINGS.md)

# GLM 5.3 Abliterated and Uncensored Models

**GLM 5.3 Abliterated and GLM 5.3 Flash Abliterated have different weights.** There are community GGUF builds for both, plus a 4-bit MLX port for Flash. The API ID and downloadable repo ID are not interchangeable.

| Release | Hosted profile | Download |
|:--|:--|:--|
| GLM 5.3 | [GLM 5.3 Abliterated](../../models/glm-5.3-abliterated/README.md) | [Huihui GGUF](../../models/huihui-ai-Huihui-GLM-5.3-abliterated-GGUF/README.md) · [Audn checkpoint](../../models/audnai-penclaw-GLM-5.3-abliterated/README.md) |
| GLM 5.3 Flash | [GLM 5.3 Flash Abliterated](../../models/glm-5.3-flash-abliterated/README.md) | [FP8](../../models/dealignai-GLM-5.3-Flash-UNCENSORED-FP8/README.md) · [MXFP4 + FP8](../../models/AstoriasAI-GLM-5.3-Flash-Abliterated-MXFP4/README.md) · [GGUF](../../models/huihui-ai-Huihui-GLM-5.3-Flash-abliterated-GGUF/README.md) · [MLX](../../models/grant-ai-GLM-5.3-Flash-Abliterated-MLX-4bit/README.md) |

## GLM 5.3 vs GLM 5.3 Flash: which scores higher?

GLM 5.3 scores **66.9 vs 63.4** on DeepSWE v1.1 and **88.2 vs 84.3** on Terminal-Bench 2.1 in the published release benchmarks. Flash has the cheaper hosted listing in the [side-by-side price and benchmark table](../../comparisons/glm-vs-flash.md).

Comparing across families? See [GLM 5.3 vs DeepSeek 1017](../../comparisons/glm-vs-deepseek.md) or [GLM 5.3 vs Kimi K3.1 Pro](../../comparisons/glm-vs-kimi.md).

## Is GLM 5.3 Uncensored another name for the same weights?

No. The label alone doesn't tell you what changed. Look for the exact API ID, or the Hugging Face repository and revision. [Abliterated vs uncensored](../../docs/02-abliterated-vs-uncensored.md) explains which details distinguish the two.

## Is GLM 5.3 good for cybersecurity?

It's worth trying for defensive patch review and checking that security fixes preserve normal behavior. The original full GLM 5.3 scored **42.0% pass@1** on Collinear AI's [combined CWE-bench v2 audit-and-patch benchmark](../../RANKINGS.md#defensive-cybersecurity-cwe-bench). That result is not for Flash or an edited build.

## GLM 5.3 Flash FP8 vs MXFP4: how big are the files?

The indexed **block FP8** release has **328.3 GB** of main shards. The mixed **MXFP4 + FP8** release has **185.1 GB** of main shards and requires publisher approval. The **MLX 4-bit** build is a separate **185.9 GB** package for Apple Silicon. [See exact pinned files](../../CHECKPOINTS.md#download-size-by-build).
