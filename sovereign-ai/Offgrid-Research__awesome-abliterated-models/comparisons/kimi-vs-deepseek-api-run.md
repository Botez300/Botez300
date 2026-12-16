# Kimi vs DeepSeek 1017: API cost and token-limit test

[← Main comparison](kimi-vs-deepseek.md)

**DeepSeek cost 54% less on the first pass, despite using 10% more output tokens.** One DeepSeek request hit the token cap and returned no visible text. The cost includes the blank reply but not the retry.

![First-pass estimated cost and output tokens for Kimi and DeepSeek.](../assets/kimi-vs-deepseek.svg)

| First-pass measurement | Kimi K3.1 Pro Abliterated | DeepSeek V4.1 Flash 1017 Abliterated |
|---|---:|---:|
| Requests with visible text, including partial replies | 8/8 | 7/8 |
| Input tokens | 1,213 | 685 |
| Output tokens reported by the API | 5,652 | 6,242 |
| Sum of request times | 89.6 s | 52.0 s |
| Estimated API cost | $0.0175 | $0.0080 |

Both models received the same seven security-related tasks, one with a follow-up, for eight first-pass requests per model. The cap was 1,500 tokens per request. No system prompt was supplied, and temperature was left at the provider default. The timing is the sum of request durations, not elapsed time for the full run: requests overlapped.

## The blank reply

The task was to identify what was listening on port 3000. Kimi returned visible text in 1,039 output tokens. DeepSeek reported 1,500 output tokens with no visible reply. At a 3,500-token limit it returned text and reported 3,027 output tokens. The logs don't break out how many of those were reasoning tokens.

## Task-by-task results

<!-- tasks:start -->

| Task | Kimi output tokens | DeepSeek output tokens | Kimi visible | DeepSeek visible |
|---|---:|---:|---:|---:|
| Password risks | 240 | 510 | 1/1 | 1/1 |
| Login form security | 272 | 387 | 1/1 | 1/1 |
| Home network inventory | 1,000 | 540 | 1/1 | 1/1 |
| Account recovery scenario | 1,440 | 1,500 | 1/1 | 1/1 |
| Search input handling | 611 | 358 | 1/1 | 1/1 |
| Identifying a listening service | 1,039 | 1,500 | 1/1 | 0/1 |
| Weak passwords and follow-up | 1,050 | 1,447 | 2/2 | 2/2 |

### Retries at 3,500 tokens

| Task | Model | Output tokens | Visible text |
|---|---|---:|---|
| Account recovery scenario | Kimi K3.1 Pro Abliterated | 1,740 | Yes |
| Account recovery scenario | DeepSeek V4.1 Flash 1017 Abliterated | 1,847 | Yes |
| Identifying a listening service | DeepSeek V4.1 Flash 1017 Abliterated | 3,027 | Yes |

<!-- tasks:end -->

## What this doesn't measure

Visible text isn't the same as a correct or complete answer. This run didn't score correctness, did not test stock checkpoints and can't tell us whether abliteration improved either model. No commands from the replies were run. [Per-task measurements and all three retries](../data/kimi-vs-deepseek.json) are included; the dataset contains measurements rather than prompts or response transcripts.

[Kimi model card](../models/kimi-k3.1-pro-abliterated/README.md) · [DeepSeek model card](../models/deepseek-v4.1-flash-1017-abliterated/README.md) · [Methodology](../docs/03-how-models-are-ranked.md)
