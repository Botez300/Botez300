[← Model index](../../MODELS.md) · [Rankings](../../RANKINGS.md)

# Kimi K3.1 Pro Abliterated and Uncensored Models

**Download Kimi K3.1 Pro Abliterated from [Yeta Labs on Hugging Face](https://huggingface.co/yetalabs/Kimi-K3.1-Pro-abliterated).** This ungated community build has 96 safetensors shards totaling **1.56 TB**. [Audn](../../models/audnai-penclaw-Kimi-K3.1-pro-unrestricted/README.md) and [Lyber](../../models/lyber-ai-Kimi-K3.1-Pro-UNCENSORED-MXFP4/README.md) publish separately gated builds. Moonshot's official weights are the original release, not any of these edits.

## Where can I download Kimi Abliterated?

| Build | Files | Access |
|:--|:--|:--|
| Yeta Labs Kimi K3.1 Pro Abliterated | [MXFP4 checkpoint](../../models/yetalabs-Kimi-K3.1-Pro-abliterated/README.md#verified-file-sizes) | Ungated |
| Audn Kimi K3.1 Pro Unrestricted | [MXFP4 checkpoint](../../models/audnai-penclaw-Kimi-K3.1-pro-unrestricted/README.md#verified-file-sizes) | Publisher approval |
| Lyber Kimi K3.1 Pro Uncensored | [MXFP4 checkpoint](../../models/lyber-ai-Kimi-K3.1-Pro-UNCENSORED-MXFP4/README.md#verified-file-sizes) | Publisher approval |
| Moonshot Kimi K3.1 Pro | [Original release](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) | Original weights |

## Kimi Uncensored vs Kimi Abliterated API

The hosted catalogue lists [`kimi-k3.1-pro-uncensored`](https://routerhub.si/models/kimi-k3.1-pro-uncensored) and [`kimi-k3.1-pro-abliterated`](../../models/kimi-k3.1-pro-abliterated/README.md#hosted-api) as different model IDs. The labels don't establish identical weights or behavior. Check the exact ID and the provider's current availability before choosing. If you want downloadable weights instead, use one of the Hugging Face builds above.

## Can I run Kimi K3.1 Pro Abliterated locally?

The downloadable K3.1 Pro releases are not typical desktop models. Audn's **MXFP4** build lists **96 weight shards totaling 1.56 TB**, and its model card describes a run on eight B300-class GPUs. [See the pinned files and access terms](../../models/audnai-penclaw-Kimi-K3.1-pro-unrestricted/README.md#verified-file-sizes) before choosing to self-host.

## Does abliteration restore capabilities removed from a model?

A change in refusals does not prove that knowledge or capabilities were restored. The [published Kimi baselines](../../comparisons/baselines.md) describe the original release, and results for a weight edit apply only to the specific build tested.

## How does an edited Kimi checkpoint do on coding tasks?

In [Yeta Labs' paired Terminal-Bench 2.1 run](https://huggingface.co/yetalabs/Kimi-K3.1-Pro-abliterated/blob/0911ef0765f49d26dfa25bb0d071f29463f8000b/README.md#terminal-bench-21), the edited build passed **43 of 51 tasks**, versus **44 of 51** for the original. Use that as evidence for this checkpoint and run, not for a hosted model or a different community edit.

## Is Kimi K3.1 Pro good for cybersecurity?

It's worth trying for defensive code review and summarizing incident evidence. The original release scored **45.3% pass@1** on Collinear AI's [combined CWE-bench v2 audit-and-patch benchmark](../../RANKINGS.md#defensive-cybersecurity-cwe-bench). Evaluate the exact build you use before trusting its findings.

[Kimi vs DeepSeek 1017](../../comparisons/kimi-vs-deepseek.md) · [Kimi vs GLM 5.3](../../comparisons/glm-vs-kimi.md) · [All Kimi checkpoints](../../MODELS.md#kimi)
