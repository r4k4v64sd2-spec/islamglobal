"""ISLAMGLOBAL public source-status MCP. Local review only; strict read-only retrieval."""
from __future__ import annotations
import argparse,json,pathlib,re,unicodedata
from typing import Annotated,Any
from pydantic import BaseModel,Field
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations

HERE=pathlib.Path(__file__).resolve().parent
BASE="https://islamglobal.pages.dev"
VERSION="0.1.1"
def validate_catalog(data):
    """Fail closed on malformed or overstated public research metadata."""
    if data.get("schema")!=1 or data.get("source")!=BASE+"/language-gaps.json" or data.get("citation")!=BASE+"/language-gaps" or not isinstance(data.get("source_sha256"),str) or not re.fullmatch(r"[a-f0-9]{64}",data["source_sha256"]):
        raise RuntimeError("Invalid snapshot")
    dates=data.get("source_dates")
    if not isinstance(dates,dict) or set(dates)!={"download","audio"} or not all(isinstance(v,str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",v) for v in dates.values()):
        raise RuntimeError("Invalid snapshot dates")
    rows=data.get("rows")
    counts=data.get("counts")
    if not isinstance(rows,list) or len(rows)!=181 or not isinstance(counts,dict):
        raise RuntimeError("Invalid initial-wave language inventory")
    seen=set()
    for r in rows:
        if not isinstance(r,dict) or not isinstance(r.get("iso"),str) or not re.fullmatch(r"[a-z]{3}",r["iso"]) or r["iso"] in seen:
            raise RuntimeError("Invalid or duplicate language identity")
        seen.add(r["iso"])
        if not isinstance(r.get("name"),str) or not r["name"].strip() or not isinstance(r.get("aliases"),list) or not all(isinstance(a,str) and bool(a.strip()) for a in r["aliases"]):
            raise RuntimeError("Invalid language names or aliases")
        if (r.get("download") not in {"publisher_source_option","arabic_original_portal_option","not_recorded"} or r.get("audio") not in {"publisher_listed_complete_meal","not_recorded"} or r.get("audio_discovery") not in {"source_or_lead_recorded","not_recorded"}):
            raise RuntimeError("Invalid source flags")
        if (r["download"]=="arabic_original_portal_option")!=(r["iso"]=="ara"):
            raise RuntimeError("Arabic original portal must not be represented as a translation")
        if r["audio"]=="publisher_listed_complete_meal" and r["audio_discovery"]!="source_or_lead_recorded":
            raise RuntimeError("Complete audio listing must have a recorded discovery source")
    total=len(rows)
    download=sum(r["download"]!="not_recorded" for r in rows)
    audio=sum(r["audio"]=="publisher_listed_complete_meal" for r in rows)
    discovered=sum(r["audio_discovery"]=="source_or_lead_recorded" for r in rows)
    expected={"target_iso_identities":total,"download_source_or_arabic_portal":download,"download_source_not_recorded":total-download,
              "publisher_listed_complete_meal_audio":audio,"full_meal_audio_index_not_recorded":total-audio,
              "audio_source_or_lead_recorded":discovered,"audio_source_or_lead_not_recorded":total-discovered}
    if set(counts)!=set(expected) or any(type(counts.get(k)) is not int or counts[k]!=v for k,v in expected.items()):
        raise RuntimeError("Snapshot totals mismatch")
    # Metadata carries no per-language review or publishing decision; this is a status index.
    return rows,counts

data=json.loads((HERE/"catalog.json").read_text(encoding="utf-8"))
rows,counts=validate_catalog(data)
SCOPE="Project research status only, NOT a Quran translation, religious ruling, scholarly approval, publication permission, or proof of full coverage. The 181 public ISO identity records are an initial evidence snapshot, not a final worldwide language ceiling. Verify primary sources and qualified review separately."
TURKISH_SCOPE="Yalnız araştırma durumu; meâl, dinî hüküm, ilmî onay, telif veya tamamlanmış çeviri kanıtı değildir. 181 kimlik ilk kayıt dalgasıdır; dünya dilleri için son sınır değildir."
class SearchResult(BaseModel):
    id: str
    title: str
    url: str
class SearchOutput(BaseModel):
    results: list[SearchResult]
class FetchOutput(BaseModel):
    id: str
    title: str
    text: str
    url: str
    metadata: dict[str,Any]

def normalize(s:str)->str:
    return "".join(c for c in unicodedata.normalize("NFKD",s.casefold().replace("ı","i")) if not unicodedata.combining(c))
def tokens(s:str)->set[str]:
    return set(re.findall(r"[^\W_]+",normalize(s),re.UNICODE))
def display_status(r):
    download={"publisher_source_option":"Publisher/source option recorded; full file, licence and review not established.","arabic_original_portal_option":"Arabic original-text portal option recorded; not translated meal.","not_recorded":"No download option recorded in this ledger; not proof of global absence."}[r["download"]]
    audio={"publisher_listed_complete_meal":"Publisher lists complete translated audio; actual audio, human listening and rights not certified.","not_recorded":"Complete audio publisher index not recorded."}[r["audio"]]
    return f"{r['name']} ({r['iso']}). Download: {download} Audio: {audio} Audio discovery: {r['audio_discovery']}. {SCOPE} {TURKISH_SCOPE}"
def doc(id,title,url,text,aliases,metadata):
    return {"id":id,"title":title,"url":url,"text":text,"aliases":tuple(aliases),"metadata":{"status":"research_only_not_approved","source_snapshot_sha256":data["source_sha256"],"source_dates":data["source_dates"],**metadata}}
docs={}
for r in rows:
    iso=r["iso"]
    if not re.fullmatch(r"[a-z]{3}",iso):raise RuntimeError("Invalid language identity")
    id="language-"+iso
    docs[id]=doc(id,f"{r['name']} ({iso}) — source research status",data["citation"]+"#lang-"+iso,display_status(r),[r["name"],iso,*r["aliases"]],{"iso6393":iso,"download_status":r["download"],"full_audio_status":r["audio"],"audio_discovery":r["audio_discovery"],"full_translation_verified":False,"independent_review_verified":False,"kind":"language_status"})
docs["project-overview"]=doc("project-overview","ISLAMGLOBAL Project preparation",BASE+"/","ISLAMGLOBAL is preparing a knowledge and learning centre. The full release has not been published. "+SCOPE,["islamglobal","project overview","proje durumu","hazırlık","site status","yayına hazırlık"],{"kind":"project_status"})
docs["language-overview"]=doc("language-overview","Initial-wave public language source research ledger (181 ISO identities)",data["citation"],f"Public snapshot contains {counts['target_iso_identities']} initial-wave ISO identities (not a count of completed translations or the world's languages); download options {counts['download_source_or_arabic_portal']} (including Arabic original portal); missing recorded download options {counts['download_source_not_recorded']}; publisher-listed complete translation audio {counts['publisher_listed_complete_meal_audio']}; audio discovery records {counts['audio_source_or_lead_recorded']}. {SCOPE}",["181 languages","181 dil","all languages","world languages","worldwide languages","tüm diller","bütün diller","dünya dilleri","dünyanın bütün dilleri","dünyanın bütün dillerinde","tüm dünya dilleri","language coverage","dil kapsamı","source catalogue","kaynak kataloğu","quran download","kur'an indir","meal durum","audio coverage","sesli meal","quran translation","quran sources","quran source coverage"],{"kind":"language_inventory","counts":counts,"snapshot_scope":"initial_wave_public_ledger_only","ultimate_goal":"all_world_languages_no_fixed_ceiling","worldwide_coverage_verified":False,"full_translation_verified":False,"independent_review_verified":False})
docs["review-gates"]=doc("review-gates","Publication review and contributions",BASE+"/#destek","Independent scholarly review, copyright and licensing, language equivalence, technical safety and final publication approval are separate outstanding conditions. "+SCOPE,["scholarly review","ilmî onay","telif","license","approval","publication","gönüllü destek","yayın onayı"],{"kind":"publication_status"})
docs["device-preparation"]=doc("device-preparation","Device preparation and web installation",BASE+"/app/","The public preparation web app provides an offline preparation ZIP and small-screen/TV views. This is not a native store release or physical device certification.",["device","app","installation","uygulama","cihaz","tv","saat","pwa","indirme"],{"kind":"preparation_status"})

def search_records(query:str)->list[dict]:
    q=normalize(query.strip())
    if not q or len(q)>160:return []
    qt=tokens(q)
    scored=[]
    for id,d in docs.items():
        aliases=[normalize(a) for a in d["aliases"]]
        score=0
        for a in aliases:
            at=tokens(a)
            if q==a:score=max(score,120+len(a))
            elif d["metadata"]["kind"]=="language_status" and re.fullmatch(r"[a-z]{2,3}(?:-[a-z0-9]{2,8})*",a):
                if re.search(r"(?<![\w-])iso "+re.escape(a)+r"(?![\w-])",q):score=max(score,110+len(a))
            elif at and all(len(t)>=3 for t in at) and at<=qt:score=max(score,60+len(at)*5+len(a)+(30 if d["metadata"]["kind"]=="language_status" else 0))
            elif len(a)>=4 and a in q and (not a.isascii()):score=max(score,30+len(a))
        if score:scored.append((score,id,d))
    scored.sort(key=lambda x:(-x[0],x[1]))
    return [{k:d[k] for k in ("id","title","url")} for _,_,d in scored[:12]]

def fetch_record(id:str)->dict:
    # No caller-provided URLs, filesystem paths or network requests are used.
    if not re.fullmatch(r"(?:language-[a-z]{3}|project-overview|language-overview|review-gates|device-preparation)",id) or id not in docs:
        raise ValueError("Unknown public source record ID. Use search first.")
    d=docs[id]
    return {k:d[k] for k in ("id","title","text","url","metadata")}

def create_server(port:int=3000):
    server=FastMCP("ISLAMGLOBAL Source Status",website_url=BASE,instructions="Search public source-coverage metadata, then fetch the selected stable record. This is a review-only project-status index of the public initial-wave ledger, not a global language count or religious teaching. Cite the canonical public status page; verify primary textual sources and independent review separately. Do not infer that missing records mean worldwide absence.",host="127.0.0.1",port=port,stateless_http=True,json_response=True,log_level="WARNING",max_request_body_size=16384,transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=True,allowed_hosts=["127.0.0.1:*","localhost:*"],allowed_origins=["http://127.0.0.1:*","http://localhost:*"]))
    read=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)
    @server.tool(name="search",title="Search public source status",annotations=read,structured_output=True)
    def search(query:Annotated[str,Field(min_length=1,max_length=160)]) -> SearchOutput:
        """Search public language-source and project-preparation records. Not a religious question-answer service."""
        return SearchOutput(results=[SearchResult(**x) for x in search_records(query)])
    @server.tool(name="fetch",title="Fetch public source status",annotations=read,structured_output=True)
    def fetch(id:Annotated[str,Field(min_length=1,max_length=64)]) -> FetchOutput:
        """Fetch one stable public status record by ID returned by search; never retrieve arbitrary web URLs."""
        return FetchOutput(**fetch_record(id))
    return server
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--http",action="store_true",help="Loopback HTTP review server; no public listener");parser.add_argument("--port",type=int,default=3000);args=parser.parse_args()
    if not 1024<=args.port<=65535:parser.error("port must be 1024–65535")
    create_server(args.port).run(transport="streamable-http" if args.http else "stdio")
