from pathlib import Path
import json
s=Path(__file__).resolve().parents[1]/"site"
def read(n): return json.loads((s/n).read_text(encoding="utf-8"))
c=read("curriculum.json"); q=read("kuran.json"); days=read("365-okuma.json"); m=read("marifetullah.json")
assert len(c["areas"])==44
assert sum(len(a["topics"]) for a in c["areas"])==418
assert [x["number"] for x in q]==list(range(1,115))
assert sum(x["verses"] for x in q)==6236
assert [x["day"] for x in days]==list(range(1,366))
expected=[(x["number"],a) for x in q for a in range(1,x["verses"]+1)]
actual=[(p["surah"],a) for d in days for p in d["parts"] for a in range(p["from"],p["to"]+1)]
assert actual==expected
assert sum(d["verses"] for d in days)==6236
assert len(m)==30
for x in m: assert 1<=x["from"]<=x["to"]<=q[x["surah"]-1]["verses"]
print("Content structure checks passed (not scholarly validation).")
