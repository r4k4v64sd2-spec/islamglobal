"""Read-only checks. Never infer translations or features from labels alone."""
import concurrent.futures
import json
import pathlib
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
REG = json.loads((ROOT / "portfolio/registry.json").read_text(encoding="utf-8"))
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.langs=set()
        self.lang_menu_marker=False
        self.has_title=False
        self._in_title=False
        self._title_parts=[]
        self.noindex=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=="title":
            self._in_title=True
            self._title_parts=[]
        if tag=="a" and a.get("lang"): self.langs.add(a["lang"])
        if "ig-language" in a.get("class","").split() or a.get("id") in {"language-select","lang-select"}:
            self.lang_menu_marker=True
        if tag=="meta" and a.get("name","").lower()=="robots" and "noindex" in a.get("content","").lower():
            self.noindex=True

    def handle_data(self, data):
        if self._in_title:
            self._title_parts.append(data)
    def handle_endtag(self, tag):
        if tag=="title" and self._in_title:
            self.has_title=bool("".join(self._title_parts).strip())
            self._in_title=False

class SameOrigin(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old=urllib.parse.urlsplit(req.full_url)
        new=urllib.parse.urlsplit(newurl)
        if new.scheme!="https" or new.netloc!=old.netloc:
            raise ValueError("cross-origin redirect refused")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def verify_identity_evidence(evidence, expected_ids):
    records = evidence["records"]
    assert len(records) == len(expected_ids) == 150
    assert {r["id"] for r in records} == expected_ids
    for r in records:
        assert type(r["identity_verified"]) is bool
        assert type(r["market_id_verified"]) is bool
        assert r["primary_source_review"] in {"pending", "document_reviewed"}
        gaps = []
        if r["primary_source_review"] != "document_reviewed":
            gaps.append("primary_document_review_pending")
        if not r["identity_verified"]:
            gaps.append("identity_verification_pending")
        if not r["market_id_verified"]:
            gaps.append("market_identifier_verification_pending")
        if r["remaining_configured_networks"]:
            gaps.append("configured_network_address_review_pending")
        if any(m["live_chain_verification"] != "verified" for m in r["contract_matches"]):
            gaps.append("live_chain_contract_verification_pending")
        if r["publication_gate"] != "approved":
            gaps.append("publication_review_pending")
        assert r["verification_gaps"] == gaps, r["id"]
        assert r["unverified_data"] is bool(gaps), r["id"]
        assert r["missing_data_reason"] == ("; ".join(gaps) if gaps else None), r["id"]

def validate():
    targets=json.loads((ROOT / "portfolio/target-sites.json").read_text(encoding="utf-8"))
    assets=targets["assets"]
    assert len(assets)==targets["target"]==148
    assert len({a["requested_id"] for a in assets})==148
    assert [a["order"] for a in assets]==list(range(1,149))
    assert assets[74]["requested_id"]=="币安人生global"
    current={p["id"]:p["url"] for p in REG["projects"]}
    published=[a for a in assets if a["publication"]=="registered"]
    assert len(published)==targets["registered"]
    assert targets["registered"]+targets["not_created"]==targets["target"]
    assert sum(a["publication"]=="not_created" for a in assets)==targets["not_created"]
    assert all(current.get(a["requested_id"])==a["url"] for a in published)
    assert all(a["url"] is None for a in assets if a["publication"]=="not_created")
    assert len(REG["projects"])==targets["registered"]+4
    assert len({p["id"] for p in REG["projects"]})==len(REG["projects"])
    assert len(REG["locales"])==len(set(REG["locales"]))==33
    assert REG["projects"][0]["id"]==REG["priority"]=="islamglobal"
    assert REG["reference"]=="vaultaglobal"
    for p in REG["projects"]:
        assert p["platform"] in {"pages", "workers"}
        suffix = ".pages.dev/" if p["platform"] == "pages" else ".kmh-intelligence.workers.dev/"
        assert p["url"] == "https://"+p.get("deployment_slug", p["id"])+suffix
        assert len(p["topics"])>=6
        assert p["locale_verification"]=="pending"
    shared=REG.get("shared_profiles", [])
    assert len(shared)==targets.get("shared_homepages_verified",0)==targets["not_created"]
    assert {p["id"] for p in shared}=={a["requested_id"] for a in assets if a["publication"]=="not_created"}
    assert all(p["url"]=="https://global-research.kmh-intelligence.workers.dev/s/"+p["id"]+"/" for p in shared)
    evidence=json.loads((ROOT / "portfolio/identity-evidence-v1.json").read_text(encoding="utf-8"))
    expected_ids = {"btcglobal", "ethglobal"} | {a["requested_id"] for a in assets}
    verify_identity_evidence(evidence, expected_ids)
    # Exercise the actual validator, including failures rather than only counting flags.
    for field, value in (("unverified_data", None), ("verification_gaps", ["invented_gap"]), ("missing_data_reason", "N/A")):
        changed = json.loads(json.dumps(evidence))
        changed["records"][0][field] = value
        try:
            verify_identity_evidence(changed, expected_ids)
        except AssertionError:
            pass
        else:
            raise AssertionError("Identity gate accepted incorrect " + field)
    changed = json.loads(json.dumps(evidence))
    changed["records"][0]["id"] = "UNKNOWN_ASSET"
    try:
        verify_identity_evidence(changed, expected_ids)
    except AssertionError:
        pass
    else:
        raise AssertionError("Identity gate accepted synthetic identifier")
    q=Page()
    q.feed('<title>Example</title><div class="ig-language"><a lang="tr">TR</a></div><meta name="robots" content="noindex">')
    assert q.has_title and q.lang_menu_marker and q.langs=={"tr"} and q.noindex

MAX_HTML_BYTES=2*1024*1024

def inspect_response(project_url, final_url, status, content_type, body, robots=""):
    """Only assess the observed response; do not equate availability with feature quality."""
    requested=urllib.parse.urlsplit(project_url)
    actual=urllib.parse.urlsplit(final_url)
    if actual.scheme!="https" or actual.netloc!=requested.netloc:
        raise ValueError("unexpected response origin")
    if requested.path.startswith("/s/") and actual.path.rstrip("/")!=requested.path.rstrip("/"):
        raise ValueError("shared profile redirected outside its exact route")
    if status!=200:
        raise ValueError("unexpected HTTP status")
    if content_type.split(";",1)[0].strip().lower() not in {"text/html","application/xhtml+xml"}:
        raise ValueError("response is not HTML")
    if len(body)>MAX_HTML_BYTES:
        raise ValueError("HTML exceeds bounded audit size")
    page=Page()
    page.feed(body.decode("utf-8",errors="replace"))
    page.close()
    if not page.has_title:
        raise ValueError("missing nonempty closed title")
    return dict(http_status=status,homepage_accessible=True,
                language_links_observed=len(page.langs.intersection(REG["locales"])),
                language_menu_marker_observed=page.lang_menu_marker,
                noindex=page.noindex or "noindex" in robots.lower(),https=True,
                final_url=final_url)

def response_tests():
    url="https://global-research.kmh-intelligence.workers.dev/s/example/"
    valid=b"<html><title>Example</title><a lang='tr'>TR</a></html>"
    assert inspect_response(url,url,200,"text/html; charset=utf-8",valid)["homepage_accessible"]
    for args in (
        (url,url,200,"text/html",b"<title> </title>"),
        (url,url,200,"text/html",b"<title>unclosed"),
        (url,url,200,"application/json",valid),
        (url,url,403,"text/html",valid),
        (url,url,200,"text/html",b"x"*(MAX_HTML_BYTES+1)),
        (url,"https://global-research.kmh-intelligence.workers.dev/s/other/",200,"text/html",valid),
        (url,"https://example.org/",200,"text/html",valid),
    ):
        try:
            inspect_response(*args)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid homepage response accepted")
    assert inspect_response(url,url,200,"text/html",valid,"noindex")["noindex"]

def probe(p):
    row={"id":p["id"],"url":p["url"],"observed_at":datetime.now(timezone.utc).isoformat(),"homepage_accessible":False,"language_links_observed":None,"all_33_translations_verified":None,"upper_left_position_verified":None}
    try:
        req=urllib.request.Request(p["url"], headers={"User-Agent":"GlobalProjectsQualityAudit/1.0"})
        with urllib.request.build_opener(SameOrigin()).open(req,timeout=15) as r:
            row["http_status"]=r.status
            body=r.read(MAX_HTML_BYTES+1)
            row.update(inspect_response(p["url"],r.geturl(),r.status,r.headers.get("Content-Type",""),body,r.headers.get("X-Robots-Tag","")))
    except Exception as e:
        row["error"]=str(e)[:200]
    return row

if __name__=="__main__":
    validate()
    response_tests()
    if "--live" not in sys.argv:
        print("Registry and parser checks passed; no live checks performed.")
        sys.exit(0)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(probe,REG["projects"]+REG.get("shared_profiles",[])))
    count=sum(r["homepage_accessible"] for r in results)
    print(json.dumps({"checked":len(results),"accessible":count,"homepage_access_percent":round(count*100/len(results),1),"overall_completion":None,"results":results},ensure_ascii=False,indent=2))
    if count!=len(results): sys.exit(1)
