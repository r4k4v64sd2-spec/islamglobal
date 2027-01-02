"""Read-only, bounded ZIP intake for external IslamGlobal review candidates.

Never extracts, executes, uploads, or rewrites a sender's manifest.
An internally consistent archive is not authenticated or approved for release.
"""
import argparse
import hashlib
import json
import re
import stat
import unicodedata
import zipfile
from pathlib import Path

MAX_ARCHIVE = 64 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024
MAX_MEMBER = 32 * 1024 * 1024
MAX_MEMBERS = 4096
MANIFEST_NAMES = {"SHA256SUMS", "SHA256SUMS.txt"}
RESERVED = re.compile(r"^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", re.I)

def path_key(name):
    if (not name or name.startswith("/") or "\\" in name or ":" in name
            or any(ord(c) < 32 or ord(c) == 127 for c in name)):
        raise ValueError("unsafe member path")
    parts = name.split("/")
    if any(not p or p in {".", ".."} or p.endswith((" ", "."))
           or RESERVED.match(p) for p in parts):
        raise ValueError("unsafe member path component")
    if unicodedata.normalize("NFC", name) != name:
        raise ValueError("non-NFC member path")
    return name.casefold()

def audit(path, entry="index.html", expected_archive_sha256=None):
    if expected_archive_sha256 is not None:
        if not isinstance(expected_archive_sha256, str) or not re.fullmatch(
                r"[0-9a-fA-F]{64}", expected_archive_sha256):
            raise ValueError("invalid independent archive SHA-256")
        expected_archive_sha256 = expected_archive_sha256.lower()
    path = Path(path)
    path_key(entry)
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_ARCHIVE:
        raise ValueError("invalid or oversized archive")
    # Open once; compute the identity from the same open descriptor.
    with path.open("rb") as source:
        before = hashlib.file_digest(source, "sha256").hexdigest()
        if expected_archive_sha256 is not None and before != expected_archive_sha256:
            raise ValueError("independent archive SHA-256 mismatch")
        source.seek(0)
        with zipfile.ZipFile(source) as archive:
            members = archive.infolist()
            if not members or len(members) > MAX_MEMBERS:
                raise ValueError("invalid member count")
            if sum(m.file_size for m in members) > MAX_TOTAL:
                raise ValueError("uncompressed size limit exceeded")
            seen = set()
            files = {}
            directories = {}
            for m in members:
                if m.orig_filename != m.filename:
                    raise ValueError("ambiguous member name")
                name = m.filename[:-1] if m.is_dir() else m.filename
                key = path_key(name)
                if key in seen:
                    raise ValueError("duplicate or case-colliding member")
                seen.add(key)
                # ZIPs can omit directory entries. Require one spelling for each
                # parent so case-insensitive restores cannot merge distinct trees.
                parent = directories
                parts = name.split("/")
                for part in (parts if m.is_dir() else parts[:-1]):
                    spelling, children = parent.setdefault(part.casefold(), (part, {}))
                    if spelling != part:
                        raise ValueError("inconsistent directory spelling")
                    parent = children
                mode = stat.S_IFMT(m.external_attr >> 16)
                if mode not in {0, stat.S_IFDIR if m.is_dir() else stat.S_IFREG}:
                    raise ValueError("non-regular member")
                if m.flag_bits & 1:
                    raise ValueError("encrypted member")
                if m.file_size > MAX_MEMBER:
                    raise ValueError("member size limit exceeded")
                if m.is_dir():
                    if m.file_size:
                        raise ValueError("directory with content")
                    continue
                files[name] = m
            file_keys = {name.casefold() for name in files}
            for key in seen:
                parts = key.split("/")
                if any("/".join(parts[:i]) in file_keys for i in range(1, len(parts))):
                    raise ValueError("file used as parent directory")
            manifests = MANIFEST_NAMES.intersection(files)
            if len(manifests) != 1 or entry not in files or files[entry].file_size == 0:
                raise ValueError("exactly one manifest and nonempty entrypoint required")
            manifest = next(iter(manifests))
            if files[manifest].file_size > 1024 * 1024:
                raise ValueError("manifest too large")
            expected = {}
            for line in archive.read(files[manifest]).decode("utf-8", errors="strict").splitlines():
                match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", line)
                if not match:
                    raise ValueError("invalid SHA256SUMS line")
                digest, name = match.groups()
                path_key(name)
                if name in expected or name == manifest:
                    raise ValueError("duplicate or self-referential manifest entry")
                expected[name] = digest.lower()
            if not expected or set(expected) != set(files) - {manifest}:
                raise ValueError("manifest does not cover exactly the package files")
            for name, digest in expected.items():
                h = hashlib.sha256()
                size = 0
                with archive.open(files[name]) as member:
                    while block := member.read(65536):
                        size += len(block)
                        if size > MAX_MEMBER or size > files[name].file_size:
                            raise ValueError("member expansion limit exceeded")
                        h.update(block)
                if size != files[name].file_size or h.hexdigest() != digest:
                    raise ValueError("member length or digest mismatch")
        source.seek(0)
        after = hashlib.file_digest(source, "sha256").hexdigest()
        if before != after:
            raise ValueError("archive changed during audit")
    return {"archive_sha256": before, "manifest_verified": True,
            "expected_archive_sha256_matched": expected_archive_sha256 is not None,
            "files_verified": len(expected), "entrypoint": entry,
            "extracted": False, "executed": False,
            "origin_authenticated": False, "content_approved": False,
            "production_ready": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--entry", default="index.html",
                        help="Exact archive-relative HTML entrypoint, e.g. site-v30/index.html")
    parser.add_argument("--expected-archive-sha256",
                        help="SHA-256 obtained independently from the package")
    args = parser.parse_args()
    try:
        print(json.dumps(audit(args.archive, args.entry,
                               args.expected_archive_sha256), indent=2))
    except (ValueError, OSError, RuntimeError, zipfile.BadZipFile,
            NotImplementedError) as exc:
        parser.exit(1, f"REJECTED: {exc}\n")

if __name__ == "__main__":
    main()
