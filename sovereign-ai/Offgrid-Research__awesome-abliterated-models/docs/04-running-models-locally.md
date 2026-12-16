# Find an abliterated model to run locally

Start with a [Hugging Face checkpoint](../MODELS.md#hugging-face-checkpoints), not an API model ID. Open its weight files and check the exact format, quantization and total download size before choosing a runtime.

| If you're looking for | Start with | Check before downloading |
|---|---|---|
| GLM 5.3 Flash in a GGUF runtime | [Huihui GLM 5.3 Flash GGUF](../models/huihui-ai-Huihui-GLM-5.3-Flash-abliterated-GGUF/README.md) | Runtime support for this architecture, plus the actual quantization and shard names |
| GLM 5.3 Flash on Apple Silicon | [Grant AI GLM 5.3 Flash MLX](../models/grant-ai-GLM-5.3-Flash-Abliterated-MLX-4bit/README.md) | MLX version and available unified memory |
| A DeepSeek V4 Flash GGUF | [Huihui DeepSeek V4 Flash](../models/huihui-ai-Huihui-DeepSeek-V4-Flash-abliterated-ds4-GGUF/README.md) | Runtime support for the published build; this is not 1017 |
| DeepSeek V4.1 Flash 1017 | [Huihui 1017 GGUF](../models/huihui-ai-Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF/README.md) · [apetersson MLX](../models/apetersson-DeepSeek-V4.1-Flash-1017-Abliterated-MLX/README.md) | Some GGUF folders are patches; the MLX publisher documents a 256 GiB setup |
| Gemma 4 26B Abliterated GGUF | [SC117 Gemma 4 26B QAT Heretic](../models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md) | The optional vision projector is separate; budget memory for context and runtime |
| A Gemma-family NVFP4 build | [AEON-7 SuperGemma 4 26B](../models/AEON-7-supergemma4-26b-abliterated-multimodal-nvfp4/README.md) | GPU and inference runtime support for NVFP4 |
| A Kimi K3.1 Pro edit | [Kimi checkpoints](../MODELS.md#kimi) | Weight shard sizes and publisher instructions; don't assume it will fit on a desktop |

File size is a starting point, not a memory budget. Allow room for the runtime and for the KV cache at your chosen context length. For a split checkpoint, count all the shards you need. Check the publisher's terms and any applicable base-model terms before redistributing weights.

## Community tools

- [LexiSuite](https://github.com/W61k3r/LexiSuite-Releases) is a proprietary local AI platform. Its LexiPanel interface includes an Abliteration Lab, documented in the [project's release notes](https://lexipanel.com/docs/Release-Notes.html). If you're looking for a model file rather than the platform, see Wa1k3r's [Qwen3.8 27B CODER GGUF](../models/Wa1k3r-Qwen3.8-27b-CODER-4q_xs-24GB-262k-Optimalcardfit/README.md), which has a publisher-documented llama.cpp setup.
