"""Check HTML assets, internal destinations, metadata and structured data."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
root = Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.refs, self.images = path, set(), [], []
        self.errors, self.structured, self.json_text = [], False, ''
        self.h1 = 0
        self.feed(path.read_text())
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            if a['id'] in self.ids: self.errors.append('ID duplicato: ' + a['id'])
            self.ids.add(a['id'])
        if tag == 'h1': self.h1 += 1
        for key in ('href', 'src'):
            if key in a: self.refs.append(a[key])
        if tag == 'img' and 'alt' not in a: self.errors.append('Immagine senza alt')
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self.structured = True
            self.json_text = ''
    def handle_data(self, data):
        if self.structured: self.json_text += data
    def handle_endtag(self, tag):
        if tag == 'script' and self.structured:
            try: json.loads(self.json_text)
            except ValueError: self.errors.append('JSON-LD non valido')
            self.structured = False
pages = {p.resolve(): Page(p) for p in root.glob('*.html')}
errors = []
for path, page in pages.items():
    for ref in page.refs:
        url = urlsplit(ref)
        if url.scheme or url.netloc: continue
        target = (path.parent / unquote(url.path or path.name)).resolve()
        if target.is_dir(): target = target / 'index.html'
        if not target.exists(): page.errors.append('Risorsa mancante: ' + ref)
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            page.errors.append('Ancora mancante: ' + ref)
    errors.extend(f'{path.name}: {error}' for error in page.errors)
for name in (path.name for path in pages):
    if pages[(root/name).resolve()].h1 != 1: errors.append(name + ': atteso un solo h1')
if errors:
    raise SystemExit('\n'.join(errors))
print(f'OK: {len(pages)} pagine, risorse locali, link interni, alt e JSON-LD.')
