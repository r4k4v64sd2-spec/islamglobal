from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
SITE = Path(__file__).resolve().parents[1] / "site"
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)
    # This is the local CI server, not the production HTTP implementation.
    # Force full responses so repeated browser assertions inspect actual content.
    def send_head(self):
        for name in ("If-Modified-Since", "If-None-Match"):
            if name in self.headers:
                del self.headers[name]
        return super().send_head()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def translate_path(self, path):
        p = Path(super().translate_path(path))
        if not p.exists() and p.with_suffix(".html").is_file():
            return str(p.with_suffix(".html"))
        return str(p)
if __name__ == "__main__":
    print("http://127.0.0.1:8000/")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
