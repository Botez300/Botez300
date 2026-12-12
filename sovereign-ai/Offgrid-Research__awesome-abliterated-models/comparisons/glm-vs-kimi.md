[← Comparisons](README.md)

# GLM 5.3 vs Kimi K3.1 Pro

**Kimi K3.1 Pro scores higher than GLM 5.3 on Artificial Analysis's Intelligence Index, 47 vs 32.** If you want separate community GGUF files for the GLM family, both GLM 5.3 and GLM 5.3 Flash have them. The Kimi K3.1 Pro checkpoints linked below target substantially larger hardware setups.

## How do the original models compare?

| Metric | Kimi K3.1 Pro | GLM 5.3 | Source |
|:--|--:|--:|:--|
| Intelligence Index v5.0.2 | **47** | 32 (Max) | [Artificial Analysis rankings and sources](../RANKINGS.md#general-capability-artificial-analysis) |
| Published DeepSWE v1.1 | **75.5** | 66.9 | [Publisher benchmarks](baselines.md) |

These are baseline results for the original releases. The published DeepSWE scores can use different harnesses.

For **defensive cybersecurity**, the original Kimi and GLM models score **45.3%** and **42.0%** pass@1 on the same [CWE-bench v2 combined set](../RANKINGS.md#defensive-cybersecurity-cwe-bench). Try Kimi for synthesizing evidence across a review and GLM for focused patch and regression review; check findings against the code before relying on either.

## Where can I find the abliterated versions?

| | GLM 5.3 Abliterated | Kimi K3.1 Pro Abliterated |
|:--|:--|:--|
| Hosted model ID | `glm-5.3-abliterated` | `kimi-k3.1-pro-abliterated` |
| API rates and specs | [GLM 5.3 profile](../models/glm-5.3-abliterated/README.md#hosted-api) | [Kimi K3.1 Pro profile](../models/kimi-k3.1-pro-abliterated/README.md#hosted-api) |
| Community checkpoints | [GLM 5.3 GGUF and Audn weights](../models/glm-5.3-abliterated/README.md#downloads) | [Kimi K3.1 Pro Hugging Face builds](../models/kimi-k3.1-pro-abliterated/README.md#downloads) |

For Apple Silicon, look at the [GLM 5.3 Flash MLX port](../models/grant-ai-GLM-5.3-Flash-Abliterated-MLX-4bit/README.md) separately. It is based on Flash, not a smaller copy of the full GLM 5.3 checkpoint.
