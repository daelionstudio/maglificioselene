"""Check the running local preview's public routes and HTTP status codes."""
from urllib.request import build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
import sys

BASE = sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:4173'
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs): return None
opener = build_opener(NoRedirect)
def response(path):
    try: result = opener.open(BASE + path)
    except HTTPError as error: result = error
    with result:
        return result.code, result.headers, result.read()
routes=['/','/chisiamo','/servizi','/dalfiloallamaglia','/gallery','/spaccio','/contatti','/privacy','/crediti']
for route in routes:
    status, _, body = response(route)
    assert status==200, (route,status)
    assert b'rel="canonical"' in body, route
for old, destination in [('/index.html','/'),('/index','/'),('/servizi.html','/servizi'),('/servizi/','/servizi'),('/servizi.html?test=1','/servizi?test=1')]:
    status, headers, _ = response(old)
    assert status==301 and headers['Location']==destination, (old,status,headers.get('Location'))
for path in ['/non-esiste','/non-esiste/una-pagina','/mappasito','/mappasito.html','/non-esiste.html','/404']:
    status, _, body = response(path)
    assert status==404 and b'noindex, follow' in body, (path,status)
    assert b'href="/styles.css"' in body, path
for path in ['/styles.css','/script.js','/transition.js','/assets/favicon.svg','/assets/images/maglia.jpg','/assets/images/filato.jpg','/assets/images/capi.jpg','/sitemap.xml','/robots.txt']:
    assert response(path)[0]==200, path
print('OK HTTP: 9 URL canonici 200, redirect 301, errori 404 e risorse pubbliche.')
