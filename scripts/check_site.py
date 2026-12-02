"""Validate links, clean canonical URLs, sitemap, metadata and structured data."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import argparse
import xml.etree.ElementTree as ET

PROJECT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((PROJECT/'site.config.json').read_text())
parser = argparse.ArgumentParser()
parser.add_argument('--directory', type=Path, default=PROJECT)
parser.add_argument('--target', choices=CONFIG['targets'], default=CONFIG['sourceTarget'])
parser.add_argument('--site-url')
args = parser.parse_args()
ROOT = args.directory.resolve()
BASE = args.site_url or CONFIG['targets'][args.target]['url']
if not BASE.endswith('/'): BASE += '/'
PREFIX = urlsplit(BASE).path
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.refs = path, set(), []
        self.errors, self.meta, self.canonicals, self.schemas = [], {}, [], []
        self.h1, self.title, self.in_title = 0, '', False
        self.structured, self.json_text = False, ''
        self.feed(path.read_text())
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids: self.errors.append('ID duplicato: ' + a['id'])
            self.ids.add(a['id'])
        if tag == 'h1': self.h1 += 1
        if tag == 'title': self.in_title = True
        if tag == 'meta':
            key = a.get('name', a.get('property'))
            if key:
                if key in self.meta: self.errors.append('Metadato duplicato: ' + key)
                self.meta[key] = a.get('content', '')
        if tag == 'link' and a.get('rel') == 'canonical': self.canonicals.append(a['href'])
        for key in ('href', 'src', 'data-image'):
            if key in a: self.refs.append(a[key])
        if tag == 'img' and 'alt' not in a: self.errors.append('Immagine senza alt')
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.structured, self.json_text = True, ''
    def handle_data(self, data):
        if self.structured: self.json_text += data
        if self.in_title: self.title += data
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
        if tag == 'script' and self.structured:
            try: self.schemas.append(json.loads(self.json_text))
            except ValueError: self.errors.append('JSON-LD non valido')
            self.structured = False

def local_target(path, ref):
    parsed = urlsplit(ref)
    if parsed.path.startswith('/'):
        if not parsed.path.startswith(PREFIX):
            raise ValueError('Percorso fuori dal progetto GitHub Pages: ' + ref)
        target = ROOT / unquote(parsed.path[len(PREFIX):])
    else:
        target = path.parent / unquote(parsed.path or path.name)
    if target.is_dir(): target /= 'index.html'
    elif not target.exists() and not target.suffix: target = target.with_suffix('.html')
    return target.resolve(), parsed.fragment

pages = {p.resolve(): Page(p) for p in ROOT.glob('*.html')}
errors, titles = [], set()
for path, page in pages.items():
    for ref in page.refs:
        url = urlsplit(ref)
        if url.scheme or url.netloc: continue
        try: target, fragment = local_target(path, ref)
        except ValueError as error:
            page.errors.append(str(error))
            continue
        if not target.exists(): page.errors.append('Risorsa mancante: ' + ref)
        elif fragment and target in pages and unquote(fragment) not in pages[target].ids:
            page.errors.append('Ancora mancante: ' + ref)
    if page.h1 != 1: page.errors.append('Atteso un solo h1')
    if not page.title or page.title in titles: page.errors.append('Titolo mancante o duplicato')
    titles.add(page.title)
    for key in ['description','robots','og:title','og:description','og:url','og:site_name','og:image','og:image:alt','twitter:card','twitter:title','twitter:description','twitter:image']:
        if not page.meta.get(key): page.errors.append('Metadato mancante: ' + key)
    if page.meta.get('og:title') != page.title: page.errors.append('Titolo Open Graph incoerente')
    if page.meta.get('twitter:title') != page.title: page.errors.append('Titolo social incoerente')
    if path.name == '404.html':
        if 'noindex' not in page.meta.get('robots',''): page.errors.append('404 indicizzabile')
        if page.canonicals: page.errors.append('404 con canonical')
    else:
        canonical = BASE + ('' if path.name == 'index.html' else path.stem)
        if page.canonicals != [canonical]: page.errors.append('Canonical incoerente o duplicato')
        if page.meta.get('og:url') != canonical: page.errors.append('URL Open Graph incoerente')
        if len(page.schemas) != 1 or not page.schemas[0].get('@graph'): page.errors.append('Grafo strutturato mancante')
    errors.extend(f'{path.name}: {error}' for error in page.errors)

namespace = {'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
urls = [e.text for e in ET.parse(ROOT/'sitemap.xml').findall('s:url/s:loc', namespace)]
expected = {p.canonicals[0] for p in pages.values() if p.canonicals and 'noindex' not in p.meta['robots']}
if len(urls) != len(set(urls)) or set(urls) != expected: errors.append('Sitemap incoerente con le pagine indicizzabili')
if any('.html' in u for u in urls): errors.append('Estensioni HTML nella sitemap')
if (ROOT/'mappasito.html').exists(): errors.append('Mappa HTML obsoleta ancora presente')
if errors: raise SystemExit('\n'.join(errors))
if args.target == 'github' and not (ROOT/'.nojekyll').exists(): raise SystemExit('Manca .nojekyll per GitHub Pages')
if 'Sitemap: ' + BASE + 'sitemap.xml' not in (ROOT/'robots.txt').read_text(): raise SystemExit('robots.txt non coerente con il dominio')
print(f'OK [{args.target}]: {len(pages)} pagine, percorsi, metadati, canonical, sitemap e JSON-LD.')
