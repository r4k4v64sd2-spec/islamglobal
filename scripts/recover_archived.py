"""Recover public archived assets into a quarantine directory, not the live site."""
import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import re
import urllib.request
import urllib.parse
from html.parser import HTMLParser

ORIGIN = "https://fda7e1fb.islamglobal.pages.dev"
LANGS = "am ar bn de es fa fil fr ha hi id it ja ko ms nl pa pl pt ru so sw ta te th uk ur uz vi zh-Hans zh-Hant".split()
ASSETS = {"brand.webp": "image/webp", "icon-192.png": "image/png",
          "curriculum-legacy": "text/html", "friday.js": "javascript",
          "install.js": "javascript", "research.js": "javascript",
          "manifest.webmanifest": "json", "site-release.json": "json",
          "status.json": "json"}
LIMIT = 4 * 1024 * 1024

class ArchiveRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Only the observed legacy curriculum redirect is allowed.
        expected = ORIGIN + "/curriculum-legacy"
        target = urllib.parse.urlsplit(newurl)
        if req.full_url != expected or target.scheme != "https" or target.netloc != "a4ede886.islamglobal.pages.dev" or target.path not in ("", "/") or target.query or target.fragment not in ("", "curriculum"):
            raise ValueError("Unexpected redirect")
        return super().redirect_request(req, fp, code, msg, headers, urllib.parse.urlunsplit((target.scheme, target.netloc, "/", "", "")))

class Guide(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.title = False
        self.noindex = False
        self.active = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self.title = True
        if tag == "meta" and a.get("name") == "robots":
            self.noindex = "noindex" in a.get("content", "").lower()
        if tag in {"script", "iframe", "object", "embed", "form"} or any(k.startswith("on") or str(v).lower().lstrip().startswith("javascript:") for k,v in attrs):
            self.active = True

def recover(item, out):
    path, mime = item
    row = {"path": path, "source": ORIGIN + "/" + path, "recovered": False}
    try:
        req = urllib.request.Request(row["source"], headers={"User-Agent":"IslamGlobalArchiveRecovery/1.0"})
        with urllib.request.build_opener(ArchiveRedirect()).open(req, timeout=15) as r:
            if r.status != 200:
                raise ValueError("Unexpected status")
            row["final_url"] = r.geturl()
            ctype = r.headers.get("Content-Type", "").lower()
            if mime not in ctype:
                raise ValueError("Unexpected content type: " + ctype)
            raw = r.read(LIMIT + 1)
        if not raw or len(raw) > LIMIT:
            raise ValueError("Empty or oversized asset")
        target = path
        if path.startswith("lang/"):
            p = Guide()
            p.feed(raw.decode("utf-8"))
            if p.lang != path.split("/")[-1] or not p.title or not p.noindex or p.active:
                raise ValueError("Guide validation failed")
            target += ".html"
        elif mime == "text/html":
            decoded = raw.decode("utf-8")
            if path == "curriculum-legacy" and not (re.search(r"""id=['"]curriculum['"]""", decoded, re.I) and re.search(r"<title[^>]*>[^<]*ISLAMGLOBAL", decoded, re.I)):
                raise ValueError("Archived curriculum identity not verified")
            target += ".html"
        elif mime == "json":
            json.loads(raw)
        elif mime == "image/png" and not raw.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Invalid PNG signature")
        elif mime == "image/webp" and not (raw[:4] == b"RIFF" and raw[8:12] == b"WEBP"):
            raise ValueError("Invalid WebP signature")
        elif mime == "javascript":
            raw.decode("utf-8")
        f = out / target
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(raw)
        row.update(recovered=True, bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), content_type=ctype, file=target)
    except Exception as e:
        row["error"] = str(e)[:300]
    return row

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="recovery-quarantine")
    a = p.parse_args()
    out = pathlib.Path(a.out).resolve()
    site = (pathlib.Path(__file__).resolve().parents[1] / "site").resolve()
    if out == site or site in out.parents or out in site.parents:
        raise SystemExit("Output must be isolated from the publication directory")
    out.mkdir(parents=True, exist_ok=True)
    items = [("lang/" + l, "text/html") for l in LANGS] + list(ASSETS.items())
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda item: recover(item, out), items))
    report = {"origin": ORIGIN, "requested": len(items), "recovered": sum(r["recovered"] for r in rows), "production_ready": False, "review_required": True, "files": rows}
    (out / "manifest.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["recovered"] == report["requested"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
