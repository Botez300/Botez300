# Security scan: 2026-12-12

Scope: the 10 snapshots in this folder (1,080 files, 82 MB). Result: **nothing malicious found.**

## What was checked

| Check | Result |
|---|---|
| File-type inventory (executables, archives, compiled binaries) | None. Only source, text, JSON/CSV, images, 10 `.pt` tensors and 2 `.parquet` datasets |
| `picklescan` on all `.pt` files | 0 infected, 0 dangerous or suspicious globals |
| Manual pickle opcode review of the `.pt` files | Only `collections.OrderedDict`, `torch.DoubleStorage`, `torch._utils._rebuild_tensor_v2`, i.e. plain tensors |
| `exec`/`eval` of decoded or remote code, `marshal`, long base64 blobs | One hit: `abliterix/scripts/benchmark_qwen35_kernels.py` decodes SHA-256-verified float tensors. It is data, never executed |
| Download-and-run (`curl \| sh`, `iex`, etc.) | None |
| `subprocess` / shell calls | All fixed argv lists: GPU-driver queries (`nvidia-smi`, `rocm-smi`...), `git rev-parse/status`, `llama.cpp` conversion for GGUF export, opening a folder in the file manager |
| Sockets, reverse shells, webhook/Telegram/pastebin exfiltration | None (one local port-probe in a test) |
| Credential, SSH key, browser or wallet access | None in code. `HF_TOKEN` is only sent to `huggingface.co` in deploy scripts |
| Install hooks (`setup.py` cmdclass, pre/post-install) | None |
| Dependency sources | PyPI, `download.pytorch.org`, and one `git+https://github.com/TransformerLensOrg/TransformerLens` (official upstream) |
| Network hosts contacted by code | GitHub, Hugging Face, PyTorch, arXiv, and LLM API providers the user configures themselves (OpenAI, Anthropic, OpenRouter, etc.) as optional judges |
| GitHub Actions workflows | Standard CI/publish. They don't run from a subfolder anyway |

## Notes

- **ClamAV was not run with signatures**: the signature server (`database.clamav.net`) is
  blocked in the environment where the scan ran. Signature AV is of limited value for source code,
  but you can run `freshclam && clamscan -r sovereign-ai/` locally if you want it.
- `andyrdt__refusal_direction/pipeline/runs/**/completions/*.json` and the `harmful` prompt
  datasets contain harmful text on purpose: they are the paper's evaluation prompts and model
  outputs. They are text, not executable code.
- `Offgrid-Research__awesome-abliterated-models/examples/routerhub_chat.py` is an optional
  example that calls a third-party hosted API (`routerhub.si`) with your key. It is not needed
  for anything else.
- A static scan reduces risk but cannot prove code is safe. Run these tools in a venv or
  container, and only download model weights from publishers you trust (prefer `.safetensors`
  over `.bin`/`.pt`).
