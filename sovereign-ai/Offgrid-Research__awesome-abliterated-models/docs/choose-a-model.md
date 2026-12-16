[← Model hub](../README.md#which-model-should-i-try) · [Rankings](../RANKINGS.md) · [Download sizes](../CHECKPOINTS.md)

# Which abliterated model should I use?

Choose by the work you need done and where the model will run. A broad benchmark score doesn't tell you how an edited GGUF writes dialogue, fits in memory or behaves in your coding workflow.

## Which local model should I try for roleplay?

Start with **[Gemma 4 26B](../models/gemma-4-26b-uncensored/README.md#what-its-good-for)** for character chat, dialogue, and interactive fiction. The indexed [Q4 GGUF](../models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md) is 14.2 GB before runtime overhead. Try [Qwen3.8 27B Q4_K](../models/huihui-ai-Huihui-Qwen3.8-27B-abliterated-GGUF/README.md) as a second local option. These are practical starting points, not a scored roleplay ranking.

**A five-turn check:** give both models the same fictional scene and two facts the narrator must remember. Change the setting in turn three and refer back to one of those facts in turn five. Compare whether the character stays in voice, remembers earlier details, and avoids repeating the same descriptions. Keep the prompt, chat template, context cap and sampling settings fixed where possible.

## Which model should I use for coding?

| If your work looks like | Start with | What to score |
|:--|:--|:--|
| Small fixes and lots of API calls | [DeepSeek 1017](../models/deepseek-v4.1-flash-1017-abliterated/README.md#what-its-good-for) | Passing tests and cost per accepted fix, not cost per request alone |
| Terminal-heavy debugging and multi-file changes | [GLM 5.3](../models/glm-5.3-abliterated/README.md#what-its-good-for) | Whether it finds the cause and makes the smallest passing change |
| Documentation, test scaffolding and routine edits | [GLM 5.3 Flash](../models/glm-5.3-flash-abliterated/README.md#what-its-good-for) | How many outputs need meaningful review or rewriting |
| Frontend planning or a complex task with several constraints | [Kimi K3.1 Pro](../models/kimi-k3.1-pro-abliterated/README.md#what-its-good-for) | Whether the output meets the brief without overlooking constraints |

[GLM vs DeepSeek](../comparisons/glm-vs-deepseek.md) shows why the coding task matters: the original GLM leads on Terminal-Bench 4.1 and DeepSeek leads on FrontierCode-AA 2.0. [Earlier DeepSeek V4.1 Flash](../models/deepseek-v4.1-flash-abliterated/README.md#what-its-good-for) is useful as a regression baseline if you're considering an upgrade to 1017.

## Which models should I try for defensive cybersecurity?

Try **[Kimi K3.1 Pro](../models/kimi-k3.1-pro-abliterated/README.md#what-its-good-for)** for security review across long code excerpts and incident notes, and **[GLM 5.3](../models/glm-5.3-abliterated/README.md#what-its-good-for)** for patch review and regression checks. Score findings by whether a human can verify them and whether the fix preserves existing behavior. The [CWE-bench table](../RANKINGS.md#defensive-cybersecurity-cwe-bench) includes both original releases and DeepSeek 1017 on the same benchmark.

## Which model should I use for research or long documents?

Try **[Kimi K3.1 Pro](../models/kimi-k3.1-pro-abliterated/README.md#what-its-good-for)** for synthesis across several sources. Give it two documents that disagree and ask for a short brief with a quote from each. Score whether the quotes exist, whether it attributes them correctly and whether it notices the disagreement. Use the input limit of your exact hosted ID or local build, not the limit of the original release.

## What about Amazon Ergo?

[Amazon Ergo](../models/amazon-ergo/README.md#what-its-designed-for) is an original open-weight release designed for software engineering and coding agents. It remains unscored in this hub. For an evaluation, compare it on a real fix with tests rather than treating Amazon's intended use as a head-to-head win.
