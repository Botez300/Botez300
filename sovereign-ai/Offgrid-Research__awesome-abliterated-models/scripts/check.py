"""Check source records, chart XML and internal Markdown links without network access."""

import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r'\]\(([^\s)]+)\)|(?:href|src)="([^"]+)"')
HEADING = re.compile(r'^#{1,6}\s+(.+)$', re.M)


def load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def ids(rows, key):
    values = {row[key] for row in rows}
    assert len(values) == len(rows), f'Duplicate {key}'
    return values


def check_catalogue():
    models = load('models.json')['models']
    weights = load('open-weights.json')['builds']
    model_ids = ids(models, 'id')
    weight_ids = ids(weights, 'repoId')
    baselines = load('baselines.json')
    assert ids(baselines, 'id') == model_ids, 'Each hosted profile needs its own release baseline'
    assert all(set(m['huggingFace']) <= weight_ids for m in models), 'Unknown checkpoint in hosted profiles'
    assert all(m['useCases']['goodFor'] and m['useCases']['tradeoff'] and m['useCases']['startWith'] for m in models), 'Incomplete model use-case guide'
    standings = load('leaderboards.json')
    aa = standings['artificialAnalysis']['rows']
    arena = standings['arena']['rows']
    assert ids(aa, 'id') <= model_ids and ids(arena, 'id') <= model_ids, 'Unknown leaderboard model'
    pending = standings.get('pending', [])
    assert ids(pending, 'id').isdisjoint(ids(aa, 'id')), 'Pending models must not also be ranked'
    assert all(row['score'] is None for row in pending), 'Pending scores must be blank'
    assert all(0 <= row['score'] <= 100 for row in aa), 'Intelligence score out of chart range'
    assert all(urlsplit(row['source']).scheme == 'https' for row in baselines + aa), 'Missing HTTPS source'
    artifacts = load('artifacts.json')
    ids(artifacts, 'id')
    assert all(a['repoId'] in weight_ids for a in artifacts), 'Unknown file package repository'
    assert all(re.fullmatch(r'[0-9a-f]{40}', a['revision']) for a in artifacts), 'File size requires a pinned revision'
    assert all(a['bytes'] > 0 and a['fileCount'] > 0 and a['scope'] for a in artifacts), 'Invalid file size record'
    return len(models), len(weights)


def check_links():
    paths = [*ROOT.glob('*.md'), ROOT / 'llms.txt']
    for folder in ('docs', 'models', 'families', 'comparisons', 'seo'):
        paths.extend((ROOT / folder).rglob('*.md'))
    checked = 0
    for path in paths:
        text = path.read_text(encoding='utf-8')
        for md, html in LINK.findall(text):
            link = urlsplit(md or html)
            if link.scheme or link.netloc:
                continue
            target = path.parent / unquote(link.path) if link.path else path
            assert target.exists(), f'{path.relative_to(ROOT)}: missing {target}'
            if link.fragment and target.suffix.lower() == '.md':
                headings = HEADING.findall(target.read_text(encoding='utf-8'))
                anchors = {re.sub(r'[^\w -]', '', title.lower()).replace(' ', '-') for title in headings}
                assert unquote(link.fragment) in anchors, f'{path.relative_to(ROOT)}: missing #{link.fragment} in {target.name}'
            checked += 1
    return checked


if __name__ == '__main__':
    model_count, checkpoint_count = check_catalogue()
    for image in (ROOT / 'assets').rglob('*.svg'):
        ElementTree.parse(image)
    print(f'Checked {model_count} hosted profiles, {checkpoint_count} checkpoints, {check_links()} internal links and all SVG files.')
