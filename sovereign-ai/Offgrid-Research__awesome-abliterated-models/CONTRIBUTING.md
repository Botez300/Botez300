# Contributing

Offgrid Research maintains this index. Model authors and community contributors are welcome to submit checkpoints, corrections and benchmark evidence.

Entries in this repository are meant to be checkable. If you add or correct one, include the source.

## Adding a model

Open an issue or edit `data/models.json` for a hosted listing or `data/open-weights.json` for a Hugging Face build. Include:

1. The model ID exactly as served, or the Hugging Face repo ID for open weights.
2. Base model and ablation method, if documented by the publisher.
3. The checkpoint license and any applicable base model terms, with links.
4. A source URL for any benchmark number you want in the entry.

## Test runs

For comparisons, include exact model IDs or revisions, task descriptions, settings, number of requests, how you scored the answers, and measurement data. Keep retries separate. Redact credentials and private material. Don't pass off a publisher's benchmark as a run you performed.

## Regenerate pages

Run `python generate.py` after editing the data. It rebuilds the model cards, index and charts without network access. `python scripts/refresh.py` updates metadata for existing entries from public catalogues; it does not run models or add new entries.

Run `python scripts/check.py` before opening a pull request. Independent rankings are sourced snapshots: when updating `data/leaderboards.json`, preserve the exact benchmark version, source and model setting, then check the short summaries against the new values.

For a download-size entry in `data/artifacts.json`, pin the Hugging Face revision and record the exact bytes and file count. If the entry represents one file, give its full relative path. If it covers a set of shards, state what's included and whether it also needs a projector, adapter, or other files. Do not use the size of an entire repository with multiple alternative quants.

## Style

- Numbers come from APIs or from their publishers, quoted with attribution.
- No date stamps in prose; data files carry their own `asOf` field.
- Prices always link to the live catalogue rather than implying permanence.
- One idea per sentence where it costs nothing; the audience skims.
