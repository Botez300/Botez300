# Glossary

**Abliteration.** Removing the refusal direction from a model's residual stream by editing weights, without fine-tuning.

**Residual stream.** The vector space activations flow through across a transformer's layers. Refusal behavior has a direction in it; abliteration projects activations orthogonally to that direction.

**Refusal direction.** The component of activations that encodes "decline this request". Removing its contribution is the core of abliteration.

**Uncensored.** Category label for models that refuse less often, by any method: ablation, unfiltered serving, or fine-tuning.

**GGUF.** A single-file model format used by llama.cpp, Ollama and LM Studio. Most locally runnable builds in this index ship as GGUF.

**Quantization.** Storing weights at lower precision (Q4, Q5, MXFP4, NVFP4) to shrink memory needs. Applied after an ablation, heavy quantization can partially restore refusal behavior.

**Pinned build.** A checkpoint fixed to a revision or date, so results are reproducible. Contrast with rolling checkpoints that change underneath you.

**Preview.** A catalogue status meaning the variant is served but may change or be withdrawn. "Available" means generally available.

**Cached input.** A discounted input rate for tokens the provider has already processed recently. Matters a lot in agent loops with long system prompts.

**Per M tokens.** Pricing unit: US dollars per million tokens, listed separately for input and output.
