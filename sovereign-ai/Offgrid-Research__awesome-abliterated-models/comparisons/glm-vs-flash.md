# GLM 5.3 Abliterated vs GLM 5.3 Flash Abliterated

**GLM 5.3 scores higher on the published GLM benchmarks; GLM 5.3 Flash has cheaper listed hosted rates and a 4-bit MLX port.** The two releases also have separate GGUF builds. Flash isn't a quantization of GLM 5.3.

<!-- specs:start -->

| Listed spec | GLM 5.3 Abliterated | GLM 5.3 Flash Abliterated |
|---|---:|---:|
| Input per million tokens | $0.40 | $0.30 |
| Output per million tokens | $1.33 | $1.00 |
| Context window (tokens) | 1,048,576 | 1,048,576 |

<!-- specs:end -->

| Looking for | GLM 5.3 | GLM 5.3 Flash |
|---|---|---|
| Hosted specs | [GLM 5.3 Abliterated](../models/glm-5.3-abliterated/README.md) | [GLM 5.3 Flash Abliterated](../models/glm-5.3-flash-abliterated/README.md) |
| GGUF | [Huihui GLM 5.3](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-abliterated-GGUF) | [Huihui GLM 5.3 Flash](https://huggingface.co/huihui-ai/Huihui-GLM-5.3-Flash-abliterated-GGUF) |
| MLX | Not in this index | [Grant AI GLM 5.3 Flash 4-bit](https://huggingface.co/grant-ai/GLM-5.3-Flash-Abliterated-MLX-4bit) |

Check the checkpoint file size, format and runtime support before choosing a local build. The hosted context listing is not a measured local limit.

## Original releases

Z.ai reports **66.9** on DeepSWE v1.1 and **88.2** on Terminal-Bench 2.1 for GLM 5.3. The Flash release reports **63.4** and **84.3**, respectively. [See both sources](baselines.md). These are not scores for the abliterated variants.
