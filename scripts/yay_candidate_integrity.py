"""Fail-closed verification of an assembled IslamGlobal review directory.
No network, deployment, credentials, approval or changes to source.
Create a candidate manifest once; verify the SAME manifest before any upload.
A successful result proves file integrity, never scholarly or release approval.
"""
import argparse
import hashlib
import json
from pathlib import Path

CODES = "am ar bn de es fa fil fr ha hi id it ja ko ms nl pa pl pt ru so sw ta te th uk ur uz vi zh-Hans zh-Hant".split()
REQUIRED = {"index.html", "languages.html", "style.css", "manifest.webmanifest"} | {"lang/" + c + ".html" for c in CODES}

def inventory(root):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("invalid directory")
    rows = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("symlink: " + str(p))
        if p.is_dir():
            continue
        if not p.is_file():
            raise ValueError("not a regular file: " + str(p))
        raw = p.read_bytes()
        if not raw:
            raise ValueError("empty file: " + str(p))
        rows[p.relative_to(root).as_posix()] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    missing = REQUIRED - rows.keys()
    if missing:
        raise ValueError("missing required files: " + ", ".join(sorted(missing)))
    return rows

def verify(root, expected):
    if not isinstance(expected, dict) or not expected:
        raise ValueError("empty or invalid manifest")
    actual = inventory(root)
    if expected != actual:
        raise ValueError("candidate file set or bytes changed")
    return len(actual)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("record", "verify"))
    p.add_argument("directory", type=Path)
    p.add_argument("manifest", type=Path)
    a = p.parse_args()
    if a.manifest.resolve().is_relative_to(a.directory.resolve()):
        p.error("manifest must be outside the candidate directory")
    if a.mode == "record":
        rows = inventory(a.directory)
        with a.manifest.open("x", encoding="utf-8") as f:
            json.dump(rows, f, indent=2, sort_keys=True)
        print("Recorded review candidate files:", len(rows))
    else:
        print("Verified review candidate files:", verify(a.directory, json.loads(a.manifest.read_text(encoding="utf-8"))))
    print("REVIEW ONLY: no production approval or deployment")

if __name__ == "__main__":
    main()
