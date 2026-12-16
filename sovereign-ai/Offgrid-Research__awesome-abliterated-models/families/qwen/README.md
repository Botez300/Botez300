[← Model index](../../MODELS.md) · [Local model guide](../../docs/04-running-models-locally.md)

# Qwen Abliterated Models and GGUF Downloads

**Choose a Qwen base checkpoint first, then pick a quantization for your machine.** Qwen3.8 27B and Qwen3.6 35B A3B are different releases, not two formats of the same model.

| Release | Example community build |
|:--|:--|
| Qwen3.8 27B | [Huihui source safetensors](../../models/huihui-ai-Huihui-Qwen3.8-27B-abliterated/README.md) · [Huihui GGUF](../../models/huihui-ai-Huihui-Qwen3.8-27B-abliterated-GGUF/README.md) · [NInfer FP8/NVFP4](../../models/lyf-Qwen3.8-27B-Huihui-Abliterated-NInfer-NVFP4/README.md) · [0bserverx Heretic GGUF](../../models/0bserverx-Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/README.md) |
| Qwen3.8 Flash-Next | [SC117 Flash-Next GGUF](../../models/SC117-Qwen3.8-Flash-Next-GSQ-RCO-abliterated-GGUF/README.md) |
| Qwen3.6 35B A3B | [Huihui 35B A3B MTP GGUF](../../models/huihui-ai-Huihui-Qwen3.6-35B-A3B-abliterated-MTP-GGUF/README.md) |
| Qwen3.5 4B and 9B | [4B Q4_K_M](../../models/mradermacher-Huihui-Qwen3.5-4B-abliterated-GGUF/README.md#verified-file-sizes) · [9B Q4_K_M](../../models/mradermacher-Huihui-Qwen3.5-9B-abliterated-GGUF/README.md#verified-file-sizes) |

The [full Qwen index](../../MODELS.md#qwen) lists all tracked builds. Downloads help find commonly used files. They don't tell you which quantization fits your hardware or preserves the behavior you care about.

## Which 27B package takes less disk space?

Huihui's **Q4_K GGUF** is **16.8 GB**. The **NInfer v3** file is **21.5 GB** and needs a different runtime. The **source safetensors** total **55.6 GB**. [Compare the actual files](../../CHECKPOINTS.md#download-size-by-build) before deciding which format to use.

Wa1k3r's [Qwen3.8 27B CODER GGUF](../../models/Wa1k3r-Qwen3.8-27b-CODER-4q_xs-24GB-262k-Optimalcardfit/README.md) is an abliterated coding build made with LexiPanel. It's a single **18.3 GB** download with a built-in draft head. The publisher's long-context setup is specific to their Radeon RX 7900 XTX and llama.cpp settings.

## What is Qwen3.8 27B good for?

Try it as a local generalist for chat, summarizing notes, and small code explanations. Start with the Q4_K GGUF if you have room beyond the **16.8 GB** weight file for context and runtime overhead. Compare it with [Gemma 4 26B](../gemma/README.md#is-gemma-4-26b-good-for-roleplay) if the main job is character dialogue, and with the hosted coding models if passing tests matters more than running locally.
