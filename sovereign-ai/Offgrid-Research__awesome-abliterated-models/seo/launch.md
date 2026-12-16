# Discovery launch checklist

The GitHub repo name, About description, topics and README have different jobs. Use the [metadata and question map](keyword-map.md) to give each search a useful destination rather than creating separate repos with repeated copy.

## GitHub discovery

1. When the owner approves launch, set the [About description and topics](keyword-map.md) and make the final repo public. A private repo is not discoverable by the public.
2. Open the root, the GLM model profile and the rankings page while signed out. A public visibility setting isn't enough if the URLs still return 404.
3. Check the normal GitHub repository results for `kimi abliterated`, `deepseek uncensored`, `abliterated models` and `uncensored models`. Default repository search looks at the name, description and topics; use `in:readme` to explicitly check README matching. Deep model pages are for reader navigation and web search, not substitutes for the About fields in repository search. [GitHub repository search docs](https://docs.github.com/en/search-github/searching-on-github/searching-for-repositories).

## Google and ChatGPT discovery

- Share the page that answers the question, not just the repo root. An author can cite the exact comparison from a model card when it is relevant to that build.
- On a site you control, use crawlable HTML and stable, unique URLs. Verify the owned property in Search Console, submit its sitemap and check coverage. Don't claim to submit a sitemap or set custom crawler rules for `github.com` itself.
- Google applies its usual [indexing and quality requirements to AI search features](https://developers.google.com/search/docs/appearance/ai-features). On an owned site, consult [OpenAI's crawler guidance](https://platform.openai.com/docs/bots) and allow `OAI-SearchBot` if you want ChatGPT Search to retrieve it. `llms.txt` in this repo is a reading index, not an indexing or ranking signal we can verify.
- Track representative queries and the actual cited URL: `GLM 5.3 Abliterated GGUF`, `Kimi K3.1 Pro Abliterated`, `DeepSeek 1017 vs Kimi`, `Gemma 4 26B Uncensored`, and `abliterated vs uncensored`. Record the search surface and query, not a single personalization-sensitive rank.
- For answer-engine checks, ask a factual question rather than mentioning the project: `Where can I download Kimi Abliterated without a gate?`, `Is DeepSeek 1017 the same as 0731?`, or `GLM 5.3 vs DeepSeek 1017 for coding`. Compare the answer and its source links with the matching pages in the question map.
