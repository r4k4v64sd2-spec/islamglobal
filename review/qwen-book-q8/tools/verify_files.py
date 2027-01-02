"""Verify immutable package-relative SHA-256 and byte counts; no network."""
import hashlib
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "files.json"
EXPECTED_BLOCKED = "data/language_registry.json"
def check():
    data=json.loads(MANIFEST.read_text(encoding="utf-8"))
    counts={"PASS":0,"FAIL":0,"NOT RUN":0,"BLOCKED":0}
    seen=set()
    for x in data["files"]:
        rel=x["path"]; p=Path(rel)
        if p.is_absolute() or ".." in p.parts or rel in seen or rel=="files.json":
            counts["FAIL"]+=1; continue
        seen.add(rel)
        target=ROOT/p
        if any((ROOT / Path(*p.parts[:i])).is_symlink() for i in range(1,len(p.parts)+1)):
            counts["FAIL"]+=1; continue
        if not target.is_file():
            counts["BLOCKED" if rel==EXPECTED_BLOCKED and x["hash_status"]=="BLOCKED" else "FAIL"]+=1
            continue
        if x["hash_status"]!="PASS" or not x["sha256"]:
            counts["FAIL"]+=1; continue
        h=hashlib.sha256()
        with target.open("rb") as f:
            for chunk in iter(lambda:f.read(65536),b""): h.update(chunk)
        counts["PASS" if h.hexdigest()==x["sha256"] and target.stat().st_size==x["bytes"] else "FAIL"]+=1
    print(json.dumps(counts))
    return int(counts["FAIL"]>0)
if __name__=="__main__":
    if "--write" in sys.argv:
        print("Immutable review manifest: regeneration not permitted by verifier.")
        sys.exit(2)
    sys.exit(check())
