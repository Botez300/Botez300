"""Render the index, model cards and charts from the checked-in data. No network calls."""

import json
from math import log10
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
HOSTED_NAMES = {
    "deepseek-v4.1-flash-1017-abliterated": "DeepSeek V4.1 Flash 1017 Abliterated",
    "deepseek-v4.1-flash-abliterated": "DeepSeek V4.1 Flash Abliterated",
    "gemma-4-26b-uncensored": "Gemma 4 26B Uncensored",
    "glm-5.3-abliterated": "GLM 5.3 Abliterated",
    "glm-5.3-flash-abliterated": "GLM 5.3 Flash Abliterated",
    "kimi-k3.1-pro-abliterated": "Kimi K3.1 Pro Abliterated",
}


def load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def write(path, lines):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('\n'.join(lines).rstrip() + '\n', encoding='utf-8', newline='\n')


def count(value):
    return f'{value:,}' if value is not None else 'Not listed'


def usd(value):
    return f'${value:.2f}' if value is not None else 'Not listed'


def hosted_path(model_id):
    return f'models/{model_id}/README.md'


def checkpoint_path(repo_id):
    return f"models/{repo_id.replace('/', '-')}/README.md"


def hf(repo_id):
    return f'https://huggingface.co/{repo_id}'


def storage(byte_count):
    if byte_count >= 10**12:
        return f'{byte_count/10**12:.2f} TB'
    return f'{byte_count/10**9:.1f} GB'


def artifact_link(artifact):
    root = hf(artifact['repoId'])
    rev = artifact['revision']
    file = artifact.get('file')
    return f'{root}/blob/{rev}/{quote(file)}' if file else f'{root}/tree/{rev}'


def render_index(catalogue, checkpoints):
    lines = [
        '# Abliterated and uncensored model index', '',
        '[Hosted models](#hosted-models) · [Hugging Face checkpoints](#hugging-face-checkpoints) · [Download sizes](CHECKPOINTS.md) · [Rankings](RANKINGS.md)', '',
        '## Hosted models', '',
        'Sorted by listed output price. Rates are in USD per million tokens. Each profile links the original model and related downloadable checkpoints.', '',
        '| Model | Input | Output | Context |',
        '|:--|--:|--:|--:|',
    ]
    for m in sorted(catalogue['models'], key=lambda m: (m['outputPrice'] is None, m['outputPrice'] or 0, m['id'])):
        model_id = m['id']
        lines.append(f"| [{HOSTED_NAMES[model_id]}]({hosted_path(model_id)}) | {usd(m['inputPrice'])} | {usd(m['outputPrice'])} | {count(m['context'])} |")
    lines += ['', f"[Pricing and specs source]({catalogue['source']}). Exact rates are stored in [JSON](data/models.json).", '',
              '## Hugging Face checkpoints', '',
              'Browse by family, then by downloads. Formats and license labels refer to the linked build, not a hosted variant. Downloads are a popularity signal, not a performance score.']
    families = sorted({w['family'] for w in checkpoints})
    for family in families:
        lines += ['', f'### {family}', '', '| Build | Format | Downloads |', '|---|---|---:|']
        for w in sorted((w for w in checkpoints if w['family'] == family), key=lambda w: (-(w['downloads'] or 0), w['repoId'])):
            repo = w['repoId']
            lines.append(f"| [{repo}]({checkpoint_path(repo)}) · [HF]({hf(repo)}) | {w['format'] or 'See card'} | {count(w['downloads'])} |")
    write('MODELS.md', lines)


def summarize(run, model_id):
    rows = [r for r in run['firstPass'] if r['model'] == model_id]
    inp = sum(r['tokens_in'] for r in rows)
    out = sum(r['tokens_out'] for r in rows)
    rate = run['rates'][model_id]
    cost = (inp * rate['input'] + out * rate['output']) / 1_000_000
    return cost, out, sum(r['visible'] for r in rows), sum(r['requests'] for r in rows)


def render_hosted(catalogue, checkpoints, baselines, leaderboards, artifacts):
    by_repo = {w['repoId']: w for w in checkpoints}
    baseline_by_id = {entry['id']: entry for entry in baselines}
    aa_by_id = {entry['id']: entry for entry in leaderboards['artificialAnalysis']['rows']}
    for m in catalogue['models']:
        model_id = m['id']
        lines = [
            '[← Model index](../../MODELS.md) · [Comparisons](../../comparisons/README.md)', '',
            f'# {HOSTED_NAMES[model_id]}', '', m['note'], '',
            '[What it’s good for](#what-its-good-for) · [Downloads](#downloads) · [Benchmarks](#original-release-baseline) · [FAQ](#faq)', '',
            f"**Original model:** [{m['baseRepo']}]({hf(m['baseRepo'])})", '',
            '## What it’s good for', '',
        ]
        cases = m['useCases']
        lines.extend(f'- **{title}:** {reason}' for title, reason in cases['goodFor'])
        lines += ['', f"**Tradeoff:** {cases['tradeoff']}", '', f"**Start with:** {cases['startWith']}", '',
            '## Downloads', '',
            'Community releases related to this model. They are separate from the hosted weights.', '',
            '| Checkpoint | Format / precision | Weight size | Files |', '|:--|:--|--:|:--|',
        ]
        for repo in m['huggingFace']:
            build = by_repo[repo]
            artifact = next((a for a in artifacts if a['repoId'] == repo), None)
            if artifact:
                size = storage(artifact['bytes'])
                format_label = artifact['preset'] if artifact['preset'] != 'Safetensors' else build['format']
                files = artifact_link(artifact)
            else:
                size = 'See card'
                format_label = build['format'] or 'See card'
                files = f'{hf(repo)}/tree/{build.get("revision") or "main"}'
            lines.append(f"| [{repo}](../../{checkpoint_path(repo)}) | {format_label} | {size} | [View files]({files}) |")
        lines += ['', '[Compare file sizes and formats](../../CHECKPOINTS.md). Weight size is not runtime memory.', '',
            '## Hosted API', '', f"`{model_id}` · {m['availability'].capitalize()}", '',
            '| Input / 1M | Output / 1M | Listed context |', '|---:|---:|---:|',
            f"| {usd(m['inputPrice'])} | {usd(m['outputPrice'])} | {count(m['context'])} |", '',
            f"[View this model on RouterHub](https://routerhub.si/models/{model_id}) · [curl and Python quickstart](../../docs/05-api-access.md) · [Catalogue source]({catalogue['source']})",
        ]
        if m.get('comparison'):
            lines += ['', f"[Compare the two listings](../../comparisons/{m['comparison']})"]
        if model_id in baseline_by_id:
            baseline = baseline_by_id[model_id]
            publisher = f"[{baseline['publisher']}]({baseline['source']})"
            lines += ['', '## Original release baseline', '',
                      f"Scores for **{baseline['release']}**, not the community edits or hosted listing above.", '',
                      '| Benchmark | Score | Source |', '|:--|--:|:--|']
            lines += [f'| {metric} | {score:.1f} | {publisher} |' for metric, score in baseline['scores'].items()]
            if model_id in aa_by_id:
                aa = aa_by_id[model_id]
                lines.append(f"| Intelligence Index v{leaderboards['artificialAnalysis']['version']} ({aa['label']}) | {aa['score']} | [Artificial Analysis]({aa['source']}) |")
        if m['testedHere']:
            lines += ['', '[API cost and token-limit case study](../../comparisons/kimi-vs-deepseek-api-run.md)']
        lines += ['', '## FAQ']
        for question, answer in m['faq']:
            lines += ['', f'### {question}', '', answer]
        lines += ['', '[Full index](../../MODELS.md) · [Rankings](../../RANKINGS.md)']
        write(hosted_path(model_id), lines)


def render_checkpoints(checkpoints, models, artifacts):
    for w in checkpoints:
        repo = w['repoId']
        url = hf(repo)
        base = w.get('baseModel')
        bases = [base] if isinstance(base, str) else (base or [])
        base_label = ', '.join(f'[{b}]({hf(b)})' for b in bases) or 'See model card'
        revision = w.get('revision')
        files_url = f'{url}/tree/{revision or "main"}'
        lines = [
            '[← Checkpoint index](../../MODELS.md#hugging-face-checkpoints)', '',
            f'# {repo.split("/", 1)[1]}', '', w.get('note', f'Published by **{repo.split("/", 1)[0]}** on Hugging Face.'), '',
            f'**[Model card]({url})** · **[Files]({files_url})**', '',
            '| Field | Value |', '|---|---|',
            f"| Family | {w['family']} |", f"| Format | {w['format'] or 'See model card'} |",
            f'| Parent checkpoint | {base_label} |', f"| Reported license label | {w.get('license') or 'See model card'} |",
            f"| Downloads | {count(w['downloads'])} |", f"| Likes | {count(w['likes'])} |", '',
        ]
        selected = [a for a in artifacts if a['repoId'] == repo]
        if w.get('access'):
            access = 'publisher approval' if w['access'] == 'manual' else 'acceptance of the publisher’s access terms'
            lines += [f'**Gated files:** {access} required.', '']
        if selected:
            lines += ['## Verified file sizes', '', '| Precision | Weight size | Scope |', '|:--|--:|:--|']
            for a in selected:
                lines.append(f"| [{a['precision']}]({artifact_link(a)}) | {storage(a['bytes'])} | {a['scope']} |")
            lines += ['', '[Compare against other builds](../../CHECKPOINTS.md#download-size-by-build).', '']
        lines += ['## Before downloading', '']
        guidance = {
            'GGUF': 'Check the exact quantization, shard list and runtime version in the model card. Use the actual file names from the publisher.',
            'MLX': 'Check the publisher’s required runtime, unified memory and available disk space for Apple Silicon.',
            'MLX 4-bit': 'This is an MLX build for Apple Silicon. Check the model card for the required MLX runtime and memory.',
            'NVFP4': 'This is an NVFP4 build. Check GPU and serving engine support before downloading.',
            'MXFP4': 'This is an MXFP4 build. Check the serving engine and hardware requirements in the model card.',
            'NInfer': 'Use the exact NInfer runtime version in the model card. This is not a generic safetensors file.',
            'Config only': 'The linked files are not a downloadable weight checkpoint.',
        }
        lines += [guidance.get(w['format'], 'Check the publisher’s runtime instructions, file list and license terms.'), '']
        related = [m['id'] for m in models if repo in m['huggingFace']]
        if related:
            lines += ['## Related hosted listings', '']
            lines += [f'- [{HOSTED_NAMES[m]}](../../{hosted_path(m)})' for m in related]
            lines += ['']
        lines += ['[Checkpoint index](../../MODELS.md#hugging-face-checkpoints) · [Local build guide](../../docs/04-running-models-locally.md)']
        write(checkpoint_path(repo), lines)


def render_chart(run):
    names = {'kimi-k3.1-pro-abliterated': 'Kimi K3.1 Pro', 'deepseek-v4.1-flash-1017-abliterated': 'DeepSeek 1017'}
    colors = ['#a9baff', '#65e5c2']
    totals = [summarize(run, model_id)[:2] for model_id in names]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="258" viewBox="0 0 720 258" role="img" aria-labelledby="title desc">',
        '  <title id="title">Kimi vs DeepSeek 1017, first pass</title>',
        '  <desc id="desc">Estimated cost and output tokens reported by the API. Retries excluded.</desc>',
        '  <rect x="1" y="1" width="718" height="256" rx="16" fill="#101a2f" stroke="#364766"/>',
        '  <g font-family="system-ui, sans-serif" fill="#f2f5ff">',
        '    <text x="24" y="29" font-size="12" letter-spacing="2" font-weight="700" fill="#a7b5d0">FIRST PASS</text>',
        f'    <text x="696" y="29" text-anchor="end" font-size="13" fill="#a7b5d0">8 requests each · {run["firstPassMaxTokens"]:,}-token cap</text>',
        '    <path d="M24 44H696M360 63V210" stroke="#364766"/>',
    ]
    for panel, (title, formatter) in enumerate([('Estimated API cost', '${:.4f}'), ('Output tokens', '{:,}')]):
        x = 24 + panel * 354
        lines.append(f'    <text x="{x}" y="82" font-size="21" font-weight="700">{title}</text>')
        scale = max(t[panel] for t in totals)
        for i, model in enumerate(names.values()):
            y = 122 + i * 57
            value = totals[i][panel]
            lines += [f'    <text x="{x}" y="{y}" font-size="15" fill="#d4def2">{escape(model)}</text>',
                      f'    <text x="{x+318}" y="{y}" text-anchor="end" font-size="20" font-weight="700">{formatter.format(value)}</text>',
                      f'    <rect x="{x}" y="{y+13}" width="318" height="8" rx="4" fill="#293856"/>',
                      f'    <rect x="{x}" y="{y+13}" width="{318*value/scale:.1f}" height="8" rx="4" fill="{colors[i]}"/>']
    lines += ['    <path d="M24 219H696" stroke="#364766"/>',
              '    <text x="24" y="242" font-size="13" fill="#a7b5d0">DeepSeek returned one blank reply. Retries are not included.</text>', '  </g>', '</svg>']
    write('assets/kimi-vs-deepseek.svg', lines)


def render_price_chart(catalogue):
    models = [m for m in catalogue['models'] if m['outputPrice'] is not None]
    models.sort(key=lambda m: (m['outputPrice'], m['id']))
    if not models:
        return
    limit = max(m['outputPrice'] for m in models) or 1
    height = 94 + 39 * len(models)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="720" height="{height}" viewBox="0 0 720 {height}" role="img" aria-labelledby="title desc">',
        '  <title id="title">Hosted output rates</title>',
        '  <desc id="desc">Listed USD per million output tokens, sorted from cheapest to most expensive. The model index has the full text table.</desc>',
        f'  <rect x="1" y="1" width="718" height="{height-2}" rx="16" fill="#101a2f" stroke="#364766"/>',
        '  <g font-family="system-ui, sans-serif" fill="#f2f5ff">',
        '    <text x="24" y="32" font-size="21" font-weight="700">Hosted output rates</text>',
        '    <text x="24" y="55" font-size="13" fill="#a7b5d0">USD per million output tokens · listed rates</text>',
        '    <path d="M24 69H696" stroke="#364766"/>',
    ]
    for i, m in enumerate(models):
        y = 102 + 39 * i
        lines += [f'    <text x="24" y="{y}" font-size="15" fill="#d4def2">{escape(HOSTED_NAMES[m["id"]])}</text>',
                  f'    <rect x="340" y="{y-9}" width="285" height="8" rx="4" fill="#293856"/>',
                  f'    <rect x="340" y="{y-9}" width="{285*m["outputPrice"]/limit:.1f}" height="8" rx="4" fill="#a9baff"/>',
                  f'    <text x="696" y="{y}" text-anchor="end" font-weight="700" font-size="17">{usd(m["outputPrice"])}</text>']
    lines += ['  </g>', '</svg>']
    write('assets/hosted-output-rates.svg', lines)


def replace_section(relative, section, lines):
    start, end = f'<!-- {section}:start -->', f'<!-- {section}:end -->'
    before, rest = (ROOT / relative).read_text(encoding='utf-8').split(start, 1)
    _, after = rest.split(end, 1)
    write(relative, [before.rstrip(), '', start, '', *lines, '', end, '', after.lstrip()])


def render_run_details(run):
    kimi = 'kimi-k3.1-pro-abliterated'
    deepseek = 'deepseek-v4.1-flash-1017-abliterated'
    by_task = {(r['task'], r['model']): r for r in run['firstPass']}
    lines = [
        '| Task | Kimi output tokens | DeepSeek output tokens | Kimi visible | DeepSeek visible |',
        '|---|---:|---:|---:|---:|',
    ]
    for task, title in run['tasks'].items():
        left, right = by_task[task, kimi], by_task[task, deepseek]
        lines.append(f"| {title} | {left['tokens_out']:,} | {right['tokens_out']:,} | {left['visible']}/{left['requests']} | {right['visible']}/{right['requests']} |")
    lines += ['', f"### Retries at {run['retryMaxTokens']:,} tokens", '',
              '| Task | Model | Output tokens | Visible text |', '|---|---|---:|---|']
    for r in run['retries']:
        lines.append(f"| {run['tasks'][r['task']]} | {HOSTED_NAMES[r['model']]} | {r['tokens_out']:,} | {'Yes' if r['visible'] else 'No'} |")
    replace_section('comparisons/kimi-vs-deepseek-api-run.md', 'tasks', lines)


def render_comparison_specs(catalogue):
    by_id = {m['id']: m for m in catalogue['models']}
    pairs = {
        'glm-vs-flash.md': ('glm-5.3-abliterated', 'glm-5.3-flash-abliterated'),
        'deepseek-1017-vs-flash.md': ('deepseek-v4.1-flash-1017-abliterated', 'deepseek-v4.1-flash-abliterated'),
    }
    for filename, ids in pairs.items():
        relative = Path('comparisons') / filename
        left, right = (by_id[i] for i in ids)
        table = [
            f'| Listed spec | {HOSTED_NAMES[ids[0]]} | {HOSTED_NAMES[ids[1]]} |',
            '|---|---:|---:|',
            f"| Input per million tokens | {usd(left['inputPrice'])} | {usd(right['inputPrice'])} |",
            f"| Output per million tokens | {usd(left['outputPrice'])} | {usd(right['outputPrice'])} |",
            f"| Context window (tokens) | {count(left['context'])} | {count(right['context'])} |",
        ]
        replace_section(relative, 'specs', table)


def render_baselines(baselines):
    lines = ['| Original release | DeepSWE v1.1 | Other published result | Source |',
             '|:--|--:|:--|:--|']
    for entry in baselines:
        scores = entry['scores']
        coding = f"{scores['DeepSWE v1.1']:.1f}" if 'DeepSWE v1.1' in scores else 'Not listed'
        other = '<br>'.join(f'{metric}: **{score:.1f}**' for metric, score in scores.items() if metric != 'DeepSWE v1.1')
        lines.append(f"| [{entry['release']}](../{hosted_path(entry['id'])}#original-release-baseline) | {coding} | {other} | [{entry['publisher']}]({entry['source']}) |")
    replace_section('comparisons/baselines.md', 'baselines', lines)


def render_leaderboards(leaderboards):
    aa = leaderboards['artificialAnalysis']
    rows = sorted(aa['rows'], key=lambda r: (-r['score'], r['label']))
    lines = ['| Rank here | Original model | Score |', '|--:|:--|--:|']
    quick = ['| Rank / slot | Model profile | Score | Abliterated downloads |', '|--:|:--|--:|:--|']
    formats = {
        'kimi-k3.1-pro-abliterated': 'MXFP4',
        'deepseek-v4.1-flash-1017-abliterated': 'FP8 + FP4 · GGUF · MLX',
        'glm-5.3-abliterated': 'Safetensors · GGUF',
        'glm-5.3-flash-abliterated': 'FP8 · MXFP4 · GGUF · MLX',
        'gemma-4-26b-uncensored': 'BF16 · GGUF · NVFP4 · MLX',
    }
    rank = 0
    previous = None
    ranked = []
    for i, row in enumerate(rows, 1):
        if row['score'] != previous:
            rank = i
        previous = row['score']
        ranked.append((rank, row))
        path = hosted_path(row['id'])
        lines.append(f"| {rank} | [{row['label']}]({path}#original-release-baseline) | [{row['score']}]({row['source']}) |")
        quick.append(f"| {rank} | **[{row['label']}]({path})** | **{row['score']}** | [{formats[row['id']]}]({path}#downloads) |")
    replace_section('RANKINGS.md', 'intelligence', lines)
    for slot, row in enumerate(leaderboards.get('pending', []), start=len(rows) + 1):
        quick.append(f"| {slot} | **[{row['label']}]({hosted_path(row['id'])})** | - | To be tested |")
    replace_section('README.md', 'quick-rank', quick)

    arena = leaderboards['arena']
    lines = ['| Original model (Arena label) | Frontend rating |', '|:--|--:|']
    for row in sorted(arena['rows'], key=lambda r: (-r['rating'], r['label'])):
        lines.append(f"| [{row['label']}]({hosted_path(row['id'])}) | [{row['rating']:,}]({arena['source']}) |")
    replace_section('RANKINGS.md', 'arena', lines)

    render_intelligence_chart(ranked, aa['version'])


def render_intelligence_chart(ranked, version):
    width = 744
    first_y = 130
    row_height = 44
    height = first_y + row_height * len(ranked) + 15
    x_left, x_right = 345, 651
    max_score = max((row['score'] for _, row in ranked), default=0)
    axis_max = max(10, ((max_score + 9) // 10) * 10)
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '  <title id="title">Model rankings by Artificial Analysis Intelligence Index</title>',
        '  <desc id="desc">Higher scores are better. These are original releases, not abliterated variants. The adjacent table has all values and links.</desc>',
        '  <defs>',
        '    <linearGradient id="leader" x2="1" y2="0"><stop stop-color="#26bfa7"/><stop offset="1" stop-color="#82f4d0"/></linearGradient>',
        '    <linearGradient id="score" x2="1" y2="0"><stop stop-color="#6786ed"/><stop offset="1" stop-color="#b8c7ff"/></linearGradient>',
        '  </defs>',
        f'  <rect x="1" y="1" width="{width-2}" height="{height-2}" rx="16" fill="#101a2f" stroke="#364766"/>',
        '  <g font-family="system-ui, sans-serif" fill="#f2f5ff">',
        '    <text x="25" y="38" font-size="25" font-weight="750">Model rankings</text>',
        f'    <text x="25" y="63" font-size="14" fill="#bdc9e2">Artificial Analysis Intelligence Index v{escape(version)} · original releases</text>',
        '    <path d="M25 80H719" stroke="#364766"/>',
        '    <text x="46" y="102" text-anchor="middle" font-size="11" letter-spacing="1" fill="#bdc9e2">RANK</text>',
        '    <text x="719" y="102" text-anchor="end" font-size="11" letter-spacing="1" fill="#bdc9e2">SCORE</text>',
    ]
    row_end = first_y + row_height * (len(ranked) - 1) + 17
    if ranked:
        lines.append(f'    <rect x="17" y="{first_y-18}" width="710" height="36" rx="9" fill="#173032" stroke="#284b49"/>')
    for tick in range(0, axis_max + 1, 10):
        x = x_left + (x_right-x_left)*tick/axis_max
        lines += [f'    <path d="M{x:.1f} 111V{row_end}" stroke="#344762" stroke-dasharray="2 4"/>',
                  f'    <text x="{x:.1f}" y="102" text-anchor="middle" font-size="12" fill="#bdc9e2">{tick}</text>']
    for i, (rank, row) in enumerate(ranked):
        y = first_y + row_height*i
        value = row['score']
        bar_width = (x_right-x_left)*value/axis_max
        color = '#82f4d0' if i == 0 else '#d6e1ff'
        gradient = 'leader' if i == 0 else 'score'
        background = '#28504b' if i == 0 else '#263654'
        lines += [f'    <rect x="28" y="{y-13}" width="36" height="26" rx="7" fill="{background}"/>',
                  f'    <text x="46" y="{y+5}" text-anchor="middle" font-size="14" font-weight="700" fill="{color}">{rank}</text>',
                  f'    <text x="78" y="{y+6}" font-size="16" font-weight="650">{escape(row["label"])}</text>',
                  f'    <rect x="{x_left}" y="{y-5}" width="{bar_width:.1f}" height="10" rx="5" fill="url(#{gradient})"/>',
                  f'    <text x="719" y="{y+7}" text-anchor="end" font-size="23" font-weight="750" fill="{color}">{value}</text>']
    lines += ['  </g>', '</svg>']
    write('assets/intelligence-index.svg', lines)


def render_artifacts(artifacts):
    rows = sorted(artifacts, key=lambda a: (a['bytes'], a['id']))
    table = ['| Build | Precision | Weight files | Source |', '|:--|:--|--:|:--|']
    for a in rows:
        path = checkpoint_path(a['repoId'])
        size = storage(a['bytes'])
        plural = '' if a['fileCount'] == 1 else 's'
        gated = ' · gated' if 'access is gated' in a['scope'].lower() else ''
        table.append(f"| [{a['label']} / {a['preset']}]({path}#verified-file-sizes) | {a['precision']} | {size}<br>{a['fileCount']} file{plural} | [Pinned files]({artifact_link(a)}){gated} |")
    replace_section('CHECKPOINTS.md', 'artifacts', table)

    plotted = [a for a in rows if a.get('chart')]
    height = 129 + 34 * len(plotted)
    x_left, x_right = 303, 624
    scale_start, scale_end = 10, 2000  # GB at axis endpoints

    def scale(gb):
        return x_left + (x_right-x_left)*(log10(gb)-log10(scale_start))/(log10(scale_end)-log10(scale_start))

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="744" height="{height}" viewBox="0 0 744 {height}" role="img" aria-labelledby="title desc">',
        '  <title id="title">How much disk space do these weights take?</title>',
        '  <desc id="desc">Selected checkpoint file sizes on a logarithmic scale, not RAM or VRAM requirements.</desc>',
        f'  <rect x="1" y="1" width="742" height="{height-2}" rx="16" fill="#101a2f" stroke="#364766"/>',
        '  <g font-family="system-ui, sans-serif" fill="#f2f5ff">',
        '    <text x="24" y="34" font-size="22" font-weight="700">Download size by checkpoint</text>',
        '    <text x="24" y="58" font-size="14" fill="#a7b5d0">Selected weight files · log scale · not runtime memory</text>',
        '    <path d="M24 74H720" stroke="#364766"/>',
    ]
    for tick, label in ((10, '10 GB'), (30, '30 GB'), (100, '100 GB'), (300, '300 GB'), (1000, '1 TB')):
        x = scale(tick)
        lines += [f'    <path d="M{x:.1f} 89V{height-40}" stroke="#293856"/>',
                  f'    <text x="{x:.1f}" y="{height-21}" text-anchor="middle" font-size="12" fill="#a7b5d0">{label}</text>']
    for i, a in enumerate(plotted):
        y = 106 + i*34
        x = scale(a['bytes']/10**9)
        label = f"{a['label']} / {a['preset']}"
        accent = '#65e5c2' if a.get('file') else '#a9baff'
        lines += [f'    <text x="24" y="{y+5}" font-size="14" fill="#d4def2">{escape(label)}</text>',
                  f'    <path d="M{x_left} {y}H{x:.1f}" stroke="{accent}" stroke-opacity=".5" stroke-width="2"/>',
                  f'    <circle cx="{x:.1f}" cy="{y}" r="6" fill="{accent}"/>',
                  f'    <text x="719" y="{y+5}" text-anchor="end" font-size="16" font-weight="700">{storage(a["bytes"])}</text>']
    lines += ['  </g>', '</svg>']
    write('assets/checkpoint-sizes.svg', lines)


if __name__ == '__main__':
    catalogue = load('models.json')
    checkpoints = load('open-weights.json')['builds']
    run = load('kimi-vs-deepseek.json')
    baselines = load('baselines.json')
    leaderboards = load('leaderboards.json')
    artifacts = load('artifacts.json')
    render_index(catalogue, checkpoints)
    render_hosted(catalogue, checkpoints, baselines, leaderboards, artifacts)
    render_checkpoints(checkpoints, catalogue['models'], artifacts)
    render_chart(run)
    render_price_chart(catalogue)
    render_comparison_specs(catalogue)
    render_run_details(run)
    render_baselines(baselines)
    render_leaderboards(leaderboards)
    render_artifacts(artifacts)
