"""Loopback-only preview. No build step or reloading script in the upload."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import os
import secrets

root = Path(__file__).resolve().parent / "phronema"
os.chdir(root)

def version():
    return str(max(p.stat().st_mtime_ns for p in root.rglob('*')))

class Preview(SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(404)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        name = urlsplit(self.path).path
        file = Path(self.translate_path(name))
        if name == '/uptime.json':
            cache = root.parent / 'uptime.json'
            content = cache.read_bytes() if cache.is_file() else b'{}'
            mime = "application/json"
        elif name == '/__version':
            content = version().encode()
            mime = "text/plain"
        elif name.endswith(('/', '.html')) and (file / 'index.html' if file.is_dir() else file).is_file():
            if file.is_dir():
                file /= 'index.html'
            nonce = secrets.token_urlsafe(18)
            script = """<script nonce="%s">
            setInterval(async () => {
              try {
                const response = await fetch('/__version');
                if (response.ok && await response.text() !== '%s') location.reload();
              } catch {}
            }, 1200);
            </script>""" % (nonce, version())
            # Permit only this response's refresh script and loopback polling.
            preview = file.read_text().replace(
                "script-src ",
                f"script-src 'nonce-{nonce}' ",
            )
            content = preview.replace('</body>', script + '</body>').encode()
            mime = "text/html; charset=utf-8"
        else:
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_request(self, code='-', size='-'):
        if code != 200:
            super().log_request(code, size)

ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('PORT', '8787'))), Preview).serve_forever()
