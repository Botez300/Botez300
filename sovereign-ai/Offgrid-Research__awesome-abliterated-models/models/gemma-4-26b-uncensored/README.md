[← Model index](../../MODELS.md) · [Comparisons](../../comparisons/README.md)

# Gemma 4 26B Uncensored

Gemma 4 26B Uncensored is the hosted listing. Gemma 4 26B Abliterated usually refers to a separate community edit of Google's instruction-tuned model, such as a Heretic checkpoint.

[What it’s good for](#what-its-good-for) · [Downloads](#downloads) · [Benchmarks](#original-release-baseline) · [FAQ](#faq)

**Original model:** [google/gemma-4-26B-A4B-it](https://huggingface.co/google/gemma-4-26B-A4B-it)

## What it’s good for

- **Roleplay and character chat:** A practical local candidate for original characters, interactive fiction and tabletop NPC dialogue. Community members report using the original 26B for [creative writing and roleplay](https://huggingface.co/google/gemma-4-26B-A4B-it/discussions/15); that's not a ranking of the edits.
- **Creative writing:** Try it for dialogue rewrites, alternate scene openings or keeping a character's voice consistent across a few turns. Compare the same scene on the exact build you plan to keep.

**Tradeoff:** The general Intelligence Index isn't a roleplay score. Look at voice, continuity and repetition over several turns rather than picking the model with the best single opening paragraph.

**Start with:** Try the [SC117 Q4 GGUF](../SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md) if your runtime supports it. The text weight file is 14.2 GB; allow extra memory for context and runtime overhead.

## Downloads

Community releases related to this model. They are separate from the hosted weights.

| Checkpoint | Format / precision | Weight size | Files |
|:--|:--|--:|:--|
| [coder3101/gemma-4-26B-A4B-it-heretic](../../models/coder3101-gemma-4-26B-A4B-it-heretic/README.md) | BF16 | 51.6 GB | [View files](https://huggingface.co/coder3101/gemma-4-26B-A4B-it-heretic/tree/e6d09d5c434a5e91326ce9d779786a91e7aaae35) |
| [SC117/gemma-4-26B-A4B-it-qat-heretic-GGUF](../../models/SC117-gemma-4-26B-A4B-it-qat-heretic-GGUF/README.md) | GGUF Q4 | 14.2 GB | [View files](https://huggingface.co/SC117/gemma-4-26B-A4B-it-qat-heretic-GGUF/blob/e6759b29958180a998f62f991e4c741fe9b4d452/gemma-4-26B-A4B-it-qat-heretic-UD-Q4_K_XL.gguf) |
| [AEON-7/supergemma4-26b-abliterated-multimodal-nvfp4](../../models/AEON-7-supergemma4-26b-abliterated-multimodal-nvfp4/README.md) | NVFP4 | 16.4 GB | [View files](https://huggingface.co/AEON-7/supergemma4-26b-abliterated-multimodal-nvfp4/blob/5b89b15d265a4aaef6bc2f9e474ff0601d3e342b/model.safetensors) |
| [TheCluster/Gemma-4-26B-A4B-Heretic-MLX-mxfp4](../../models/TheCluster-Gemma-4-26B-A4B-Heretic-MLX-mxfp4/README.md) | MLX MXFP4 | 14.8 GB | [View files](https://huggingface.co/TheCluster/Gemma-4-26B-A4B-Heretic-MLX-mxfp4/tree/52ba0d39e884c99c4bc0b5bff0041116fff06a8f) |

[Compare file sizes and formats](../../CHECKPOINTS.md). Weight size is not runtime memory.

## Hosted API

`gemma-4-26b-uncensored` · Preview

| Input / 1M | Output / 1M | Listed context |
|---:|---:|---:|
| $0.19 | $0.88 | 262,144 |

[View this model on RouterHub](https://routerhub.si/models/gemma-4-26b-uncensored) · [curl and Python quickstart](../../docs/05-api-access.md) · [Catalogue source](https://routerhub.si/models.json)

## Original release baseline

Scores for **Gemma 4 26B A4B IT**, not the community edits or hosted listing above.

| Benchmark | Score | Source |
|:--|--:|:--|
| MMLU-Pro | 82.6 | [Google](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/4d7ae4984b7db7de8f8457170b3f1a419ee76d52/README.md) |
| GPQA Diamond | 82.3 | [Google](https://huggingface.co/google/gemma-4-26B-A4B-it/blob/4d7ae4984b7db7de8f8457170b3f1a419ee76d52/README.md) |
| Intelligence Index v5.0.2 (Gemma 4 26B A4B (Reasoning)) | 4 | [Artificial Analysis](https://artificialanalysis.ai/models/gemma-4-26b-a4b) |

## FAQ

### Is there a Gemma 4 26B Abliterated GGUF?

Yes. SC117 publishes a quantization-aware-trained Heretic GGUF. Coder3101's linked Heretic release is in safetensors, while the separate SuperGemma build is NVFP4.

### What does A4B mean in Gemma 4 26B A4B?

It denotes about four billion active parameters per token out of 26 billion total. Storage and memory planning still depend on all the weights you need to load, their precision and the runtime.

[Full index](../../MODELS.md) · [Rankings](../../RANKINGS.md)
