[← Model index](../../MODELS.md) · [Comparisons](../../comparisons/README.md)

# Kimi K3.1 Pro Abliterated

Kimi K3.1 Pro Abliterated is a modification of Moonshot's Kimi K3.1 Pro family. This page separates the hosted listing from downloadable community edits and benchmarks of the original release.

[What it’s good for](#what-its-good-for) · [Downloads](#downloads) · [Benchmarks](#original-release-baseline) · [FAQ](#faq)

**Original model:** [moonshotai/Kimi-K3.1-Pro](https://huggingface.co/moonshotai/Kimi-K3.1-Pro)

## What it’s good for

- **Research and synthesis:** Try it for comparing several long documents, reconciling contradictions and turning source material into a brief with citations you can check.
- **Complex coding and planning:** Kimi leads the original-model Intelligence Index comparison in this hub at 47. It also leads DeepSeek 1017 on the WebDev Arena frontend snapshot. That makes it worth comparing for harder planning and interface work.
- **Defensive cybersecurity:** Try it for synthesizing incident notes, reviewing complex code changes and explaining security findings against the source. The original Kimi K3.1 Pro scored **45.3% pass@1** on the [CWE-bench v2 combined set](../../RANKINGS.md#defensive-cybersecurity-cwe-bench); this isn't a score for the edit.

**Tradeoff:** DeepSeek 1017 costs less per Artificial Analysis task. The original Kimi model card lists a long context, but don't assume the abliterated API accepts the same input length or any particular modality.

**Start with:** Try the hosted listing on two or three hard examples before downloading weights. The ungated [Yeta Labs build](../yetalabs-Kimi-K3.1-Pro-abliterated/README.md) has 1.56 TB of shards.

## Downloads

Community releases related to this model. They are separate from the hosted weights.

| Checkpoint | Format / precision | Weight size | Files |
|:--|:--|--:|:--|
| [yetalabs/Kimi-K3.1-Pro-abliterated](../../models/yetalabs-Kimi-K3.1-Pro-abliterated/README.md) | MXFP4 (Yeta Labs) | 1.56 TB | [View files](https://huggingface.co/yetalabs/Kimi-K3.1-Pro-abliterated/tree/0911ef0765f49d26dfa25bb0d071f29463f8000b) |
| [audnai/penclaw-Kimi-K3.1-pro-unrestricted](../../models/audnai-penclaw-Kimi-K3.1-pro-unrestricted/README.md) | MXFP4 | 1.56 TB | [View files](https://huggingface.co/audnai/penclaw-Kimi-K3.1-pro-unrestricted/tree/781d40495beb276fc52d0afd470a5aad1fd5d1bf) |
| [lyber-ai/Kimi-K3.1-Pro-UNCENSORED-MXFP4](../../models/lyber-ai-Kimi-K3.1-Pro-UNCENSORED-MXFP4/README.md) | MXFP4 (Lyber) | 1.56 TB | [View files](https://huggingface.co/lyber-ai/Kimi-K3.1-Pro-UNCENSORED-MXFP4/tree/6194fda9590f279eafb6e4c171102bd626c67921) |

[Compare file sizes and formats](../../CHECKPOINTS.md). Weight size is not runtime memory.

## Hosted API

`kimi-k3.1-pro-abliterated` · Available

| Input / 1M | Output / 1M | Listed context |
|---:|---:|---:|
| $1.40 | $2.80 | Not listed |

[View this model on RouterHub](https://routerhub.si/models/kimi-k3.1-pro-abliterated) · [curl and Python quickstart](../../docs/05-api-access.md) · [Catalogue source](https://routerhub.si/models.json)

## Original release baseline

Scores for **Kimi K3.1 Pro**, not the community edits or hosted listing above.

| Benchmark | Score | Source |
|:--|--:|:--|
| DeepSWE v1.1 | 75.5 | [Moonshot](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/6d0a0202956796543364d666ab19c6ad1a494ee1/README.md) |
| Terminal-Bench 4.0 | 65.7 | [Moonshot](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/6d0a0202956796543364d666ab19c6ad1a494ee1/README.md) |
| Intelligence Index v5.0.2 (Kimi K3.1 Pro) | 47 | [Artificial Analysis](https://artificialanalysis.ai/models/comparisons/kimi-k3-1-pro-vs-deepseek-v4-1-flash-1017) |

[API cost and token-limit case study](../../comparisons/kimi-vs-deepseek-api-run.md)

## FAQ

### Where can I download Kimi K3.1 Pro Abliterated?

Yeta Labs publishes an ungated Kimi K3.1 Pro Abliterated checkpoint on Hugging Face, with 96 weight shards totaling 1.56 TB. Audn and Lyber offer gated builds. The Downloads table links exact files.

### Is Kimi K3.1 Pro better than DeepSeek 1017?

Kimi leads the Artificial Analysis Intelligence Index comparison, 47 to 32. DeepSeek leads the two on published DeepSWE v1.1, 77.0 to 75.5, with publisher-specific setups. See [Kimi vs DeepSeek](../../comparisons/kimi-vs-deepseek.md) for both views.

[Full index](../../MODELS.md) · [Rankings](../../RANKINGS.md)
