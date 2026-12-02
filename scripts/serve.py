"""Preview GitHub Pages sources or a Cloudflare static build at its configured path."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, unquote
import argparse
import json
import os

PROJECT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((PROJECT / 'site.config.json').read_text())
ROOT = PROJECT
TARGET = CONFIG['sourceTarget']
PREFIX = urlsplit(CONFIG['targets'][TARGET]['url']).path

class SiteHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.route(): super().do_GET()
    def do_HEAD(self):
        if self.route(): super().do_HEAD()
    def route(self):
        url = urlsplit(self.path)
        path = unquote(url.path)
        query = ('?' + url.query) if url.query else ''
        if PREFIX != '/' and path in ['/', PREFIX.rstrip('/')]:
            self.send_response(302)
            self.send_header('Location', PREFIX + query)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return False
        if not path.startswith(PREFIX):
            self.send_error(404)
            return False
        target = (ROOT / path[len(PREFIX):]).resolve()
        if not target.is_relative_to(ROOT):
            self.send_error(404)
            return False
        if TARGET == 'cloudflare' and path.endswith('.html') and target.is_file():
            clean = url.path[:-5]
            if clean.endswith('/index'): clean = clean[:-5]
            self.send_response(308)
            self.send_header('Location', clean + query)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return False
        # Both hosting targets serve flat HTML files at their extensionless paths.
        if not target.exists() and not target.suffix and target.with_suffix('.html').is_file():
            self.path = url.path + '.html' + query
        return True
    def translate_path(self, path):
        path = unquote(urlsplit(path).path)
        return str((ROOT / path[len(PREFIX):]).resolve())
    def list_directory(self, path):
        self.send_error(404)
        return None
    def send_error(self, code, message=None, explain=None):
        if code != 404: return super().send_error(code, message, explain)
        content = (ROOT / '404.html').read_bytes()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        if self.command != 'HEAD': self.wfile.write(content)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=4173)
    parser.add_argument('--target', choices=CONFIG['targets'], default=CONFIG['sourceTarget'])
    parser.add_argument('--directory', type=Path, default=PROJECT)
    parser.add_argument('--site-url')
    args = parser.parse_args()
    TARGET = args.target
    ROOT = args.directory.resolve()
    PREFIX = urlsplit(args.site_url or CONFIG['targets'][TARGET]['url']).path
    if not PREFIX.endswith('/'): PREFIX += '/'
    if not (ROOT/'index.html').is_file(): parser.error('Output mancante: eseguire prima la build.')
    os.chdir(ROOT)
    server = ThreadingHTTPServer(('127.0.0.1', args.port), SiteHandler)
    print(f'Anteprima {TARGET}: http://127.0.0.1:{args.port}{PREFIX}', flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: server.server_close()
