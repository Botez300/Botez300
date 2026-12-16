[← Model index](MODELS.md) · [Rankings](RANKINGS.md)

# Abliterated AI model downloads: FP8, GGUF, MXFP4 and MLX

Compare actual Hugging Face files before committing to a download. Each size below is tied to a specific revision and set of files, not an estimate from the parameter count.

[Download size table](#download-size-by-build) · [Format guide](#which-format-should-i-download) · [All model families](MODELS.md#hugging-face-checkpoints)

![Selected downloads on a log scale. Use the table for exact sizes and source files.](assets/download-sizes.png)

## Download size by build

**GB and TB are decimal.** Sizes cover only the files described in each row. Follow the publisher's instructions for any projector, cache, configuration or other required files. Download size is not runtime memory.

<!-- artifacts:start -->

| Build | Precision | Weight files | Source |
|:--|:--|--:|:--|
| [Qwen3.5 4B / GGUF Q4_K_M](models/mradermacher-Huihui-Qwen3.5-4B-abliterated-GGUF/README.md#verified-file-sizes) | Q4_K_M | 2.7 GB<br>1 file | [Pinned files](https://huggingface.co/mradermacher/Huihui-Qwen3.5-4B-abliterated-GGUF/blob/9d3aebb998fcf084086a3d1c60c31035fcfbf8e1/Huihui-Qwen3.5-4B-abliterated.Q4_K_M.gguf) |
| [Qwen3.5 9B / GGUF Q4_K_M](models/mradermacher-Huihui-Qwen3.5-9B-abliterated-GGUF/README.md#verified-file-sizes) | Q4_K_M | 5.6 GB<br>1 file | [Pinned files](https://huggingface.co/mradermacher/Huihui-Qwen3.5-9B-abliterated-GGUF/blob/419ca34f424adbd9276c09e0271cb6b718e8da1d/Huihui-Qwen3.5-9B-abliterated.Q4_K_M.gguf) |
| [Qwen3.8 27B Heretic / GGUF Q3_K_S](models/0bserverx-Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/README.md#verified-file-sizes) | Q3_K_S | 12.1 GB<br>1 file | [Pinned files](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/blob/ab8d7bd81d03117501e4da60cccdff4c80f0eea0/RVN-Q3_K_S-multilingual.gguf) |
| [Gemma 4 26B QAT / GGUF Q4](models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md#verified-file-sizes) | UD-Q4_K_XL | 14.2 GB<br>1 file | [Pinned files](https://huggingface.co/SC117/gemma-4-26B-A4B-it-qat-heretic-GGUF/blob/e6759b29958180a998f62f991e4c741fe9b4d452/gemma-4-26B-A4B-it-qat-heretic-UD-Q4_K_XL.gguf) |
| [Gemma 4 26B Heretic / MLX MXFP4](models/TheCluster-Gemma-4-26B-A4B-Heretic-MLX-mxfp4/README.md#verified-file-sizes) | MXFP4 with higher-precision exceptions | 14.8 GB<br>3 files | [Pinned files](https://huggingface.co/TheCluster/Gemma-4-26B-A4B-Heretic-MLX-mxfp4/tree/52ba0d39e884c99c4bc0b5bff0041116fff06a8f) |
| [SuperGemma 4 26B / NVFP4](models/AEON-7-supergemma4-26b-abliterated-multimodal-nvfp4/README.md#verified-file-sizes) | NVFP4 | 16.4 GB<br>1 file | [Pinned files](https://huggingface.co/AEON-7/supergemma4-26b-abliterated-multimodal-nvfp4/blob/5b89b15d265a4aaef6bc2f9e474ff0601d3e342b/model.safetensors) |
| [Qwen3.8 27B Heretic / GGUF Q4_K_M](models/0bserverx-Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/README.md#verified-file-sizes) | Q4_K_M | 16.5 GB<br>1 file | [Pinned files](https://huggingface.co/0bserverx/Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/blob/ab8d7bd81d03117501e4da60cccdff4c80f0eea0/RVN-Q4_K_M-multilingual.gguf) |
| [Qwen3.8 27B / GGUF Q4](models/huihui-ai-Huihui-Qwen3.8-27B-abliterated-GGUF/README.md#verified-file-sizes) | Q4_K | 16.8 GB<br>1 file | [Pinned files](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated-GGUF/blob/c4b90228246aef7ecc6cb2be9d80575a911a0f3a/Huihui-Qwen3.8-27B-abliterated-Q4_K.gguf) |
| [Qwen3.8 27B CODER (Wa1k3r) / GGUF IQ4_XS](models/Wa1k3r-Qwen3.8-27b-CODER-4q_xs-24GB-262k-Optimalcardfit/README.md#verified-file-sizes) | IQ4_XS with mixed precision | 18.3 GB<br>1 file | [Pinned files](https://huggingface.co/Wa1k3r/Qwen3.8-27b-CODER-4q_xs-24GB-262k-Optimalcardfit/blob/fdc29e2c3744724a171adea3141c4a59f3fcb2d9/Wa1k3r/Qwen3.8-27b-CODER-4q_xs-24GB-262k-Optimalcardfit.gguf) |
| [Qwen3.8 27B / NInfer v3](models/lyf-Qwen3.8-27B-Huihui-Abliterated-NInfer-NVFP4/README.md#verified-file-sizes) | Mixed FP8 / NVFP4 / BF16 | 21.5 GB<br>1 file | [Pinned files](https://huggingface.co/lyf/Qwen3.8-27B-Huihui-Abliterated-NInfer-NVFP4/blob/f6d8f59befe3bc2f429eb3dea29807bc3f6c5861/qwen3_8_27b_nvfp4.v3.ninfer) |
| [Gemma 4 26B Heretic / BF16](models/coder3101-gemma-4-26B-A4B-it-heretic/README.md#verified-file-sizes) | BF16 (config dtype) | 51.6 GB<br>2 files | [Pinned files](https://huggingface.co/coder3101/gemma-4-26B-A4B-it-heretic/tree/e6d09d5c434a5e91326ce9d779786a91e7aaae35) |
| [Qwen3.8 27B / Safetensors](models/huihui-ai-Huihui-Qwen3.8-27B-abliterated/README.md#verified-file-sizes) | Source checkpoint | 55.6 GB<br>18 files | [Pinned files](https://huggingface.co/huihui-ai/Huihui-Qwen3.8-27B-abliterated/tree/739e3c5b89849f6c238ce1e5b70008612ae42cdd) |
| [GLM 5.3 Flash / MXFP4 + FP8](models/AstoriasAI-GLM-5.3-Flash-Abliterated-MXFP4/README.md#verified-file-sizes) | MXFP4 + FP8 (publisher) | 185.1 GB<br>62 files | [Pinned files](https://huggingface.co/AstoriasAI/GLM-5.3-Flash-Abliterated-MXFP4/tree/a555893101dacdc39e8ad4eb4681eb7755526948) · gated |
| [GLM 5.3 Flash / MLX 4-bit](models/grant-ai-GLM-5.3-Flash-Abliterated-MLX-4bit/README.md#verified-file-sizes) | MLX 4-bit | 185.9 GB<br>35 files | [Pinned files](https://huggingface.co/grant-ai/GLM-5.3-Flash-Abliterated-MLX-4bit/tree/cbf4e8bd80e9227aa0a60c19b550bef6b390c04c) |
| [GLM 5.3 Flash / Block FP8](models/dealignai-GLM-5.3-Flash-UNCENSORED-FP8/README.md#verified-file-sizes) | Block FP8 | 328.3 GB<br>62 files | [Pinned files](https://huggingface.co/dealignai/GLM-5.3-Flash-UNCENSORED-FP8/tree/d5822b068da8ddb301665b48c58718e6e18a2c3a) |
| [DeepSeek V4.1 Flash / ds4 GGUF Q2](models/bigfat-DeepSeek-V4.1-Flash-Abliterated-GGUF/README.md#verified-file-sizes) | Q2, mixed | 365.7 GB<br>1 file | [Pinned files](https://huggingface.co/bigfat/DeepSeek-V4.1-Flash-Abliterated-GGUF/blob/f1e347bb905462eefeedfb4dd35011bac36c10e9/DeepSeek-V4.1-Flash-Abliterated-Q2.gguf) |
| [DeepSeek Flash 1017 / MLX oQ2.5e](models/apetersson-DeepSeek-V4.1-Flash-1017-Abliterated-MLX/README.md#verified-file-sizes) | Mixed oQ2.5e | 422.6 GB<br>53 files | [Pinned files](https://huggingface.co/apetersson/DeepSeek-V4.1-Flash-1017-Abliterated-MLX/tree/48969b50dcd7de17d0598beb6a8e5cb80fee2f4a) |
| [DeepSeek Flash 1017 / FP8 + FP4 experts](models/mrfakename-DeepSeek-V4.1-Flash-1017-abliterated/README.md#verified-file-sizes) | FP8 + FP4 experts | 510.3 GB<br>48 files | [Pinned files](https://huggingface.co/mrfakename/DeepSeek-V4.1-Flash-1017-abliterated/tree/3243710ae2f4f90262503ca27191ec4a73250c5b) |
| [DeepSeek V4.1 Flash / FP8 + MXFP4](models/s-zaizen-DeepSeek-V4.1-Flash-Abliterated/README.md#verified-file-sizes) | FP8 + MXFP4 | 510.3 GB<br>48 files | [Pinned files](https://huggingface.co/s-zaizen/DeepSeek-V4.1-Flash-Abliterated/tree/23da584e06e57ec43c896d286b44b822c9bb0ad6) |
| [Kimi K3.1 Pro / MXFP4 (Lyber)](models/lyber-ai-Kimi-K3.1-Pro-UNCENSORED-MXFP4/README.md#verified-file-sizes) | MXFP4 with BF16 attention (publisher) | 1.56 TB<br>96 files | [Pinned files](https://huggingface.co/lyber-ai/Kimi-K3.1-Pro-UNCENSORED-MXFP4/tree/6194fda9590f279eafb6e4c171102bd626c67921) · gated |
| [Kimi K3.1 Pro / MXFP4 (Yeta Labs)](models/yetalabs-Kimi-K3.1-Pro-abliterated/README.md#verified-file-sizes) | MXFP4 routed experts (config) | 1.56 TB<br>96 files | [Pinned files](https://huggingface.co/yetalabs/Kimi-K3.1-Pro-abliterated/tree/0911ef0765f49d26dfa25bb0d071f29463f8000b) |
| [Kimi K3.1 Pro / MXFP4](models/audnai-penclaw-Kimi-K3.1-pro-unrestricted/README.md#verified-file-sizes) | MXFP4 (publisher) | 1.56 TB<br>96 files | [Pinned files](https://huggingface.co/audnai/penclaw-Kimi-K3.1-pro-unrestricted/tree/781d40495beb276fc52d0afd470a5aad1fd5d1bf) · gated |

<!-- artifacts:end -->

## Which format should I download?

| If you see | What it means | What to check |
|:--|:--|:--|
| **FP8** on a safetensors checkpoint | 8-bit floating-point weights for some or all tensors | Block layout, mixed expert formats, compatible hardware and runtime |
| **MXFP4** or **NVFP4** | Different 4-bit floating-point schemes, not interchangeable | The exact scheme the inference engine reads and any higher-precision tensors |
| **BF16** | 16-bit floating point; typically a larger weight payload than a quantized version | Disk, RAM/VRAM and the framework's model support |
| **GGUF Q4_K / Q4_K_XL** | A GGUF file with a named quantization recipe | The exact quant, the number of shards and whether it needs a specialized runtime or an image projector |
| **MLX 4-bit** | A package for the MLX ecosystem on Apple Silicon | Unified memory, runtime support, and whether the publisher used SSD offload |
| **NInfer** | A runtime-specific artifact, not a generic model container | The exact NInfer version and GPU configuration documented by the publisher |

### Does the repository contain the entire model?

Not always. A repo can contain a full set of weights, a patch that needs the original shards, or just configuration files. Read the **Files** tab and the publisher's setup notes before downloading. For example, some folders in [Huihui's DeepSeek 1017 GGUF](models/huihui-ai-Huihui-DeepSeek-V4.1-Flash-1017-abliterated-GGUF/README.md) are patches, while the [native 1017 safetensors build](models/mrfakename-DeepSeek-V4.1-Flash-1017-abliterated/README.md) lists 48 weight shards.

[Machine-readable file sizes](data/artifacts.json) · [Local build guide](docs/04-running-models-locally.md) · [Report a file or size correction](CONTRIBUTING.md)
