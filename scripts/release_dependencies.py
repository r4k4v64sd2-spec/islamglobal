"""Audit recovered static site references without changing production."""
import argparse
import json
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1] / "site"
HOST = "islamglobal.pages.dev"

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "src"} and value:
                self.refs.append(value)

def exists(path, files):
    return path in files or path + ".html" in files or path.rstrip("/") + "/index.html" in files or not path

def audit(root):
    files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    missing, legacy = defaultdict(set), defaultdict(set)
    html = sorted(p for p in files if p.endswith(".html"))
    for page in html:
        parser = Links()
        parser.feed((root / page).read_text(encoding="utf-8"))
        for raw in parser.refs:
            if raw.startswith("#"):
                continue
            absolute = urlsplit(urljoin("https://" + HOST + "/" + page, raw))
            if absolute.scheme not in {"http", "https"} or absolute.netloc != HOST:
                continue
            path = unquote(absolute.path).lstrip("/")
            if exists(path, files):
                continue
            target = legacy if raw.startswith(("https://", "http://", "//")) else missing
            target[path].add(page)
    return {"html_pages": len(html), "missing_local": {k: sorted(v) for k,v in sorted(missing.items())}, "legacy_dependencies": {k: sorted(v) for k,v in sorted(legacy.items())}, "standalone_references_complete": not (missing or legacy), "production_ready": None}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--strict", action="store_true", help="also reject unresolved legacy dependencies")
    p.add_argument("--root", type=Path, default=ROOT, help="audit an assembled static preview directory")
    args = p.parse_args()
    if not (args.root / "index.html").is_file():
        p.error("--root must point to a static tree containing index.html")
    report = audit(args.root)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if report["missing_local"] or (args.strict and report["legacy_dependencies"]):
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
