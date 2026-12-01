from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
SITE = Path(__file__).resolve().parents[1] / "site"
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SITE), **kwargs)
    def translate_path(self, path):
        p = Path(super().translate_path(path))
        if not p.exists() and p.with_suffix(".html").is_file():
            return str(p.with_suffix(".html"))
        return str(p)
if __name__ == "__main__":
    print("http://127.0.0.1:8000/")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
