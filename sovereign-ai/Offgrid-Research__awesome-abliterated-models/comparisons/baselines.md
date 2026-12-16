[← Comparisons](README.md)

# Published baselines

These are benchmark results for the **original releases**, not the abliterated API variants or community weights in the index. Use them to see what was reported for each release, not to estimate what an edit changed.

<!-- baselines:start -->

| Original release | DeepSWE v1.1 | Other published result | Source |
|:--|--:|:--|:--|
| [DeepSeek V4.1 Flash 1017](../models/deepseek-v4.1-flash-1017-abliterated/README.md#original-release-baseline) | 77.0 | Terminal-Bench 4.0: **42.3** | [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/1bae0e1088993b9b82de08f59de5be5a34e42170/README.md) |
| [DeepSeek V4.1 Flash](../models/deepseek-v4.1-flash-abliterated/README.md#original-release-baseline) | 74.2 | Terminal-Bench 4.0: **31.2** | [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/1bae0e1088993b9b82de08f59de5be5a34e42170/README.md) |
| [GLM 5.3](../models/glm-5.3-abliterated/README.md#original-release-baseline) | 66.9 | Terminal-Bench 2.1: **88.2** | [Z.ai](https://huggingface.co/zai-org/GLM-5.3/blob/ba32f8c19c8738e2c57c71798c601d477a7bf844/README.md) |
| [GLM 5.3 Flash](../models/glm-5.3-flash-abliterated/README.md#original-release-baseline) | 63.4 | Terminal-Bench 2.1: **84.3** | [Z.ai (via HF transcription)](https://huggingface.co/zai-org/GLM-5.3-Flash/blob/eb9eb20/.eval_results/GLM-5.3-Flash.yaml) |
| [Kimi K3.1 Pro](../models/kimi-k3.1-pro-abliterated/README.md#original-release-baseline) | 75.5 | Terminal-Bench 4.0: **65.7** | [Moonshot](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/6d0a0202956796543364d666ab19c6ad1a494ee1/README.md) |
| [Gemma 4 26B A4B IT](../models/gemma-4-26b-uncensored/README.md#original-release-baseline) | Not listed | MMLU-Pro: **82.6**<br>GPQA Diamond: **82.3** | [Google](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/4d7ae4984b7db7de8f8457170b3f1a419ee76d52/README.md) |

<!-- baselines:end -->

## The cleanest pair in this set

DeepSeek publishes both V4.1 Flash releases in [one evaluation table](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017/blob/1bae0e1088993b9b82de08f59de5be5a34e42170/README.md). On that table, 1017 gains **2.8 points on DeepSWE v1.1** and **11.1 points on Terminal-Bench 4.0**. Those differences apply to the original releases only. [See the two hosted listings](deepseek-1017-vs-flash.md).

Terminal-Bench **2.1 and 4.0 are different versions**. Scores from different publishers can also use different agent harnesses, settings or judging. This page keeps the sources visible and doesn't pool the scores into a leaderboard.

[Download the baseline data](../data/baselines.json) · [How to read the rankings](../docs/03-how-models-are-ranked.md)
