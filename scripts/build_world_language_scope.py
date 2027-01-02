"""ISLAMGLOBAL open-ended world-language planning. One source row per ISO identity; never approval."""
import argparse, collections, hashlib, json, pathlib, re
ROOT=pathlib.Path(__file__).resolve().parents[1]
def read(path): return json.loads((ROOT/path).read_text(encoding="utf-8"))
def inventory(catalog,base,extra):
    if catalog["columns"]!=["iso6393","referenceName","type","scope","iso6391"]: raise ValueError("catalog schema")
    seen={}
    accepted={("living","individual"),("living","macrolanguage"),("extinct","individual"),("ancient","individual"),("historical","individual"),("constructed","individual"),("special","special")}
    for row in catalog["rows"]:
        if len(row)!=5: raise ValueError("catalog row")
        iso,name,kind,scope,short=row
        if not re.fullmatch("[a-z]{3}",iso) or iso in seen or not isinstance(name,str) or not name.strip() or (kind,scope) not in accepted:
            raise ValueError("invalid or duplicate ISO identity")
        seen[iso]=(kind,scope)
    baseline={r["iso6393"] for r in base["rows"]+extra["rows"]}
    tags=[r["tag"] for r in base["rows"]]+[r["proposedTag"] for r in extra["rows"]]
    if not baseline<=set(seen) or len(set(tags))!=len(tags):raise ValueError("initial plan drift")
    individuals={i for i,v in seen.items() if v[1]=="individual"}
    macros={i for i,v in seen.items() if v[1]=="macrolanguage"}
    special={i for i,v in seen.items() if v[1]=="special"}
    if baseline&special:raise ValueError("special code in initial plan")
    return seen,baseline,tags,individuals,macros,special
def build():
    c=read("site/locales/world-catalog.json");b=read("site/locales/current-languages.json");e=read("site/locales/language-goal-extension.json")
    entries,baseline,tags,ind,macro,special=inventory(c,b,e)
    counts=collections.Counter(k for k,s in entries.values() if s=="individual")
    sha=hashlib.sha256((ROOT/"site/locales/world-catalog.json").read_bytes()).hexdigest()
    return {"schema_version":1,"decision_date":"2027-01-02","ultimate_scope":"all_world_languages",
            "fixed_target_limit":None,"catalog_is_snapshot_not_ceiling":True,"project":"ISLAMGLOBAL",
            "catalog":{"path":"site/locales/world-catalog.json","sha256":sha,"snapshot":c["snapshot"],"source":c["source"],"source_url":c["sourceUrl"],"upstream_blob":c["upstreamBlob"]},
            "initial_delivery_wave":{"iso_identities":len(baseline),"locale_tags":len(tags),"individual_identities":len(baseline&ind),"macrolanguage_identities":len(baseline&macro),"ids":sorted(baseline)},
            "snapshot_counts":{"catalog_records":len(entries),"individual_languages":len(ind),"living_individual_languages":counts["living"],"historical_individual_languages":counts["historical"],"ancient_individual_languages":counts["ancient"],"extinct_individual_languages":counts["extinct"],"constructed_individual_languages":counts["constructed"],"macrolanguage_groups":len(macro),"special_codes_not_languages":len(special)},
            "default_evidence_status":"not_registered","verified_complete_languages":None,"verified_published_languages":None,
            "counting_policy":"Individual ISO identities are languages; macro groups and special codes are not counted as additional individual languages. Preserve the initial macro navigation rows and every script/region tag without treating them as independent languages. Historical and constructed languages remain research scopes; sign-language modality and native/content review are separately verified; ISO snapshots do not cover every emerging or uncoded language.",
            "coverage_channels":["ui","quran_original_access","quran_meal","hadith","lessons","library_digital","library_download","library_print","library_audio","prayer_and_qibla","daily_learning","ordinary_chat","audio_visual_accessibility","device_and_os","search_and_contribution"],
            "evidence_gates":["identity_and_script","source_revision","meaning_equivalence","native_or_specialist_review","scholarly_review_where_required","copyright_translation_and_audio_rights","accessibility_and_format","real_function_and_route","production_readback"],
            "update_policy":"Expand from authenticated language catalog revisions or separately reviewed uncoded-language evidence. Keep prior IDs, changes and aliases traceable; deprecated codes never erase prior content. Do not synthesize unapproved sacred texts or count fallbacks. No automatic publication or external transmission."}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--check",action="store_true");a=ap.parse_args()
    out=ROOT/"site/locales/world-language-scope.json";s=json.dumps(build(),ensure_ascii=False,indent=2)+"\n"
    if a.check:
        if out.read_text()!=s:raise SystemExit("world scope snapshot drift")
    else:out.write_text(s)
    print(json.dumps(build()["snapshot_counts"]))
if __name__=="__main__":main()
