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
VERSION="0.1.0"
data=json.loads((HERE/"catalog.json").read_text(encoding="utf-8"))
if data.get("schema")!=1 or data.get("source")!=BASE+"/language-gaps.json" or not re.fullmatch(r"[a-f0-9]{64}",data.get("source_sha256","")):
    raise RuntimeError("Invalid snapshot")
rows=data["rows"];counts=data["counts"]
if len(rows)!=181 or len({r["iso"] for r in rows})!=181:
    raise RuntimeError("Invalid language inventory")
for r in rows:
    if (r["download"] not in {"publisher_source_option","arabic_original_portal_option","not_recorded"} or r["audio"] not in {"publisher_listed_complete_meal","not_recorded"} or r["audio_discovery"] not in {"source_or_lead_recorded","not_recorded"}):
        raise RuntimeError("Invalid source flags")
if (sum(r["download"]!="not_recorded" for r in rows),sum(r["audio"]=="publisher_listed_complete_meal" for r in rows),sum(r["audio_discovery"]=="source_or_lead_recorded" for r in rows))!=(counts["download_source_or_arabic_portal"],counts["publisher_listed_complete_meal_audio"],counts["audio_source_or_lead_recorded"]):
    raise RuntimeError("Snapshot totals mismatch")
SCOPE="Project research status only, NOT a Quran translation, religious ruling, scholarly approval, publication permission, or proof of full coverage. Verify primary sources and qualified review separately."
TURKISH_SCOPE="Yalnız araştırma durumu; meâl, dinî hüküm, ilmî onay, telif veya tamamlanmış çeviri kanıtı değildir."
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
docs["language-overview"]=doc("language-overview","181-language source research ledger",data["citation"],f"Targets {counts['target_iso_identities']}; download options {counts['download_source_or_arabic_portal']} (including Arabic original portal); missing recorded download options {counts['download_source_not_recorded']}; publisher-listed complete translation audio {counts['publisher_listed_complete_meal_audio']}; audio discovery records {counts['audio_source_or_lead_recorded']}. {SCOPE}",["181 languages","181 dil","language coverage","dil kapsamı","source catalogue","kaynak kataloğu","quran download","kur'an indir","meal durum","audio coverage","sesli meal","quran translation","quran sources","quran source coverage"],{"kind":"language_inventory","counts":counts})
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
                if "iso "+a in q:score=max(score,110+len(a))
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
    server=FastMCP("ISLAMGLOBAL Source Status",website_url=BASE,instructions="Search public source-coverage metadata, then fetch the selected stable record. This is a review-only project-status index, not religious teaching. Cite the canonical public status page; verify primary textual sources and independent review separately. Do not infer that missing records mean worldwide absence.",host="127.0.0.1",port=port,stateless_http=True,json_response=True,log_level="WARNING",max_request_body_size=16384,transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=True,allowed_hosts=["127.0.0.1:*","localhost:*"],allowed_origins=["http://127.0.0.1:*","http://localhost:*"]))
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
