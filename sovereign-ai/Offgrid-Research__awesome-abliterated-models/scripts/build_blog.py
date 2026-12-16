"""Assemble the public Offgrid Research Notes site for GitHub Pages."""

import argparse
from html import escape
from pathlib import Path
from shutil import copyfile
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'blog'


def absolute_url(value):
    url = urlsplit(value)
    if url.scheme not in ('http', 'https') or not url.netloc or url.query or url.fragment:
        raise argparse.ArgumentTypeError('expected an absolute HTTP(S) URL without a query or fragment')
    return value.rstrip('/')


def build(output, site, repo, branch):
    pages = sorted(SOURCE.rglob('index.html'))
    files = f'{repo}/blob/{quote(branch, safe="")}'
    tokens = {'@@SITE@@': site, '@@REPO@@': repo, '@@FILES@@': files}
    sitemap = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    output.mkdir(parents=True, exist_ok=False)
    for page in pages:
        path = page.relative_to(SOURCE)
        text = page.read_text(encoding='utf-8')
        for token, value in tokens.items():
            text = text.replace(token, escape(value, quote=True))
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf-8', newline='\n')
        slug = '/'.join(path.parts[:-1])
        ET.SubElement(ET.SubElement(sitemap, 'url'), 'loc').text = f'{site}/{slug + "/" if slug else ""}'
    copyfile(SOURCE / 'style.css', output / 'style.css')
    (output / 'assets').mkdir()
    for name in ('offgrid-research-mark.png', 'kimi-vs-deepseek.svg'):
        copyfile(ROOT / 'assets' / name, output / 'assets' / name)
    ET.ElementTree(sitemap).write(output / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    print(f'Built {len(pages)} pages in {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New directory for the built site')
    parser.add_argument('--site', type=absolute_url, required=True, help='Public site URL, including its base path')
    parser.add_argument('--repo', type=absolute_url, required=True, help='GitHub repository URL')
    parser.add_argument('--branch', default='main', help='Branch to use for links to repository files')
    args = parser.parse_args()
    build(args.output, args.site, args.repo, args.branch)
