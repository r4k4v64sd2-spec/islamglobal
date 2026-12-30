"""Fail closed on unsafe static publication inputs. No token or file content is printed."""
import argparse
import base64
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import stat
from urllib.parse import urlsplit

FORBIDDEN_NAMES = {".git", ".svn", ".hg", ".env", ".npmrc", ".pypirc", "credentials.json",
                   "secrets.json", "private", "review", "private-preview", "recovery-quarantine",
                   "__pycache__", "node_modules", "test-results", "coverage", ".ds_store", "thumbs.db"}
FORBIDDEN_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3", ".db", ".sql", ".bak", ".swp", ".log"}
SECRET_PATTERNS = (
    ("private-key-marker", re.compile(rb"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----")),
    ("github-token-pattern", re.compile(rb"(?<![A-Za-z0-9_])(?:gh[pousr]_[A-Za-z0-9_]{30,255}|github_pat_[A-Za-z0-9_]{50,255})(?![A-Za-z0-9_])")),
    ("slack-token-pattern", re.compile(rb"(?<![A-Za-z0-9_])xox[baprs]-[A-Za-z0-9-]{20,200}(?![A-Za-z0-9_-])")),
    ("stripe-live-key-pattern", re.compile(rb"(?<![A-Za-z0-9_])(?:sk_live_|rk_live_)[A-Za-z0-9]{16,255}(?![A-Za-z0-9_])")),
    ("openai-key-pattern", re.compile(rb"(?<![A-Za-z0-9_])sk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_-]{40,255}(?![A-Za-z0-9_-])")),
    ("aws-access-key-pattern", re.compile(rb"(?<![A-Z0-9])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Z0-9])")),
)
TEXT_EXT = {".html", ".htm", ".js", ".mjs", ".json", ".css", ".svg", ".txt", ".xml", ".webmanifest", ".csv", ".tsv", ".md", ".yaml", ".yml", ".map"}

def name_allowed(name):
    folded = name.casefold()
    return not (folded in FORBIDDEN_NAMES or folded.startswith(".env.") or folded.endswith("~")
                or (name.startswith(".") and name != ".well-known")
                or Path(name).suffix.casefold() in FORBIDDEN_SUFFIXES
                or any(ord(c) < 32 or ord(c) == 127 or c == "\\" for c in name))

def secret_check(file):
    previous = b""
    with file.open("rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            blob = previous + block
            for code, pattern in SECRET_PATTERNS:
                if pattern.search(blob):
                    return code
            previous = blob[-512:]
    return None

def audit_tree(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("Publication root must be a regular directory")
    files = []
    stack = [root]
    while stack:
        folder = stack.pop()
        with os.scandir(folder) as entries:
            for e in entries:
                p = Path(e.path)
                rel = p.relative_to(root).as_posix()
                if not name_allowed(e.name):
                    raise ValueError("Forbidden publication path: " + rel)
                mode = e.stat(follow_symlinks=False).st_mode
                if stat.S_ISDIR(mode):
                    stack.append(p)
                elif stat.S_ISREG(mode):
                    # Non-regular paths, including links, are never dereferenced.
                    if p.suffix.casefold() in TEXT_EXT or p.name in {"_headers", "_redirects"}:
                        issue = secret_check(p)
                        if issue:
                            raise ValueError("Potential secret pattern: " + rel + " (" + issue + ")")
                    files.append(p)
                else:
                    raise ValueError("Non-regular publication path: " + rel)
    if not files or not (root / "index.html").is_file():
        raise ValueError("Publication tree has no index or files")
    return sorted(files)

def digest(content):
    return "sha256-" + base64.b64encode(hashlib.sha256(content.encode("utf-8")).digest()).decode("ascii")

def local_url(v):
    # Browser-normalized protocol-relative, backslash and control tricks are rejected.
    if not v or any(ord(c)<32 or ord(c)==127 or c=="\\" for c in v):
        return False
    v = v.strip()
    try:
        u = urlsplit(v)
    except ValueError:
        return False
    return not (u.scheme or u.netloc or v.startswith("//"))

class Markup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.errors = []
        self.hashes = []
        self.script = None
    def fail(self, message):
        self.errors.append((self.getpos()[0], message))
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if len(a) != len(attrs):
            self.fail("Duplicate attribute")
        for k,v in attrs:
            if k.startswith("on"):
                self.fail("Inline event handler")
            if k in ("src","href","action","formaction") and v and re.sub(r"[\x00-\x20\x7f]", "", v).lower().startswith("javascript:"):
                self.fail("JavaScript URL")
        if tag in {"object","embed","iframe","base"}:
            self.fail("Unapproved active embedding: " + tag)
        if tag == "form" and a.get("action") and not local_url(a["action"]):
            self.fail("External form action")
        if a.get("formaction") and not local_url(a["formaction"]):
            self.fail("External form override")
        if tag == "script":
            typ = (a.get("type") or "").strip().lower()
            if "src" in a and not local_url(a.get("src") or ""):
                self.fail("External or malformed script source")
            self.script = None if "src" in a or typ in {"application/json","application/ld+json"} else []
    def handle_data(self, data):
        if self.script is not None:
            self.script.append(data)
    def handle_endtag(self, tag):
        if tag == "script":
            if self.script is not None:
                self.hashes.append(digest("".join(self.script)))
            self.script = None
    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

def approved_hashes(headers):
    routes = headers.splitlines()
    collecting = False
    csp = []
    for line in routes:
        if not line.strip() or line.lstrip().startswith("#"): continue
        if not line[0].isspace():
            collecting = line.strip()=="/*"
        elif collecting and line.strip().lower().startswith("content-security-policy:"):
            csp.append(line.split(":",1)[1].strip())
    if len(csp)!=1:
        raise ValueError("Exactly one global CSP is required")
    directives={}
    for s in csp[0].split(";"):
        p=s.split()
        if p:
            if p[0] in directives:raise ValueError("Duplicate CSP directive")
            directives[p[0]]=p[1:]
    allowed = {
        "default-src": ["'none'"],
        "style-src": ["'self'", "'unsafe-inline'"],
        "img-src": ["'self'", "data:"],
        "font-src": ["'self'"],
        "connect-src": ["'self'", "https://raw.githubusercontent.com", "https://eth.drpc.org", "https://ethereum-rpc.publicnode.com"],
        "media-src": ["'self'", "https://d.quranenc.com"],
        "worker-src": ["'self'"], "manifest-src": ["'self'"], "frame-src": ["'none'"],
    }
    for directive, value in allowed.items():
        if directives.get(directive) != value:
            raise ValueError("Missing or unsafe resource allowlist: " + directive)
    for directive, value in {"object-src":["'none'"],"form-action":["'self'"],"frame-ancestors":["'self'"],"base-uri":["'self'"]}.items():
        if directives.get(directive)!=value:raise ValueError("Missing restrictive CSP directive: "+directive)
    scripts=directives.get("script-src",[])
    if not scripts or scripts[0]!="'self'" or any(not re.fullmatch(r"'sha256-[A-Za-z0-9+/]{43}='",v) for v in scripts[1:]):
        raise ValueError("Script policy must allow only same origin and pinned SHA-256 hashes")
    if len(set(scripts))!=len(scripts):raise ValueError("Duplicate script hash")
    # Alternate script directives would weaken the one explicit policy.
    if any(k in directives for k in ("script-src-elem","script-src-attr")):
        raise ValueError("Unexpected script directive override")
    return {v[1:-1] for v in scripts[1:]}

def audit_markup(root, files, headers):
    hashes=approved_hashes(headers)
    seen=set()
    pages=0
    for p in files:
        if p.suffix.lower() not in {".html",".htm"}:continue
        parser=Markup()
        parser.feed(p.read_text(encoding="utf-8"))
        parser.close()
        pages+=1
        if parser.errors:
            line, message=parser.errors[0]
            raise ValueError(f"{p.relative_to(root)}:{line}: {message}")
        if parser.script is not None:raise ValueError("Unclosed script: "+p.relative_to(root).as_posix())
        for actual in parser.hashes:
            if actual not in hashes:raise ValueError("Unapproved inline script hash: "+p.relative_to(root).as_posix())
            seen.add(actual)
    if not pages or seen!=hashes:
        raise ValueError("CSP hash set does not match actual executable inline scripts")
    return pages,len(seen)

def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--root",required=True,type=Path)
    arg.add_argument("--headers",required=True,type=Path)
    args=arg.parse_args()
    files=audit_tree(args.root)
    pages,hashes=audit_markup(args.root,files,args.headers.read_text(encoding="utf-8"))
    print(json.dumps({"files":len(files),"html_pages":pages,"approved_inline_hashes":hashes,
                      "scope":"static publication tree and executable markup; no live edge/security certification",
                      "production_ready":False}))

if __name__=="__main__":
    main()
