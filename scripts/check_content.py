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

# KUR-01: verify every juz boundary and complete ordered coverage.
juz=read("juz-index.json")
assert [r["number"] for r in juz["juz"]]==list(range(1,31))
assert juz["ayah_total"]==len(expected)==6236
cursor=0
for r in juz["juz"]:
    assert r["verses"]>0
    start=tuple(map(int,r["start"].split(":")))
    end=tuple(map(int,r["end"].split(":")))
    assert expected[cursor]==start
    cursor+=r["verses"]
    assert expected[cursor-1]==end
    assert r["url"]==f'https://quran.com/juz/{r["number"]}'
assert cursor==len(expected)
assert all(f'href="{r["url"]}"' in (s/"kuran.html").read_text(encoding="utf-8") for r in juz["juz"])

# Every reading-plan part must point to its exact canonical verse interval.
# Counts alone would not detect swapped links or incorrect daily totals.
assert [d["verses"] for d in days] == [18]*31 + [17]*334
for d in days:
    assert d["parts"] and d["verses"] == sum(p["to"]-p["from"]+1 for p in d["parts"])
    for p in d["parts"]:
        surah=q[p["surah"]-1]
        assert p["name"]==surah["name"] and 1<=p["from"]<=p["to"]<=surah["verses"]
        assert p["url"]==f'https://quran.com/{p["surah"]}/{p["from"]}-{p["to"]}' or (p["from"]==p["to"] and p["url"]==f'https://quran.com/{p["surah"]}/{p["from"]}')
print("Exact daily totals and canonical reading-plan range links passed; no religious-text or remote availability certification.")
