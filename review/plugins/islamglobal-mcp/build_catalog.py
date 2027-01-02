"""Deterministic, metadata-only public evidence snapshot. No religious text is copied."""
import argparse, hashlib, json, pathlib, re
HERE=pathlib.Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE="https://islamglobal.pages.dev"
LEDGER=ROOT/"deploy/holding-20261230/language-gaps.json"
def build():
    raw=LEDGER.read_bytes()
    ledger=json.loads(raw)
    if ledger["schema_version"]!=1 or len(ledger["rows"])!=181:
        raise ValueError("Invalid public language ledger")
    aliases={}
    for f in ("current-languages.json","language-goal-extension.json"):
        for r in json.loads((ROOT/"site/locales"/f).read_text(encoding="utf-8"))["rows"]:
            alias=r.get("tag",r.get("proposedTag"))
            if alias:aliases.setdefault(r["iso6393"],set()).add(alias)
    lookup={tag:iso for iso,tags in aliases.items() for tag in tags}
    for r in json.loads((ROOT/"site/locales/navigation.json").read_text(encoding="utf-8"))["locales"]:
        if r["code"] in lookup:aliases[lookup[r["code"]]].add(r["name"])
    rows=[]
    for r in ledger["rows"]:
        iso=r["iso6393"]
        if not re.fullmatch(r"[a-z]{3}",iso) or r["independent_review_status"]!="not_established_by_this_ledger" or r["full_translation_status"]!="not_established_by_this_ledger":
            raise ValueError("Unapproved or invalid source row")
        rows.append({"iso":iso,"name":r["language_name"],"aliases":sorted(aliases.get(iso,set())),"download":r["download_publisher_source_status"],"audio":r["full_audio_publisher_index_status"],"audio_discovery":r["audio_discovery_status"]})
    if len({r["iso"] for r in rows})!=181:raise ValueError("Duplicate language identity")
    counts=ledger["counts"]
    calc=(sum(x["download"]!="not_recorded" for x in rows),sum(x["audio"]=="publisher_listed_complete_meal" for x in rows),sum(x["audio_discovery"]=="source_or_lead_recorded" for x in rows))
    if calc!=(counts["download_source_or_arabic_portal"],counts["publisher_listed_complete_meal_audio"],counts["audio_source_or_lead_recorded"]):raise ValueError("Public evidence counts mismatch")
    return {"schema":1,"source":BASE+"/language-gaps.json","citation":BASE+"/language-gaps","source_sha256":hashlib.sha256(raw).hexdigest(),"source_dates":ledger["catalog_dates"],"counts":counts,"scope":"Public project research metadata only; no complete translation, religious ruling, source license or independent scholarly approval is certified.","rows":rows}
def main():
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");args=p.parse_args()
    data=(json.dumps(build(),ensure_ascii=False,indent=2)+"\n").encode()
    dest=HERE/"catalog.json"
    if args.check:
        if dest.read_bytes()!=data:raise SystemExit("Stale plugin snapshot; regenerate from the current public ledger.")
    else:dest.write_bytes(data)
    print("181 unique public language-status records, deterministic source digest.")
if __name__=="__main__":main()
