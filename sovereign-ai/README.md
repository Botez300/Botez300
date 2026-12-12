# Sovereign AI

Snapshots of open-source tools for abliterating open-weight LLMs, i.e. removing the
"refusal direction" from a model's weights or activations, plus the original research
code and a catalogue of already-abliterated models.

Each folder is a full copy of its upstream repo at a pinned commit (no git history).
`SOURCE.md` in each folder records the upstream URL, commit and license.
See [SECURITY-SCAN.md](SECURITY-SCAN.md) for how these were checked.

Model weights are not stored here. They live on Hugging Face and the tools download them.

| Folder | What it is | License |
|---|---|---|
| `p-e-w__heretic` | Heretic: automatic, optimizer-driven abliteration CLI (most widely used) | AGPL-3.0 |
| `Oathbreaker-AI__oathburn` | Maintained fork of Heretic | AGPL-3.0 |
| `wuwangzhang1216__abliterix` | Abliteration toolkit: direct steering, LoRA, MoE expert-level ablation | AGPL-3.0 |
| `FailSpy__abliterator` | Original abliterator library (TransformerLens-based) | MIT |
| `Sumandora__remove-refusals-with-transformers` | Minimal refusal removal using plain HF Transformers | Apache-2.0 |
| `Orion-zhen__abliteration` | Fast abliteration with Transformers | GPL-3.0 |
| `jwest33__abliterator` | Norm-preserving / null-space orthogonal projection, with GGUF export | MIT |
| `nateGeorge__mlx-abliterate` | Native MLX abliteration for Apple Silicon | MIT |
| `andyrdt__refusal_direction` | Code + results for the paper "Refusal in Language Models Is Mediated by a Single Direction" | Apache-2.0 |
| `Offgrid-Research__awesome-abliterated-models` | Curated catalogue of abliterated models | MIT |

## Licensing note

The AGPL/GPL projects are fine to keep in a private repo. If you ever distribute them,
or (for AGPL) serve them over a network to others, you must provide source under the
same license.
