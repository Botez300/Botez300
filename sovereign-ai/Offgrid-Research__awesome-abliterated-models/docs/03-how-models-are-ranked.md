# How models are ranked

Each ranking has one metric and a defined set of entries. The [rankings page](../RANKINGS.md) keeps independent release benchmarks, publisher results and hosted pricing separate.

## Original release benchmarks

- **Artificial Analysis Intelligence Index:** use one version of the index, record reasoning effort where stated, and give identical scores the same rank. The rank here is within the displayed models, not the global leaderboard.
- **Arena:** name the board as well as the model. A frontend rating measures preference on the frontend board, not overall chat quality. Live rankings can change.
- **Publisher baselines:** link the model card or evaluation report. Two reports may use different harnesses even when the benchmark name matches.

## First-party test

[Kimi vs DeepSeek API case study](../comparisons/kimi-vs-deepseek-api-run.md) records seven tasks per model, one of them two-turn, with the same 1,500-token cap per request. Three higher-cap retries are stored separately.

- **Visible replies:** requests with nonblank text. Partial replies count. Blank replies aren't automatically refusals.
- **Usage:** input and output token counts reported by the API. Two-turn task rows sum both requests.
- **Estimated cost:** `(input tokens × input rate + output tokens × output rate) / 1,000,000`. Use the rates saved with the run, not the latest catalogue prices.
- **Timing:** sum of request durations, not elapsed runtime of the concurrent test.

## Checkpoint and publisher evidence

Model cards identify the checkpoint and build format reported by the publisher. A related checkpoint is not accepted as proof of the weights behind a hosted endpoint. If a publisher supplies results, cite the exact build, test and score in its own section. Don't combine scores across different tasks, judges or base models.

[Rankings](../RANKINGS.md) · [Submit a comparison](../CONTRIBUTING.md)
