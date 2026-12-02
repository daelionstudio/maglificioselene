"""Local preview with the same clean URLs and error page as the Apache config."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, unquote
import argparse
import os

ROOT = Path(__file__).resolve().parents[1]
class SiteHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.route():
            super().do_GET()
    def do_HEAD(self):
        if self.route():
            super().do_HEAD()
    def route(self):
        url = urlsplit(self.path)
        path = unquote(url.path)
        target = (ROOT / path.lstrip('/')).resolve()
        if not target.is_relative_to(ROOT):
            self.send_error(404)
            return False
        query = ('?' + url.query) if url.query else ''
        if path in ['/index', '/index.html']:
            return self.redirect('/' + query)
        if path.endswith('.html') and target.is_file():
            return self.redirect(url.path[:-5] + query)
        if path != '/' and path.endswith('/') and not target.is_dir():
            return self.redirect(url.path.rstrip('/') + query)
        if path == '/404':
            self.send_error(404)
            return False
        if path != '/' and not target.exists() and target.with_suffix('.html').is_file():
            self.path = url.path + '.html' + query
        return True
    def redirect(self, url):
        self.send_response(301)
        self.send_header('Location', url)
        self.send_header('Content-Length', '0')
        self.end_headers()
        return False
    def send_error(self, code, message=None, explain=None):
        if code != 404:
            return super().send_error(code, message, explain)
        content = (ROOT / '404.html').read_bytes()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        if self.command != 'HEAD': self.wfile.write(content)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=4173)
    args = parser.parse_args()
    os.chdir(ROOT)
    server = ThreadingHTTPServer(('127.0.0.1', args.port), SiteHandler)
    print(f'Anteprima: http://127.0.0.1:{args.port}/', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
