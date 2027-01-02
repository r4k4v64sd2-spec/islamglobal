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
PREVIEW_ORIGIN = "https://6134a66f.islamglobal.pages.dev"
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
        self.active_tags = set()
        self.active_attributes = set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self.title = True
        if tag == "meta" and a.get("name") == "robots":
            self.noindex = "noindex" in a.get("content", "").lower()
        if tag in {"script", "iframe", "object", "embed", "form"}:
            self.active_tags.add(tag)
        for k, v in attrs:
            if k.startswith("on") or str(v).lower().lstrip().startswith("javascript:"):
                self.active_attributes.add(k)
        self.active = bool(self.active_tags or self.active_attributes)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Unexpected preview redirect")

def recovery_items(source):
    assets = dict(ASSETS)
    if source == "preview":
        assets.pop("curriculum-legacy")  # already in candidate source; not the old archive
        assets["icon-512.png"] = "image/png"
    return [( "lang/" + l, "text/html") for l in LANGS] + list(assets.items())

def inspect_guide(raw, expected_lang):
    p = Guide()
    p.feed(raw.decode("utf-8"))
    p.close()
    return {"lang_matches": p.lang == expected_lang, "title_present": p.title,
            "noindex": p.noindex, "active_tags": sorted(p.active_tags),
            "active_attributes": sorted(p.active_attributes),
            "accepted": p.lang == expected_lang and p.title and p.noindex and not p.active}

def quarantine_rejected(raw, out, path):
    # Inert extension; never write executable HTML or promote rejected bytes.
    target = pathlib.Path("rejected") / (path + ".bin")
    f = out / target
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(raw)
    return {"file": target.as_posix(), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

class BeaconTag(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, attrs))

def static_preview_candidate(raw, expected_lang):
    """Remove only the exact empty Cloudflare beacon; reject all other activity."""
    html = raw.decode("utf-8")
    pattern = re.compile(r"<script\b[^>]*>\s*</script\s*>", re.I)
    matches = []
    for m in pattern.finditer(html):
        start = m.group().split(">", 1)[0] + ">"
        parser = BeaconTag()
        parser.feed(start)
        if len(parser.tags) != 1:
            continue
        tag, pairs = parser.tags[0]
        attrs = dict(pairs)
        if (tag == "script" and len(attrs) == len(pairs)
                and set(attrs) == {"defer", "src", "data-cf-beacon"}
                and attrs["defer"] in (None, "", "defer")
                and attrs["src"] == "https://static.cloudflareinsights.com/beacon.min.js"):
            matches.append(m)
    if len(matches) != 1:
        return None
    m = matches[0]
    cleaned = (html[:m.start()] + html[m.end():]).encode("utf-8")
    if not inspect_guide(cleaned, expected_lang)["accepted"]:
        return None
    return cleaned

def store_static_candidate(raw, out, path):
    # Review-only inert bytes, never accepted source or public HTML.
    target = pathlib.Path("review-static") / (path + ".bin")
    f = out / target
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(raw)
    return {"file": target.as_posix(), "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "review_required": True, "transformation": "remove_exact_empty_cloudflare_beacon"}

def recover(item, out, source="archive"):
    path, mime = item
    origin = PREVIEW_ORIGIN if source == "preview" else ORIGIN
    row = {"path": path, "source": origin + "/" + path, "recovered": False}
    try:
        req = urllib.request.Request(row["source"], headers={"User-Agent":"IslamGlobalArchiveRecovery/1.0"})
        handler = NoRedirect() if source == "preview" else ArchiveRedirect()
        with urllib.request.build_opener(handler).open(req, timeout=15) as r:
            if r.status != 200:
                raise ValueError("Unexpected status")
            row["final_url"] = r.geturl()
            if source == "preview" and row["final_url"] != row["source"]:
                raise ValueError("Preview identity changed")
            ctype = r.headers.get("Content-Type", "").lower()
            if mime not in ctype:
                raise ValueError("Unexpected content type: " + ctype)
            raw = r.read(LIMIT + 1)
        if not raw or len(raw) > LIMIT:
            raise ValueError("Empty or oversized asset")
        target = path
        if path.startswith("lang/"):
            diagnostic = inspect_guide(raw, path.split("/")[-1])
            row["guide_checks"] = diagnostic
            if not diagnostic["accepted"]:
                if source == "preview":
                    row["rejected_bytes"] = quarantine_rejected(raw, out, path)
                    candidate = static_preview_candidate(raw, path.split("/")[-1])
                    if candidate is not None:
                        row["static_review_candidate"] = store_static_candidate(candidate, out, path)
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
    p.add_argument("--source", choices=("archive", "preview"), default="archive")
    a = p.parse_args()
    out = pathlib.Path(a.out).resolve()
    site = (pathlib.Path(__file__).resolve().parents[1] / "site").resolve()
    if out == site or site in out.parents or out in site.parents:
        raise SystemExit("Output must be isolated from the publication directory")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise SystemExit("Recovery directory must be empty")
    items = recovery_items(a.source)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda item: recover(item, out, a.source), items))
    report = {"origin": PREVIEW_ORIGIN if a.source == "preview" else ORIGIN, "source_mode": a.source, "requested": len(items), "recovered": sum(r["recovered"] for r in rows), "static_review_candidates": sum("static_review_candidate" in r for r in rows), "production_ready": False, "review_required": True, "files": rows}
    (out / "manifest.json").write_text(json.dumps(report, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["recovered"] == report["requested"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
