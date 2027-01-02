"""Read-only project intake. No publishing, network, production matrix writes or claims of approval.

The trusted source and decision pins live in reviewed code, never in a submission.
A source pin proves identity, not scholarly approval. An empty decision pin list blocks every
real acceptance. A future reviewed change must pin authenticated, independently reviewed
decision bytes after verifying issuer identity and authority outside this tool.
"""
import hashlib
import json
from datetime import date
from pathlib import Path
from collections import defaultdict

BASE = "298afc70f7f0b587c5b321a7ac844e7f10f5c22cd77c48d35b8ee675c5628a7a"
SOURCE_PINS = {
    "current-languages.json": "1f48467f8a3c5949348da05f8ae9e1c46a3ac7665f51fa318b6de4985ffe1f8f",
    "language-goal-extension.json": "92b46a25f1f0347c7a6b4ff20042361439d37c40be7db81d52100aeacb0899f4",
    "book-181-language-format-matrix.json": "cbac9667a5aa23eec6b32826fc260fffaed66d70dac5e35db382c896617462be",
    "book-format-delivery-20270101.json": "df93a12782a975405b1d0869c63a3df7d87fb2d4bf702d412415a869ba871c81",
    "hadith-archive-aco-remaining-20270101.json": "d4eec270e724bec6f33a946600d0fe79546f4566e92b9669bfda7bc5fbb2a234",
}
# Deliberate empty allowlist: no authenticated real permission or reviewer decision exists.
# A submission cannot change this; adding a pin requires independent human reviewed code.
TRUSTED_DECISION_PINS = frozenset()
MODES = ("read", "download", "print", "audio")
MODE_ADAPTER = {"digital": "read", "download": "download", "print": "print", "listen": "audio"}
ROLE = {"edition_identity": "bibliographic_reviewer", "language_identity": "native_reviewer",
        "scholarly": "qualified_scholar", "redistribution": "rights_holder",
        "translation": "rights_holder", "audio": "audio_rights_holder",
        "format_quality": "format_reviewer"}
def strict_json(raw):
    def pairs(xs):
        d = {}
        for k,v in xs:
            if k in d: raise ValueError("DUPLICATE_JSON_FIELD")
            d[k]=v
        return d
    def constant(v):
        raise ValueError("NONFINITE_JSON_NUMBER")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def load_pinned(root):
    root=Path(root)
    result={}
    repo_paths = {
        "current-languages.json": "site/locales/current-languages.json",
        "language-goal-extension.json": "site/locales/language-goal-extension.json",
        "book-181-language-format-matrix.json": "review/book-181-language-format-matrix.json",
        "book-format-delivery-20270101.json": "review/book-format-delivery-20270101.json",
        "hadith-archive-aco-remaining-20270101.json": "review/hadith-archive-aco-remaining-20270101.json",
    }
    for name,pin in SOURCE_PINS.items():
        p=root/(repo_paths[name] if (root/"site/locales").is_dir() else name)
        if p.is_symlink() or not p.is_file(): raise ValueError("SOURCE_MISSING:"+name)
        raw=p.read_bytes()
        if sha(raw)!=pin: raise ValueError("SOURCE_DIGEST_MISMATCH:"+name)
        result[name]=strict_json(raw)
    return result
def registry(docs):
    base=docs["current-languages.json"]["rows"]
    ext=docs["language-goal-extension.json"]
    entries={}
    by_tag={}
    def add(iso,tag):
        if len(iso)!=3 or not iso.isascii() or not iso.islower() or not iso.isalpha(): raise ValueError("ISO_INVALID")
        norm=tag.casefold()
        if norm in by_tag: raise ValueError("ALIAS_DUPLICATE")
        by_tag[norm]=iso
        entries.setdefault(iso,[]).append(tag)
    for r in base: add(r["iso6393"],r["tag"])
    if len(entries)!=167 or ext["baseIsoIds"]!=167: raise ValueError("BASE_COUNT")
    for r in ext["rows"]:
        if r["iso6393"] in entries: raise ValueError("EXTENSION_DUPLICATE_ID")
        add(r["iso6393"],r["proposedTag"])
    if len(entries)!=181 or ext["targetDistinctIsoLanguageIds"]!=181 or len(by_tag)!=195:
        raise ValueError("PROJECT_TARGET_COUNT")
    matrix=docs["book-181-language-format-matrix.json"]
    actual={r["iso6393"]:set(r["tags"]) for r in matrix["target_languages"]}
    if len(matrix["target_languages"])!=181 or actual!={k:set(v) for k,v in entries.items()}:
        raise ValueError("MATRIX_LANGUAGE_DRIFT")
    return entries,by_tag
def language_matches(by_tag,iso,tag,script):
    if not isinstance(tag,str) or not isinstance(script,str) or len(script)!=4 or not script.isascii() or not script[0].isupper() or not script[1:].islower() or not script.isalpha():
        return False
    if by_tag.get(tag.casefold())!=iso: return False
    explicit=[p for p in tag.split("-")[1:] if len(p)==4 and p.isalpha()]
    # No script inferred from bare route: the independently pinned language decision must attest it.
    return not explicit or explicit==[script]

def required_claims(mode,kind):
    if mode not in MODES or kind not in ("original_text","facsimile","translation","commentary","mixed_translation_commentary"):
        raise ValueError("UNKNOWN_MODE_OR_KIND")
    claims={"edition_identity","language_identity","scholarly","redistribution","format_quality"}
    if kind in ("translation","mixed_translation_commentary"): claims.add("translation")
    if mode=="audio": claims.add("audio")
    return claims

def trusted_decisions(blobs, now):
    """Return only separately pinned, non-revoked and time-valid decision records."""
    current=date.fromisoformat(now); accepted=[]
    for blob in blobs:
        if sha(blob) not in TRUSTED_DECISION_PINS: continue
        doc=strict_json(blob)
        if doc.get("schema")!=1 or doc.get("synthetic") is not False: continue
        for rec in doc.get("decisions",[]):
            try:
                kind=rec["claim"]; start=date.fromisoformat(rec["decided_at"]); end=date.fromisoformat(rec["expires_at"])
                if rec["decision"]!="granted" or rec["revoked"] is not False or rec["role"]!=ROLE[kind] or not start<=current<=end: continue
                if not rec["issuer_id"] or not rec["source_evidence_sha256"] or len(rec["source_evidence_sha256"])!=64: continue
                scope=rec["scope"]
                if set(scope)!={"record_id","edition_id","volume_id","asset_sha256","iso6393","tag","script","mode","content_kind"}: continue
                if len(scope["asset_sha256"])!=64: continue
                accepted.append(rec)
            except (ValueError,TypeError,KeyError): continue
    return accepted

def assess(asset, by_tag, known_records, decision_blobs=(), now=None):
    """Require exact scope, no cross-language/edition/format/volume proof inheritance."""
    scope=asset["scope"]; reasons=[]; mode=scope["mode"]
    if scope["record_id"] not in known_records: reasons.append("RECORD_UNKNOWN")
    if set(scope)!={"record_id","edition_id","volume_id","asset_sha256","iso6393","tag","script","mode","content_kind"}: reasons.append("SCOPE_FIELDS_INVALID")
    if len(scope["asset_sha256"])!=64 or any(c not in "0123456789abcdef" for c in scope["asset_sha256"]): reasons.append("HASH_INVALID")
    if not language_matches(by_tag,scope["iso6393"],scope["tag"],scope["script"]): reasons.append("LANGUAGE_IDENTITY_MISMATCH")
    required=required_claims(mode,scope["content_kind"])
    decisions=trusted_decisions(decision_blobs,now or date.today().isoformat())
    matched={d["claim"] for d in decisions if d["scope"]==scope}
    missing=sorted(required-matched)
    reasons += ["MISSING_AUTHENTICATED_"+claim.upper() for claim in missing]
    if asset.get("technical_status")!="PASS": reasons.append("TECHNICAL_GATE_"+str(asset.get("technical_status","NOT_RUN")))
    if asset.get("synthetic") is not False: reasons.append("SYNTHETIC_OR_UNDECLARED")
    return {"status":"FAIL" if asset.get("technical_status")=="FAIL" else ("BLOCKED" if reasons else "REVIEW_ELIGIBLE"),
            "reasons":reasons,"required_claims":sorted(required),"matched_claims":sorted(matched),
            "production_eligible":False,"public_release":False}

def complete_edition(required_volumes, volume_assets, by_tag, records, blobs=(), now=None):
    """Check every asset from the same record/edition/language/kind/mode, not mixed volumes."""
    if not required_volumes or len(set(required_volumes))!=len(required_volumes): return False
    if set(required_volumes)!=set(volume_assets): return False
    grouping=None
    for volume, assets in volume_assets.items():
        if len(assets)!=1: return False
        asset=assets[0]; s=asset["scope"]
        if s["volume_id"]!=volume: return False
        key=tuple(s[k] for k in ("record_id","edition_id","iso6393","tag","script","mode","content_kind"))
        if grouping is None: grouping=key
        if grouping!=key or assess(asset,by_tag,records,blobs,now)["status"]!="REVIEW_ELIGIBLE": return False
    return True

def audit(docs):
    entries,by_tag=registry(docs); m=docs["book-181-language-format-matrix.json"]
    fmt=docs["book-format-delivery-20270101.json"]; archive=docs["hadith-archive-aco-remaining-20270101.json"]
    records=m["record_candidates"]; ids={r["id"] for r in records}
    if len(records)!=66 or len(ids)!=66 or m["modes"]!=list(MODES) or m["overrides"] or m["counts"]["approved_cells"]!=0:
        raise ValueError("MATRIX_DRIFT_OR_EXISTING_DECISIONS_REQUIRE_RECONCILIATION")
    base_records={r["id"] for r in fmt["records"]}
    if not ids<=base_records: raise ValueError("SOURCE_RECORD_MISSING")
    # Exact source catalogue identifiers, not a claim of complete real editions.
    witnesses={}
    for r in archive["records"]:
        witnesses[r["id"]]={"volumes":str(r["volumes"]),"pages":r["pages"],"bytes":r["bytes"],"sha256":r["sha256"]}
    for series in fmt["source_series"]:
        for v in series["volumes"]:
            if "private_intake" in v:
                p=v["private_intake"]; ident=v["url"].split("/")[-2]
                if ident in witnesses: raise ValueError("DUPLICATE_WITNESS")
                witnesses[ident]={"volumes":str(v["volume"]),"pages":p["pages"],"bytes":p["bytes"],"sha256":p["sha256"]}
    if len(witnesses)!=19 or sum(v["pages"] for v in witnesses.values())!=9240: raise ValueError("ARCHIVE_WITNESS_DRIFT")
    sets={"muslim_commentary":list(range(1409,1418)),"bukhari_commentary":list(range(1791,1801))}
    actual_sets={}
    for key,nums in sets.items():
        wanted={f"columbia_aco{n:06d}" for n in nums}
        if not wanted<=witnesses.keys(): raise ValueError("ARCHIVE_WITNESS_GAP")
        vols=[i for ident in sorted(wanted) for i in parse_range(witnesses[ident]["volumes"])]
        expected=list(range(1,19 if key=="muslim_commentary" else 11))
        if vols!=expected: raise ValueError("VOLUME_SEQUENCE_GAP")
        actual_sets[key]={"files":len(wanted),"numbered_volumes":len(vols),"pages":sum(witnesses[x]["pages"] for x in wanted),"status":"CATALOGUE_FILE_SEQUENCE_MATCH_ONLY","edition_work_mapping":"PENDING"}
    return {"schema":1,"base_revision":BASE,"source_sha256":SOURCE_PINS,
            "project_language_identities":len(entries),"project_tags":len(by_tag),
            "language_registry":[{"iso6393":k,"tags":v,"content_approval":"PENDING"} for k,v in sorted(entries.items())],
            "record_candidates":len(ids),"planning_rows":len(ids)*len(entries),
            "planning_cells":len(ids)*len(entries)*len(MODES),"approved_cells":0,
            "counts_by_mode":{mode:{"open":len(ids)*len(entries),"approved":0} for mode in MODES},
            "witnesses":witnesses,"series":actual_sets,"trusted_decisions":len(TRUSTED_DECISION_PINS),
            "publication":False,"matrix_modified":False}
def parse_range(v):
    nums=[int(x) for x in v.split("-")]
    if len(nums)==1: return nums
    if len(nums)==2 and 0<nums[0]<=nums[1]<=100: return list(range(nums[0],nums[1]+1))
    raise ValueError("INVALID_VOLUME_RANGE")

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-root",required=True)
    x=p.parse_args()
    print(json.dumps(audit(load_pinned(x.source_root)),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
