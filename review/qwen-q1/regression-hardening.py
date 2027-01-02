"""Independent, offline malformed-input and release gate regression tests."""
import json
import tempfile
import shutil
import subprocess
import sys
from pathlib import Path
import q1_check as q

root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as tmp:
    fixture=Path(tmp)/"fixtures"
    shutil.copytree(root/"fixtures",fixture)
    cfg=json.loads((fixture/"config.sample.json").read_text())
    ui_path=fixture/"manifests/ui.sample.json"
    ui=json.loads(ui_path.read_text())
    ui_path.write_text(json.dumps({"languages":[None]}))
    report=q.audit(cfg,fixture/"config.sample.json",root)
    assert any(x["id"]=="schema.ui" and x["status"]=="FAIL" for x in report["checks"])
    assert any(x["id"]=="identity.all" and x["status"]=="BLOCKED" for x in report["checks"])
    ui["languages"][1]["locales"].append("en")
    ui_path.write_text(json.dumps(ui))
    report=q.audit(cfg,fixture/"config.sample.json",root)
    assert any(x["id"]=="identity.conflicting_locale_tags" and x["status"]=="FAIL" for x in report["checks"])
checks=[]
q.parity(checks,{"languages":[{"iso6393":"eng","content_ids":["x"]},{"iso6393":"tur","content_ids":["x"]},{"iso6393":"tur","content_ids":["x"]}]},"content","content_ids","eng",{"eng":{},"tur":{}},"MISSING")
assert any(x["id"]=="coverage.content.duplicate_rows" and x["status"]=="FAIL" for x in checks)
assert any(x["id"]=="coverage.content.tur" and x["status"]=="BLOCKED" for x in checks)
checks=[]
q.downloads(checks,{"downloads":[{"id":"bad","url":"https:///x.pdf","declared_type":"application/pdf"},{"id":"good","url":"https://example.invalid/book.pdf?download=1","declared_type":"application/pdf","offline_available":True,"transcript_key":"t"},{"id":"unknown","url":"https://example.invalid/book.pdf","declared_type":"application/unknown"}]})
assert any(x["id"]=="downloads.secure_link" and x["status"]=="FAIL" and "bad" in x["details"] for x in checks)
assert any(x["id"]=="downloads.file_type" and x["status"]=="FAIL" and "unknown" in x["details"] and "good" not in x["details"] for x in checks)
with tempfile.TemporaryDirectory() as tmp:
    r=subprocess.run([sys.executable,str(root/"q1_check.py"),"--config",str(root/"fixtures/config.sample.json"),"--out",str(Path(tmp)/"r.json"),"--release-gate"],capture_output=True,text=True)
    assert r.returncode==3 and not json.loads((Path(tmp)/"r.json").read_text())["release_approved"]
print("8/8 malformed-input, duplicate evidence, URL/type and release gate assertions passed")
