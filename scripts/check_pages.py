"""Serve only inventoried static files under a real project subpath."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlsplit, unquote
import hashlib
import json
import mimetypes
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'dist/pages'
PREFIX = '/chengdu-online/'
OUT = ROOT / 'checks/pages'


def check():
    manifest = json.loads((ROOT/'dist/pages-files.json').read_bytes())
    for key, digest in manifest.items():
        path = SITE / key
        if path.resolve() != path or not path.is_relative_to(SITE) or not path.is_file():
            raise ValueError(key)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('Content changed ' + key)
    return manifest


def main(script, *args):
    files = check()

    class Static(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def do_GET(self):
            path = unquote(urlsplit(self.path).path)
            name = path.removeprefix(PREFIX) or 'index.html'
            if not path.startswith(PREFIX) or name not in files:
                self.send_error(404)
                return
            f = SITE / name
            mime = {'.js':'application/javascript', '.woff2':'font/woff2', '.wasm':'application/wasm'}
            self.send_response(200)
            self.send_header('Content-Type', mime.get(f.suffix) or mimetypes.guess_type(name)[0] or 'application/octet-stream')
            self.send_header('Content-Length', str(f.stat().st_size))
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            try:
                self.wfile.write(f.read_bytes())
            except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                pass

    runner = (ROOT / 'scripts' / script).resolve(strict=True)
    if runner.parent != ROOT/'scripts' or runner.suffix != '.mjs':
        raise ValueError(script)
    OUT.mkdir(exist_ok=True, parents=True)
    with ThreadingHTTPServer(('127.0.0.1', 0), Static) as http:
        root = 'http://127.0.0.1:' + str(http.server_port) + PREFIX
        Thread(target=http.serve_forever, daemon=True).start()
        try:
            env = {**os.environ, 'VIEWER':root + 'play.html', 'COVER':root, 'OUT':str(OUT), 'ARCADE':'1'}
            return subprocess.run(['node',str(runner),*args], cwd=ROOT, env=env, timeout=530).returncode
        finally:
            http.shutdown()


if __name__ == '__main__':
    sys.exit(main(*(sys.argv[1:] or ['cover-check.mjs'])))
