#!/usr/bin/env python3
"""Review-artifact integrity check; never extracts, installs, launches or grants release approval."""
import argparse, hashlib, hmac, json, re, stat, sys, zipfile
from pathlib import Path, PurePosixPath

PAYLOADS = {
    'android': 'islamglobal-preparation-debug.apk',
    'ios': 'islamglobal-ios-simulator-review.zip',
    'macos': 'islamglobal-macos-preparation-review.zip',
    'windows': 'islamglobal-windows-preparation-review.zip',
    'linux': 'islamglobal-preparation-review_0.1.0_all.deb',
}
MAX_ARCHIVE = 100 * 1024 * 1024
MAX_EXPANDED = 200 * 1024 * 1024
MAX_FILES = 256
HEX = re.compile(r'[0-9a-f]{64}\Z')

def fail(message):
    raise ValueError(message)

def sha_stream(stream, maximum):
    digest = hashlib.sha256()
    total = 0
    while True:
        chunk = stream.read(1024 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > maximum:
            fail('size limit exceeded')
        digest.update(chunk)
    return digest.hexdigest(), total

def verify(path, expected, platform):
    expected = expected.removeprefix('sha256:')
    if not HEX.fullmatch(expected):
        fail('independent outer SHA-256 required')
    if platform not in PAYLOADS:
        fail('unknown review platform')
    payload = PAYLOADS[platform]
    with open(path, 'rb') as f:
        outer, size = sha_stream(f, MAX_ARCHIVE)
        if not hmac.compare_digest(outer, expected):
            fail('outer artifact SHA-256 mismatch')
        f.seek(0)
        with zipfile.ZipFile(f) as z:
            entries = z.infolist()
            if not entries or len(entries) > MAX_FILES:
                fail('bad archive entry count')
            seen = set()
            files = {}
            expanded = 0
            for item in entries:
                name = item.filename
                parts = name.rstrip('/').split('/')
                if not name or name.startswith('/') or '\\' in name or any(p in ('', '.', '..') or ':' in p for p in parts) or any(ord(c)<32 or ord(c)==127 for c in name):
                    fail('unsafe archive path')
                canonical = name.rstrip('/').casefold()
                if canonical in seen:
                    fail('duplicate archive path')
                seen.add(canonical)
                mode = (item.external_attr >> 16) & 0xffff
                if stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR):
                    fail('non-regular archive entry')
                if mode and stat.S_IFMT(mode)==stat.S_IFDIR and not item.is_dir():
                    fail('directory mode mismatch')
                if item.flag_bits & 1:
                    fail('encrypted archive entry')
                expanded += item.file_size
                if expanded > MAX_EXPANDED:
                    fail('expanded archive size limit')
                if not item.is_dir():
                    files[name] = item
            manifests = [n for n in files if PurePosixPath(n).name=='SHA256SUMS']
            if len(manifests) != 1:
                fail('exactly one package checksum manifest required')
            manifest = manifests[0]
            if files[manifest].file_size > 8192:
                fail('oversize checksum manifest')
            raw = z.read(manifest).decode('utf-8-sig', errors='strict')
            lines=raw.splitlines()
            if len(lines)!=1:
                fail('expected exactly one package checksum')
            match=re.fullmatch(r'([0-9a-f]{64}) [ *](?:\./)?([A-Za-z0-9._-]+)', lines[0])
            if not match or match.group(2)!=payload:
                fail('unexpected checksum manifest entry')
            relative = str(PurePosixPath(manifest).parent / payload)
            if relative not in files or len([n for n in files if PurePosixPath(n).name==payload])!=1:
                fail('missing or duplicate payload')
            with z.open(files[relative]) as item:
                inner, inner_size=sha_stream(item, MAX_EXPANDED)
            if inner_size!=files[relative].file_size or not hmac.compare_digest(inner,match.group(1)):
                fail('inner payload SHA-256 mismatch')
            return {'status':'integrity_verified_review_only','platform':platform,'outer_sha256':outer,'outer_bytes':size,'payload':relative,'payload_sha256':inner,'payload_bytes':inner_size,'install':'not_tested','physical':'not_tested','store':'not_submitted','release_authorized':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('artifact',type=Path)
    parser.add_argument('--sha256',required=True,help='Independent GitHub Actions artifact digest; never use a checksum inside the ZIP as the expected outer digest.')
    parser.add_argument('--platform',choices=PAYLOADS,required=True)
    args=parser.parse_args()
    try:
        print(json.dumps(verify(args.artifact,args.sha256,args.platform),indent=2))
    except (OSError,ValueError,RuntimeError,zipfile.BadZipFile) as exc:
        print('Verification failed: '+str(exc),file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    sys.exit(main())
