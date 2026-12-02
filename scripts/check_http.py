"""Check GitHub Pages-style routes and resolve resources under a repository prefix."""
from urllib.request import build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlsplit, urljoin
from html.parser import HTMLParser
from pathlib import Path
import sys
import json

ROOT=Path(__file__).resolve().parents[1]
CONFIG=json.loads((ROOT/'site.config.json').read_text())
PREFIX=urlsplit(CONFIG['targets'][CONFIG['sourceTarget']]['url']).path
BASE=(sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:4173'+PREFIX).rstrip('/')+'/'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs): return None
class Links(HTMLParser):
    def __init__(self,body):
        super().__init__();self.refs=[];self.feed(body.decode())
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        for key in ['href','src','data-image']:
            if key in a:self.refs.append(a[key])
opener=build_opener(NoRedirect)
def response(url):
    try: result=opener.open(url)
    except HTTPError as error: result=error
    with result:return result.code,result.headers,result.read()
checked=set()
for route in ['','chisiamo','servizi','dalfiloallamaglia','gallery','spaccio','contatti','privacy','crediti']:
    page_url=BASE+route
    status,headers,body=response(page_url)
    assert status==200,(page_url,status)
    assert b'rel="canonical"' in body,page_url
    for ref in Links(body).refs:
        url=urljoin(page_url,ref)
        if urlsplit(url).netloc!=urlsplit(BASE).netloc:continue
        assert urlsplit(url).path.startswith(urlsplit(BASE).path),('Esce dal progetto',page_url,ref)
        if url in checked or urlsplit(url).fragment:continue
        status,headers,_=response(url)
        assert status==200,(page_url,ref,status)
        if urlsplit(url).path.endswith('.css'):assert 'text/css' in headers['Content-Type']
        checked.add(url)
for path in ['non-esiste','non-esiste/una-pagina','mappasito','mappasito.html','non-esiste.html']:
    page_url=BASE+path
    status,_,body=response(page_url)
    assert status==404 and b'noindex, follow' in body,(path,status)
    for ref in Links(body).refs:
        url=urljoin(page_url,ref)
        if urlsplit(url).netloc!=urlsplit(BASE).netloc or urlsplit(url).fragment:continue
        assert urlsplit(url).path.startswith(urlsplit(BASE).path),(path,ref)
        assert response(url)[0]==200,(path,ref)
assert response(BASE+'styles.css')[0]==200
assert response(BASE+'assets/images/maglia.jpg')[0]==200
print(f'OK HTTP: 9 pagine, {len(checked)} link/risorse nel sottopercorso e 404 con navigazione funzionante.')
