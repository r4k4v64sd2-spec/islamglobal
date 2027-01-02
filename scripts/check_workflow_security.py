"""Conservative source check: explicit read-only permissions and immutable action refs.
Not a substitute for account-level protection or GitHub Actions runtime review.
"""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]/".github/workflows"
count=0
for f in sorted(ROOT.glob("*.yml")):
    text=f.read_text()
    assert re.search(r"(?m)^permissions:\s*\n[ \t]+contents:\s*read\s*$",text),f"Missing explicit read-only contents permission: {f.name}"
    assert not re.search(r"(?m)^\s*(?:permissions\s*:\s*write-all|[\w-]+\s*:\s*write)\s*(?:#.*)?$",text),f"Unexpected write permission: {f.name}"
    assert not re.search(r"(?m)^\s*(?:pull_request_target|workflow_run)\s*:",text),f"Review privileged trigger separately: {f.name}"
    for m in re.finditer(r"(?m)^\s*(?:-\s*)?uses:\s*([^\s#]+)",text):
        ref=m.group(1)
        assert re.fullmatch(r"[^\s@]+@[a-f0-9]{40}",ref),f"Unpinned action: {f.name}"
        count+=1
print(f"Workflow source policy: {len(list(ROOT.glob('*.yml')))} workflows; {count} immutable external action references; explicit read-only permissions.")
