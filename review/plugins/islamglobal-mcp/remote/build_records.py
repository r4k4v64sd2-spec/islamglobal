"""Generate edge index exclusively from the already validated public catalog."""
import json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from server import docs,normalize,tokens
out=[{**d,"aliases":[{"normalized":normalize(a),"tokens":sorted(tokens(a))} for a in d["aliases"]]} for d in docs.values()]
assert len(out)==185 and all(d["url"].startswith("https://islamglobal.pages.dev/") and d["metadata"]["status"]=="research_only_not_approved" for d in out)
(ROOT/"records.generated.json").write_text(json.dumps(out,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
