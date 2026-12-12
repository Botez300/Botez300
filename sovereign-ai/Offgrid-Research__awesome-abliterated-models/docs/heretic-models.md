[← Model index](../MODELS.md) · [Download sizes](../CHECKPOINTS.md)

# Heretic models: what the label means and where to find the weights

**A Heretic model is a community checkpoint edited using the [Heretic project](https://github.com/p-e-w/heretic).** Heretic is a weight-editing tool, not a model family, a file format or a quality score. A Gemma Heretic and a Qwen Heretic still come from different original models.

## Where can I download Heretic models?

| Model | Checkpoint files |
|:--|:--|
| Gemma 4 26B A4B Heretic | [Coder3101 BF16 safetensors](../models/coder3101-gemma-4-26B-A4B-it-heretic/README.md) · [TheCluster MXFP4 MLX conversion](../models/TheCluster-Gemma-4-26B-A4B-Heretic-MLX-mxfp4/README.md) |
| Gemma 4 26B A4B QAT Heretic | [SC117 Q4 GGUF](../models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md) |
| Qwen3.8 27B Heretic | [0bserverx GGUF](../models/0bserverx-Qwen3.8-27B-Heretic-Abliterated-Uncensored-GGUF/README.md) |
| DeepSeek V4.1 Flash 1017 Heretic derivative | [apetersson MLX build](../models/apetersson-DeepSeek-V4.1-Flash-1017-Abliterated-MLX/README.md), which credits the pqhaz Heretic checkpoint |

## Does a lower KL divergence mean a Heretic model is better?

Lower KL divergence means the edited model's output distribution stayed closer to the original on the inputs used for that measurement. It does **not** measure answer correctness, coding ability or long-context quality. Compare KL only when the reference model and test setup match. For your own workload, look for a paired test of the original and edited revision on the same tasks.

## Is a Heretic GGUF the same as the original Heretic release?

Not necessarily. A GGUF may be a quantized export of an existing Heretic checkpoint, or be derived from a different branch of the original model. Read the Hugging Face `base_model` field and the publisher's notes, then check the exact quant and runtime. [Read the format and file-size guide](../CHECKPOINTS.md#which-format-should-i-download).
