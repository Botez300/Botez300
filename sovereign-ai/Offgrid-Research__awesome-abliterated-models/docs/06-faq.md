[← Model index](../MODELS.md) · [Rankings](../RANKINGS.md)

# Abliterated and uncensored AI models: FAQ

[Choosing a model](#choosing-a-model) · [Downloading weights](#downloading-weights) · [Running locally](#running-locally) · [Comparing results](#comparing-results)

## Choosing a model

### Which abliterated model should I choose?

Try **[Gemma 4 26B](../models/gemma-4-26b-uncensored/README.md#what-its-good-for)** for local roleplay, **[DeepSeek 1017](../models/deepseek-v4.1-flash-1017-abliterated/README.md#what-its-good-for)** for cost-conscious coding, or **[Kimi K3.1 Pro](../models/kimi-k3.1-pro-abliterated/README.md#what-its-good-for)** for complex research and synthesis. For defensive security review, [compare Kimi and GLM 5.3](../RANKINGS.md#defensive-cybersecurity-cwe-bench). These are starting points, not an overall ranking of edited weights. [Choose by task](choose-a-model.md).

### Are abliterated and uncensored the same thing?

No. Abliterated refers to a weight edit intended to reduce certain refusals. Uncensored is a label, not proof of a technique or a guarantee about replies. [Abliterated vs uncensored](02-abliterated-vs-uncensored.md).

### What is a Heretic model?

Heretic is the tool named by the publisher, not the original model or the download format. [See Heretic builds for Gemma, Qwen and DeepSeek](heretic-models.md), with the exact checkpoint names and formats.

## Downloading weights

### Where do I download abliterated models on Hugging Face?

Use the [Hugging Face checkpoint index](../MODELS.md#hugging-face-checkpoints) and open the exact file tree. The [Kimi guide](../families/kimi/README.md#where-can-i-download-kimi-abliterated) separates ungated from gated builds, the [GLM guide](../families/glm/README.md) separates GLM 5.3 from Flash, and the [DeepSeek guide](../families/deepseek/README.md) separates 1017 from the older releases. An API ID is not a file you can download.

### Why can I see the model card but not download the weights?

The repo may be **gated**: sign in to Hugging Face and request access. Some publishers approve automatically; others approve manually. A public card can also be config-only, so look for weight files under **Files**. For example, [Yeta Labs' Kimi K3.1 Pro build](../models/yetalabs-Kimi-K3.1-Pro-abliterated/README.md#verified-file-sizes) is ungated and lists 96 weight shards. [Hugging Face's gated-model guide](https://huggingface.co/docs/hub/models-gated#access-gated-models-as-a-user).

### Do I download every GGUF file or just one?

Download **one quantization**, not every alternative in the repo. If that quant is split, get all of its numbered shards. If you're looking at a patch-only release, it needs matching upstream files. An `mmproj` file is a separate visual projector for builds that use one; check the publisher's instructions if you want image input. [Full files vs patches](../CHECKPOINTS.md#does-the-repository-contain-the-entire-model).

### What does a pinned Hugging Face revision mean?

A link with a commit hash points to a specific file version, not whatever happens to be on `main`. Pin the revision and note the quantization and runtime when sharing results. The [download-size table](../CHECKPOINTS.md#download-size-by-build) uses pinned listings so file sizes can be checked later.

### Is ungated the same as free for commercial use?

No. **Ungated means you don't need approval to download.** Commercial use and redistribution rights depend on the checkpoint license and any applicable upstream terms. Read both before deploying or repackaging a community build.

## Running locally

### Is there a GLM 5.3 Flash Abliterated GGUF for Ollama or llama.cpp?

There is a [Huihui GGUF](../models/huihui-ai-Huihui-GLM-5.3-Flash-abliterated-GGUF/README.md). GGUF is a file format, not a compatibility guarantee: check whether your installed runtime supports this model architecture and build. For Apple Silicon the [GLM 5.3 Flash MLX port](../models/grant-ai-GLM-5.3-Flash-Abliterated-MLX-4bit/README.md) is a separate option.

### Which abliterated GGUF can I try with 8, 12, 16 or 24 GB of VRAM?

Start with a weight file that leaves room for the runtime and your context. These are **download sizes and starting points**, not guaranteed fits or measured speeds.

| GPU memory to plan around | Example to try | Weight file |
|:--|:--|--:|
| 8 GB | [Qwen3.5 4B Q4_K_M](../models/mradermacher-Huihui-Qwen3.5-4B-abliterated-GGUF/README.md#verified-file-sizes) | 2.7 GB |
| 12 GB | [Qwen3.5 9B Q4_K_M](../models/mradermacher-Huihui-Qwen3.5-9B-abliterated-GGUF/README.md#verified-file-sizes) | 5.6 GB |
| 16 GB | [Qwen3.8 27B Heretic Q3_K_S](../models/0bserverx-Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/README.md#verified-file-sizes) | 12.1 GB |
| 24 GB | [Qwen3.8 27B Heretic Q4_K_M](../models/0bserverx-Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/README.md#verified-file-sizes) | 16.5 GB |

Start with a short context and observe peak memory before increasing it. A long context, image projector or concurrent requests can change the fit. The [27B publisher's notes](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF) distinguish the 16 GB and 24 GB suggestions for that specific build.

### Can I run Gemma, GLM or DeepSeek on 16 GB of VRAM?

**Gemma 4 26B Q4 is a candidate to check, but 16 GB is tight.** [SC117's text weight file](../models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md#verified-file-sizes) is 14.2 GB before the context cache and runtime buffers. The indexed GLM 5.3 Flash and DeepSeek 1017 builds are much larger; don't plan on loading them fully onto a 16 GB card. The [DeepSeek 1017 MLX publisher](../models/apetersson-DeepSeek-V4.1-Flash-1017-Abliterated-MLX/README.md) documents a 256 GiB Mac setup, not a small GPU.

### Should I choose FP8, GGUF or MLX?

Choose the **runtime first**. GGUF is a container used by compatible local runners, MLX builds target Apple Silicon, and FP8 is a precision rather than a file format. An FP8 safetensors checkpoint can need a different runtime from a 4-bit GGUF of the same model. [Formats and verified file sizes](../CHECKPOINTS.md#which-format-should-i-download).

### Does running a model locally keep my prompts offline?

Only if the runner and everything it calls stay local. Check whether your client uses a hosted fallback, telemetry, web search, remote embeddings or tools. Downloading local weights does not prevent a client or plugin from sending data elsewhere.

## Comparing results

### Is a hosted uncensored model identical to a community checkpoint?

Not from its name alone. A match needs a publisher statement or a weight revision you can check. For hosted use, record the exact API ID and settings. For a local download, record the Hugging Face repo, revision, quantization and runtime.

### Does abliteration improve the model's benchmark score?

Changing refusals doesn't establish an accuracy gain. Compare the original and exact edited checkpoint on the same tasks with the same settings. For example, [Yeta Labs reports 43/51 vs 44/51 on its paired Kimi Terminal-Bench 2.1 run](../families/kimi/README.md#how-does-an-edited-kimi-checkpoint-do-on-coding-tasks). That result doesn't transfer to another build. [How rankings handle different kinds of evidence](03-how-models-are-ranked.md).

### What does an empty reply count as?

No visible text, not an automatic refusal or an indicator of answer quality. The [Kimi vs DeepSeek API case study](../comparisons/kimi-vs-deepseek-api-run.md) shows an example that got text on a higher-cap retry.
