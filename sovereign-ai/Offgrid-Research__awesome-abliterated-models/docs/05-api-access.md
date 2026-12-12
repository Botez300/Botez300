# Hosted API: run a model on RouterHub

All six entries in the [hosted model index](../MODELS.md#hosted-models) are listed in the [RouterHub catalogue](https://routerhub.si/models). The endpoint for those IDs is OpenAI-compatible Chat Completions at `https://routerhub.si/v1/chat/completions`. Check live pricing and access first, especially for preview models. The hosted IDs are separate from the Hugging Face downloads.

## Chat completions

```bash
curl -sS --fail-with-body https://routerhub.si/v1/chat/completions \
  -H "Authorization: Bearer $ROUTERHUB_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "kimi-k3.1-pro-abliterated",
    "messages": [{"role": "user", "content": "Explain GGUF vs safetensors in two sentences."}],
    "max_tokens": 1024
  }'
```

Set `ROUTERHUB_API_KEY` in your shell environment first. The curl example uses Bash-style syntax. On Windows you can use the Python example below with the same environment variable.

## Python

From the repository root, install the OpenAI SDK and run [the example](../examples/routerhub_chat.py). It makes one request without automatic retries.

```text
python -m pip install openai
python examples/routerhub_chat.py --model kimi-k3.1-pro-abliterated
```

## Practical notes

- **Check for empty replies.** One request in the [API case study](../comparisons/kimi-vs-deepseek-api-run.md) used the full 1,500-token cap without visible text. A retry at 3,500 returned text.
- **Check protocol support.** These six listings advertise Chat Completions. Don't send them to `/v1/messages` or `/v1/responses` unless the catalogue lists that protocol for the exact model ID.
- **Use the API usage fields** for token counts and the current listed rates for a cost estimate.
- **Live rates:** [routerhub.si/models.json](https://routerhub.si/models.json). The catalogue is authoritative; this repository's table is a refreshed snapshot.
- **Agent setup and quickstart docs:** [agent-setup.md](https://routerhub.si/agent-setup.md) and [quickstart.md](https://routerhub.si/quickstart.md).
