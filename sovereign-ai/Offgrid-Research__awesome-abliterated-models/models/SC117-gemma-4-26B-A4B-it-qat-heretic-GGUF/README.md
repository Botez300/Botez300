[← Checkpoint index](../../MODELS.md#hugging-face-checkpoints)

# gemma-4-26B-A4B-it-qat-heretic-GGUF

GGUF files from the quantization-aware-trained branch. The publisher lists a roughly 14 GB 4-bit file and a separate vision projector; file size isn't total runtime memory.

**[Model card](https://huggingface.co/SC117/gemma-4-26B-A4B-it-qat-heretic-GGUF)** · **[Files](https://huggingface.co/SC117/gemma-4-26B-A4B-it-qat-heretic-GGUF/tree/e6759b29958180a998f62f991e4c741fe9b4d452)**

| Field | Value |
|---|---|
| Family | Gemma |
| Format | GGUF |
| Parent checkpoint | [coder3101/gemma-4-26B-A4B-it-qat-q4_0-unquantized-heretic](https://huggingface.co/coder3101/gemma-4-26B-A4B-it-qat-q4_0-unquantized-heretic), [google/gemma-4-26B-A4B-it-qat-q4_0-unquantized](https://huggingface.co/google/gemma-4-26B-A4B-it-qat-q4_0-unquantized) |
| Reported license label | apache-2.0 |
| Downloads | 17,245 |
| Likes | 49 |

## Verified file sizes

| Precision | Weight size | Scope |
|:--|--:|:--|
| [UD-Q4_K_XL](https://huggingface.co/SC117/gemma-4-26B-A4B-it-qat-heretic-GGUF/blob/e6759b29958180a998f62f991e4c741fe9b4d452/gemma-4-26B-A4B-it-qat-heretic-UD-Q4_K_XL.gguf) | 14.2 GB | Text weights; optional image projector is separate. |

[Compare against other builds](../../CHECKPOINTS.md#download-size-by-build).

## Before downloading

Check the exact quantization, shard list and runtime version in the model card. Use the actual file names from the publisher.

## Related hosted listings

- [Gemma 4 26B Uncensored](../../models/gemma-4-26b-uncensored/README.md)

[Checkpoint index](../../MODELS.md#hugging-face-checkpoints) · [Local build guide](../../docs/04-running-models-locally.md)
