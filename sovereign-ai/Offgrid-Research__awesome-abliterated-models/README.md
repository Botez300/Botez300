<h1 align="center">Awesome Abliterated Models</h1>

<p align="center">The community index for abliterated and uncensored AI models.<br>Hugging Face checkpoints, GGUF and MLX builds, and sourced benchmark rankings.</p>

<p align="center">
  <a href="MODELS.md"><strong>Model index</strong></a> &nbsp;·&nbsp;
  <a href="CHECKPOINTS.md">Download sizes</a> &nbsp;·&nbsp;
  <a href="#hosted-api">Hosted API</a> &nbsp;·&nbsp;
  <a href="comparisons/README.md">Comparisons</a> &nbsp;·&nbsp;
  <a href="RANKINGS.md">Rankings</a> &nbsp;·&nbsp;
  <a href="docs/06-faq.md">FAQ</a>
</p>

## Hosted API

Thanks to **RouterHub** for giving us API access to the models for our [Kimi vs DeepSeek test](comparisons/kimi-vs-deepseek-api-run.md).

<p align="center"><a href="https://routerhub.si/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=awesome-abliterated-models"><img src="assets/routerhub/banner.png" width="680" alt="RouterHub: One key. All your models. Includes example API pricing."></a></p>

<p align="center"><a href="https://routerhub.si/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=awesome-abliterated-models"><img src="assets/routerhub/visit-website.svg" width="28%" alt="Visit the RouterHub website"></a> <a href="https://t.me/routerhubsi"><img src="assets/routerhub/telegram.svg" width="29%" alt="RouterHub on Telegram"></a> <a href="https://routerhub.si/register?next=onboarding&amp;utm_source=github&amp;utm_medium=readme&amp;utm_campaign=awesome-abliterated-models"><img src="assets/routerhub/get-api-key.svg" width="25%" alt="Get a RouterHub API key"></a></p>

[Hosted model IDs](MODELS.md#hosted-models) · [curl and Python quickstart](docs/05-api-access.md) · [RouterHub docs](https://routerhub.si/quickstart.md)

## At a glance

**Kimi K3.1 Pro leads on general capability. DeepSeek 1017 and GLM 5.3 tie for second.** Scores are for the original releases on the same Artificial Analysis index, not the edited checkpoints. Click a model for benchmarks, specs and its exact downloads.

<!-- quick-rank:start -->

| Rank / slot | Model profile | Score | Abliterated downloads |
|--:|:--|--:|:--|
| 1 | **[Kimi K3.1 Pro](models/kimi-k3.1-pro-abliterated/README.md)** | **47** | [MXFP4](models/kimi-k3.1-pro-abliterated/README.md#downloads) |
| 2 | **[DeepSeek V4.1 Flash 1017 (Max)](models/deepseek-v4.1-flash-1017-abliterated/README.md)** | **32** | [FP8 + FP4 · GGUF · MLX](models/deepseek-v4.1-flash-1017-abliterated/README.md#downloads) |
| 2 | **[GLM 5.3 (Max)](models/glm-5.3-abliterated/README.md)** | **32** | [Safetensors · GGUF](models/glm-5.3-abliterated/README.md#downloads) |
| 4 | **[GLM 5.3 Flash (Max)](models/glm-5.3-flash-abliterated/README.md)** | **28** | [FP8 · MXFP4 · GGUF · MLX](models/glm-5.3-flash-abliterated/README.md#downloads) |
| 5 | **[Gemma 4 26B A4B (Reasoning)](models/gemma-4-26b-uncensored/README.md)** | **4** | [BF16 · GGUF · NVFP4 · MLX](models/gemma-4-26b-uncensored/README.md#downloads) |
| 6 | **[Amazon Ergo](models/amazon-ergo/README.md)** | - | To be tested |

<!-- quick-rank:end -->

[![Artificial Analysis Intelligence Index: Kimi 47, DeepSeek 1017 and GLM 5.3 both 32, GLM 5.3 Flash 28, Gemma 4 26B 4.](assets/ranking.png)](RANKINGS.md#general-capability-artificial-analysis)

[Full rankings and sources](RANKINGS.md) · [Compare FP8, MXFP4, NVFP4, GGUF and MLX downloads](CHECKPOINTS.md)

**Picking by hardware?** Start with [Gemma 4 26B Q4](models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md) or [Qwen3.8 27B Q4_K](models/huihui-ai-Huihui-Qwen3.8-27B-abliterated-GGUF/README.md) for smaller downloads, or [GLM 5.3 Flash FP8](models/dealignai-GLM-5.3-Flash-UNCENSORED-FP8/README.md) for a compatible server runtime.

## Which model should I try?

| Your task | Start here |
|:--|:--|
| Local roleplay, character chat or fiction | [Gemma 4 26B](models/gemma-4-26b-uncensored/README.md#what-its-good-for) |
| Research, long documents or frontend planning | [Kimi K3.1 Pro](models/kimi-k3.1-pro-abliterated/README.md#what-its-good-for) |
| Coding and batch work on a budget | [DeepSeek 1017](models/deepseek-v4.1-flash-1017-abliterated/README.md#what-its-good-for) |
| Multi-file debugging and terminal-heavy development | [GLM 5.3](models/glm-5.3-abliterated/README.md#what-its-good-for) |
| Defensive cybersecurity: code review, patch review and triage | [Kimi K3.1 Pro](models/kimi-k3.1-pro-abliterated/README.md#what-its-good-for) · [GLM 5.3](models/glm-5.3-abliterated/README.md#what-its-good-for) · [Cyber benchmarks](RANKINGS.md#defensive-cybersecurity-cwe-bench) |
| Everyday coding and documentation | [GLM 5.3 Flash](models/glm-5.3-flash-abliterated/README.md#what-its-good-for) |
| Local general chat and summarization | [Qwen3.8 27B](families/qwen/README.md#what-is-qwen38-27b-good-for) |

[How to choose and compare on your own work →](docs/choose-a-model.md)

## Browse by family

| Family | Model profiles | Downloads |
| :-- | :-- | :-- |
| **[DeepSeek](families/deepseek/README.md)** | [V4.1 Flash 1017 Abliterated](models/deepseek-v4.1-flash-1017-abliterated/README.md) · [V4.1 Flash Abliterated](models/deepseek-v4.1-flash-abliterated/README.md) | [FP8 + FP4 · GGUF · MLX](families/deepseek/README.md) |
| **[GLM](families/glm/README.md)** | [GLM 5.3 Abliterated](models/glm-5.3-abliterated/README.md) · [GLM 5.3 Flash Abliterated](models/glm-5.3-flash-abliterated/README.md) | [FP8 · MXFP4 · GGUF · MLX](families/glm/README.md) |
| **[Kimi](families/kimi/README.md)** | [Kimi K3.1 Pro Abliterated](models/kimi-k3.1-pro-abliterated/README.md) | [MXFP4](models/kimi-k3.1-pro-abliterated/README.md#downloads) |
| **[Gemma](families/gemma/README.md)** | [Gemma 4 26B Uncensored](models/gemma-4-26b-uncensored/README.md) | [BF16 · GGUF · NVFP4 · MLX](families/gemma/README.md) |
| **[Qwen](families/qwen/README.md)** | [Qwen abliterated models](families/qwen/README.md) | [Safetensors · GGUF · NInfer](families/qwen/README.md) |

[All checkpoints](MODELS.md#hugging-face-checkpoints) · [Pick a local build](docs/04-running-models-locally.md) · [Abliterated vs uncensored](docs/02-abliterated-vs-uncensored.md)

## How big are the downloads?

Gemma 4 26B QAT and Qwen3.8 27B have 4-bit GGUF files around **14 to 17 GB**. The indexed GLM 5.3 Flash FP8 build is **328 GB**; the Kimi K3.1 Pro MXFP4 shards total **1.56 TB**. That's download size, not the RAM or VRAM required to run them.

[![Log-scale download size chart for selected weights, from Gemma 4 26B Q4 to Kimi K3.1 Pro MXFP4.](assets/download-sizes.png)](CHECKPOINTS.md)

[Open the size table and exact file links →](CHECKPOINTS.md#download-size-by-build)

## Side-by-side comparisons

| Compare | Short answer |
|:--|:--|
| [Kimi K3.1 Pro vs DeepSeek 1017](comparisons/kimi-vs-deepseek.md) | Kimi leads the Intelligence Index and Arena frontend snapshot. DeepSeek costs less per Artificial Analysis task. |
| [GLM 5.3 vs GLM 5.3 Flash](comparisons/glm-vs-flash.md) | GLM 5.3 scores 66.9 vs 63.4 on published DeepSWE v1.1; Flash is the cheaper hosted listing. |
| [GLM 5.3 vs DeepSeek 1017](comparisons/glm-vs-deepseek.md) | Tied at 32 overall at Max effort. GLM leads Terminal-Bench 4.1; DeepSeek leads FrontierCode-AA 2.0. |
| [DeepSeek V4.1 Flash vs 1017](comparisons/deepseek-1017-vs-flash.md) | 1017 scores 77.0 vs 74.2 on DeepSeek's DeepSWE v1.1 table. The downloadable builds are revision-specific. |

[Rankings and sources](RANKINGS.md) · [All published benchmark scores](comparisons/baselines.md) · [Abliterated API cost case study](comparisons/kimi-vs-deepseek-api-run.md)

## Frequently asked questions

### What is an abliterated model?

An abliterated model has had its weights edited to reduce certain refusals. **Uncensored** is a broader label and doesn't tell you whether weights were edited. [Abliterated vs uncensored](docs/02-abliterated-vs-uncensored.md).

### Which abliterated models can I run locally?

Start with the [Hugging Face checkpoint index](MODELS.md#hugging-face-checkpoints). GLM 5.3 Flash, Gemma 4 26B and Qwen have community GGUF builds. GLM 5.3 Flash and DeepSeek 1017 also have MLX builds, but the latter is much larger. [Choose by format and hardware](docs/04-running-models-locally.md).

### Where can I download GLM 5.3 Abliterated?

Huihui publishes **separate GGUF builds for GLM 5.3 and GLM 5.3 Flash**. The [GLM download guide](families/glm/README.md) links both, plus a Flash MLX port.

### Where can I download Kimi Abliterated?

[Yeta Labs' Kimi K3.1 Pro Abliterated](https://huggingface.co/yetalabs/Kimi-K3.1-Pro-abliterated) is ungated on Hugging Face and has **1.56 TB of weight shards**. Audn and Lyber publish separate gated builds. [Compare Kimi downloads and hosted IDs](families/kimi/README.md#where-can-i-download-kimi-abliterated).

### Is a DeepSeek jailbreak the same as DeepSeek Uncensored?

No. A **jailbreak** is an interaction, **uncensored** is a label, and **abliterated** describes a weight edit. The [DeepSeek guide](families/deepseek/README.md) links the 1017 downloads and the separate hosted IDs. For Gemma, Qwen and other edits, see the [Heretic model guide](docs/heretic-models.md).

[What fits on 8, 12, 16 or 24 GB of VRAM?](docs/06-faq.md#which-abliterated-gguf-can-i-try-with-8-12-16-or-24-gb-of-vram) · [Which files do I download?](docs/06-faq.md#do-i-download-every-gguf-file-or-just-one) · [All FAQs](docs/06-faq.md)

---

[Add a checkpoint or submit a test](CONTRIBUTING.md) · [Methodology](docs/03-how-models-are-ranked.md) · [Download the data](data/)

<p align="center">
  <img src="assets/offgrid-research-banner.png" width="480" alt=""><br>
  Maintained by <strong>Offgrid Research</strong>.
</p>
