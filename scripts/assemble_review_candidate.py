"""Assemble an isolated review candidate from the pinned recovery artifact.

Never deploy or overwrite source. Recompute both raw and transformed hashes,
replay the exact static transformation, and run independent parity checks.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import shutil
from recover_archived import PREVIEW_ORIGIN, recovery_items, LIMIT, inspect_guide, static_preview_candidate
from check_legacy_locale_parity import problems, LOCALES, review_description_html, REVIEW_LINK_LABELS, review_link_direction, index_routes
from release_dependencies import audit
from release_security import audit_tree, audit_markup

def read_record(root, record, expected):
    if record.get("file") != expected:
        raise ValueError("Unexpected artifact path: " + expected)
    p = root / expected
    if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
        raise ValueError("Missing or unsafe file: " + expected)
    if not 0 < p.stat().st_size <= LIMIT:
        raise ValueError("Invalid file size: " + expected)
    raw = p.read_bytes()
    if len(raw) != record.get("bytes") or hashlib.sha256(raw).hexdigest() != record.get("sha256"):
        raise ValueError("Artifact hash mismatch: " + expected)
    return raw

def collect(root):
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    expected = dict(recovery_items("preview"))
    if (manifest.get("origin") != PREVIEW_ORIGIN or manifest.get("source_mode") != "preview"
            or manifest.get("requested") != len(expected) or manifest.get("production_ready") is not False
            or manifest.get("review_required") is not True):
        raise ValueError("Unexpected manifest scope")
    rows = manifest["files"]
    if len(rows) != len(expected) or {r["path"] for r in rows} != set(expected):
        raise ValueError("Missing or duplicate artifact records")
    files = {}
    for row in rows:
        path = row["path"]
        if row.get("source") != PREVIEW_ORIGIN + "/" + path or row.get("final_url") != row["source"]:
            raise ValueError("Origin mismatch: " + path)
        if path.startswith("lang/"):
            code = path.split("/")[-1]
            raw = read_record(root, row["rejected_bytes"], "rejected/" + path + ".bin")
            candidate = row["static_review_candidate"]
            clean = read_record(root, candidate, "review-static/" + path + ".bin")
            if candidate.get("review_required") is not True or candidate.get("transformation") != "remove_exact_empty_cloudflare_beacon":
                raise ValueError("Unexpected transformation: " + path)
            if static_preview_candidate(raw, code) != clean or not inspect_guide(clean, code)["accepted"]:
                raise ValueError("Guide replay failed: " + path)
            # Preserve pinned artifact replay above; enrich only assembled review bytes.
            files[path + ".html"] = review_description_html(clean.decode("utf-8"), code).encode("utf-8")
        else:
            if row.get("recovered") is not True or expected[path] not in row.get("content_type", ""):
                raise ValueError("Unaccepted asset: " + path)
            files[path] = read_record(root, row, path)
    return files


def add_review_guide_links(html, codes):
    """Expose recovered guides only in the assembled, unapproved review tree."""
    for code in codes:
        if not re.fullmatch(r'[a-z]{2,3}(?:-[A-Za-z]{4})?', code):
            raise ValueError('Invalid guide code: ' + code)
        pattern = r'(<article><a href="/locale\?lang=' + re.escape(code) + r'" lang="' + re.escape(code) + r'"[^>]*>[^<]+</a>)(</article>)'
        direction = review_link_direction(code)
        link = (' · <a href="/lang/' + code + '" lang="' + code + '" dir="' + direction + '">'
                + escape(REVIEW_LINK_LABELS[code]) + '</a>')
        html, count = re.subn(pattern, lambda m: m.group(1) + link + m.group(2), html)
        if count != 1:
            raise ValueError('Expected one language card: ' + code)
    return html


def protected_index_hashes(root, names):
    """Hash existing Quran index files; this proves byte integrity, not textual authenticity."""
    result = {}
    for name in names:
        p = root / name
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
            raise ValueError("Missing or unsafe Quran index: " + name)
        result[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def verify_protected_indexes(root, expected):
    if protected_index_hashes(root, expected) != expected:
        raise ValueError("Quran index bytes changed during review assembly")


class MediaMarkup(HTMLParser):
    """Inspect actual HTML boolean attributes, not test-script text."""
    def __init__(self):
        super().__init__()
        self.violations = []

    def handle_starttag(self, tag, attrs):
        if tag in {"audio", "video"} and any(key == "autoplay" for key, _ in attrs):
            self.violations.append({"tag": tag, "line": self.getpos()[0]})

def audit_media_markup(root):
    paths = sorted(root.rglob("*.html"))
    if not paths:
        raise ValueError("No HTML pages to inspect")
    violations = []
    for p in paths:
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
            raise ValueError("Missing or unsafe HTML: " + str(p))
        parser = MediaMarkup()
        parser.feed(p.read_text(encoding="utf-8"))
        parser.close()
        violations.extend({"file": p.relative_to(root).as_posix(), **row} for row in parser.violations)
    return {"pages_checked": len(paths), "autoplay_attributes": violations,
            "scope": "Static audio/video markup only; script-driven playback requires browser tests"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--artifact", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    source = Path(__file__).resolve().parents[1] / "site"
    out = args.out.resolve()
    artifact = args.artifact.resolve()
    if out.exists() or out.is_relative_to(source) or source.is_relative_to(out) or out.is_relative_to(artifact) or artifact.is_relative_to(out):
        raise SystemExit("Output must be a new isolated directory")
    # Validate before copytree so links and sensitive files cannot be dereferenced.
    audit_tree(source)
    locales = json.loads(LOCALES.read_text(encoding="utf-8"))["locales"]
    names = ["kuran.json"] + [route.lstrip("/") + ".html" for route in index_routes(locales).values()]
    protected = protected_index_hashes(source, names)
    files = collect(artifact)
    shutil.copytree(source, out)
    for name, raw in files.items():
        target = out / name
        if target.exists():
            raise ValueError("Refuse to replace existing source: " + name)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    errors = problems(out, locales)
    if not errors:
        directory = out / "languages.html"
        codes = [locale["code"] for locale in locales if locale["code"] not in ("tr", "en")]
        directory.write_text(add_review_guide_links(directory.read_text(encoding="utf-8"), codes), encoding="utf-8")
    verify_protected_indexes(source, protected)
    verify_protected_indexes(out, protected)
    safe_files = audit_tree(out)
    safe_pages, inline_hashes = audit_markup(out, safe_files, (out / '_headers').read_text(encoding='utf-8'))
    dependencies = audit(out)
    media = audit_media_markup(out)
    report = {"replayed_files": len(files), "guide_files": sum(n.startswith("lang/") for n in files),
              "parity_errors": errors, "dependencies": dependencies,
              "protected_quran_index_sha256": protected,
              "media_markup": media,
              "static_security": {"files": len(safe_files), "html_pages": safe_pages, "approved_inline_hashes": inline_hashes, "scope": "local static guard only"},
              "publication_blockers": ["qualified_content_review_required", "license_review_required", "production_acceptance_required"],
              "integrity_scope": "Byte preservation only; no Quran text authenticity, license, or expert approval certified",
              "review_required": True, "production_ready": False}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 1 if errors or media["autoplay_attributes"] or not dependencies["standalone_references_complete"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
