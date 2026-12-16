# Abliterated vs uncensored vs jailbreak: what changes?

An **abliterated** model has modified weights. **Uncensored** is a broader label that doesn't identify what changed. A **jailbreak** is an input or interaction, not a different checkpoint. **Heretic** is a tool used to produce some weight edits.

| Term | What it tells you | What it doesn't tell you |
|---|---|---|
| **Abliterated** | The publisher describes a weight edit intended to reduce certain refusals. | Which edit was used, whether weights are downloadable, or how behavior changed on a given task. |
| **Uncensored** | The listing describes a model as less restrictive. | Whether the weights changed or what, if anything, the serving stack does differently. |
| **Jailbreak** | An interaction intended to get a model to behave differently from its ordinary responses. | This isn't a downloadable model or a permanent change to the weights. |
| **[Heretic](heretic-models.md)** | The publisher attributes the weight edit to Heretic. | The base model, quantization, hardware requirements or how well the edit performed. |

For an API, record the exact model ID and settings. For local weights, record the repository, revision, format, quantization and runtime. Similar names are not proof of matching weights or behavior.

[DeepSeek example](../families/deepseek/README.md#is-a-deepseek-jailbreak-the-same-as-a-deepseek-abliterated-model) · [Hosted models](../MODELS.md#hosted-models) · [Hugging Face checkpoints](../MODELS.md#hugging-face-checkpoints)
