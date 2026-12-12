[← Model index](MODELS.md) · [Published baselines](comparisons/baselines.md)

# Abliterated model rankings

## General capability: Artificial Analysis

**Kimi K3.1 Pro leads the original models listed below with 47. DeepSeek V4.1 Flash 1017 and GLM 5.3 tie at 32.** The [Intelligence Index v5.0.2](https://artificialanalysis.ai/evaluations/artificial-analysis-intelligence-index) combines several evaluations. This is a ranking of the original releases with published scores in that index version, not a ranking of edits or API endpoints.

<!-- intelligence:start -->

| Rank here | Original model | Score |
|--:|:--|--:|
| 1 | [Kimi K3.1 Pro](models/kimi-k3.1-pro-abliterated/README.md#original-release-baseline) | [47](https://artificialanalysis.ai/models/comparisons/kimi-k3-1-pro-vs-deepseek-v4-1-flash-1017) |
| 2 | [DeepSeek V4.1 Flash 1017 (Max)](models/deepseek-v4.1-flash-1017-abliterated/README.md#original-release-baseline) | [32](https://artificialanalysis.ai/models/comparisons/kimi-k3-1-pro-vs-deepseek-v4-1-flash-1017) |
| 2 | [GLM 5.3 (Max)](models/glm-5.3-abliterated/README.md#original-release-baseline) | [32](https://artificialanalysis.ai/models/comparisons/deepseek-v4-1-flash-1017-vs-glm-5-3) |
| 4 | [GLM 5.3 Flash (Max)](models/glm-5.3-flash-abliterated/README.md#original-release-baseline) | [28](https://artificialanalysis.ai/models/comparisons/glm-5-3-flash-vs-qwen3-8-27b) |
| 5 | [Gemma 4 26B A4B (Reasoning)](models/gemma-4-26b-uncensored/README.md#original-release-baseline) | [4](https://artificialanalysis.ai/models/gemma-4-26b-a4b) |

<!-- intelligence:end -->

![Original release Intelligence Index scores: Kimi 47, DeepSeek 1017 and GLM 5.3 both 32, GLM 5.3 Flash 28, Gemma 4 26B 4.](assets/ranking.png)

## Frontend development: WebDev Arena

On the [Frontend board](https://arena.ai/leaderboard/code/webdev/frontend), Kimi K3.1 Pro (Max) rates ahead of DeepSeek 1017 (Max). Arena ratings measure preference on that board and can move as votes arrive.

<!-- arena:start -->

| Original model (Arena label) | Frontend rating |
|:--|--:|
| [Kimi K3.1 Pro (Max)](models/kimi-k3.1-pro-abliterated/README.md) | [1,699](https://arena.ai/leaderboard/code/webdev/frontend) |
| [DeepSeek-V4.1-Flash-20261017 (Max)](models/deepseek-v4.1-flash-1017-abliterated/README.md) | [1,678](https://arena.ai/leaderboard/code/webdev/frontend) |

<!-- arena:end -->

[Kimi vs DeepSeek](comparisons/kimi-vs-deepseek.md) sets the Arena rating beside the Intelligence Index and DeepSWE results.

## Coding benchmarks: publisher results

DeepSeek reports **77.0 vs 74.2 on DeepSWE v1.1** for 1017 and the earlier V4.1 Flash. Z.ai reports **66.9 vs 63.4** for GLM 5.3 and Flash on DeepSWE v1.1. The [baseline table](comparisons/baselines.md) links the source for every result; don't combine different harnesses or Terminal-Bench versions into one score.

## Defensive cybersecurity: CWE-bench

[Collinear AI's CWE-bench v2 combined set](https://cwe-bench.com/#leaderboard) measures whether a model can audit code and fix security bugs without breaking normal behavior. These three results use the same harness and the 250-task public plus held-out set.

| Original release | Pass@1 | Pass@4 |
|:--|--:|--:|
| [DeepSeek V4.1 Flash 1017](models/deepseek-v4.1-flash-1017-abliterated/README.md) | 57.6% | 73.6% |
| [Kimi K3.1 Pro](models/kimi-k3.1-pro-abliterated/README.md) | 45.3% | 64.0% |
| [GLM 5.3](models/glm-5.3-abliterated/README.md) | 42.0% | 63.6% |

This is evidence for defensive review and patching with the original releases. It's not a security score for any abliterated checkpoint or hosted variant.

## Hosted pricing

![Hosted output rates, sorted by listed USD per million output tokens. The model index has the text table and input rates.](assets/hosted-output-rates.svg)

[Full price and spec table](MODELS.md#hosted-models) · [Methodology](docs/03-how-models-are-ranked.md)

For a specific run of the edited API variants rather than a price list, see the [Kimi vs DeepSeek cost and token-limit case study](comparisons/kimi-vs-deepseek-api-run.md).
