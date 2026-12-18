"""Review-only topic/locale inventory; no translations or approval inferred."""
import argparse
import hashlib
import json
from pathlib import Path
from copy import deepcopy

ROOT=Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def source_sha(area, title):
    payload=json.dumps({"area_id":area,"title":title},ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()

def validate(index, curriculum, locales):
    topics=index["topics"]
    ids=[x["id"] for x in topics]
    require(len(ids)>=418 and len(set(ids))==len(ids),"missing or duplicate topic identity")
    require(len(curriculum["areas"])==44,"area inventory mismatch")
    expected=[(a["id"],t) for a in curriculum["areas"] for t in a["topics"]]
    actual=[(x["area_id"],x["title"]) for x in topics]
    require(len(set(expected))==len(expected),"ambiguous source topic; review identity explicitly")
    require(len(set(actual))==len(actual) and set(actual)==set(expected),"source topic drift; reconcile IDs explicitly")
    for row in topics:
        require(row["id"].startswith(f'IG-{row["area_id"]:02d}-T') and row["id"].split("-T")[-1].isdigit(),"invalid topic identity")
    tags=index["locale_tags"]
    actual_tags=[x["tag"] for x in locales["rows"]]
    require(len(tags)==len(set(tags))==181 and set(tags)==set(actual_tags),"locale identity mismatch")
    require(len(actual_tags)==len(set(actual_tags))==181,"duplicate target locale")
    require(all(x["translationStatus"]=="not_verified" for x in locales["rows"]),"translation status requires independent evidence reconciliation")

def rows(index):
    for topic in index["topics"]:
        digest=source_sha(topic["area_id"],topic["title"])
        for tag in index["locale_tags"]:
            yield {"topic_id":topic["id"],"locale":tag,"source_title_sha256":digest,
                   "lesson_revision":None,"translation_revision":None,
                   "translation_status":"unknown","expert_review":None,"license_review":None,
                   "production_verified":None}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,help="Optional new local JSONL output; never overwrites existing files")
    args=parser.parse_args()
    data=[read(p) for p in ("portfolio/islamglobal-topic-locale-index.json","site/curriculum.json","site/locales/current-languages.json")]
    validate(*data)
    for change in (lambda x:x["topics"].pop(),lambda x:x["topics"].append(x["topics"][0]),lambda x:x["topics"][0].update(title="Changed"),lambda x:x["topics"][0].update(id="INVALID"),lambda x:x["locale_tags"].pop(),lambda x:x["locale_tags"].append(x["locale_tags"][0])):
        bad=deepcopy(data[0]);change(bad)
        try: validate(bad,*data[1:])
        except ValueError: continue
        raise AssertionError("invalid fixture accepted")
    generated=list(rows(data[0]))
    require(len(generated)==len(data[0]["topics"])*181,"matrix size mismatch")
    require(len({(x["topic_id"],x["locale"]) for x in generated})==len(generated),"matrix duplicate")
    require(all(x["translation_status"]=="unknown" and x["production_verified"] is None for x in generated),"unsupported approval")
    require(source_sha(1,"a")!=source_sha(1,"b"),"source hash did not change")
    if args.output:
        with args.output.open("x",encoding="utf-8") as stream:
            for row in generated: stream.write(json.dumps(row,ensure_ascii=False)+"\n")
    print(f'{len(data[0]["topics"])} topic IDs × 181 locale IDs = {len(generated)} review-only pairs; six negative fixtures passed. No translation or lesson completion inferred.')
if __name__=="__main__":
    main()
