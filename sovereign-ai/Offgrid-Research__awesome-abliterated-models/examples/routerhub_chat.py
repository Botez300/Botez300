"""Send one text request to a hosted model on RouterHub."""

import argparse
import os

from openai import OpenAI


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', default='kimi-k3.1-pro-abliterated')
    parser.add_argument('--prompt', default='Explain GGUF vs safetensors in two sentences.')
    parser.add_argument('--max-tokens', type=int, default=1024)
    args = parser.parse_args()
    if args.max_tokens < 1:
        parser.error('--max-tokens must be positive')

    key = os.environ.get('ROUTERHUB_API_KEY')
    if not key:
        parser.error('Set ROUTERHUB_API_KEY in your environment first.')

    client = OpenAI(api_key=key, base_url='https://routerhub.si/v1', max_retries=0)
    result = client.chat.completions.create(
        model=args.model,
        messages=[{'role': 'user', 'content': args.prompt}],
        max_tokens=args.max_tokens,
    )
    text = result.choices[0].message.content if result.choices else None
    if not text or not text.strip():
        raise SystemExit('The API returned no visible text. No retry was sent.')
    print(text)


if __name__ == '__main__':
    main()
