"""Read-only checks. Never infer translations or features from labels alone."""
import concurrent.futures
import json
import pathlib
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
REG = json.loads((ROOT / "portfolio/registry.json").read_text(encoding="utf-8"))
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.langs=set()
        self.lang_menu_marker=False
        self.has_title=False
        self.noindex=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=="title": self.has_title=True
        if tag=="a" and a.get("lang"): self.langs.add(a["lang"])
        if "ig-language" in a.get("class","").split() or a.get("id") in {"language-select","lang-select"}:
            self.lang_menu_marker=True
        if tag=="meta" and a.get("name","").lower()=="robots" and "noindex" in a.get("content","").lower():
            self.noindex=True

class SameOrigin(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old=urllib.parse.urlsplit(req.full_url)
        new=urllib.parse.urlsplit(newurl)
        if new.scheme!="https" or new.netloc!=old.netloc:
            raise ValueError("cross-origin redirect refused")
        return super().redirect_request(req,fp,code,msg,headers,newurl)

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
    # IslamGlobal has a separate expansion target; do not alter shared locale routes.
    language_target = json.loads((ROOT / "portfolio/islamglobal-language-target.json").read_text(encoding="utf-8"))
    assert language_target["project"] == "islamglobal"
    assert language_target["language_target"] == 181
    assert language_target["baseline_locale_count"] == 33
    assert language_target["baseline_locale_codes"] == REG["locales"]
    assert len(set(language_target["baseline_locale_codes"])) == 33
    for key in ("verified_complete_language_count", "verified_published_language_count"):
        value = language_target[key]
        assert value is None or (type(value) is int and 0 <= value <= language_target["language_target"])
    if language_target["inventory_status"] == "pending_validated_181_language_inventory":
        assert language_target["verified_complete_language_count"] is None
        assert language_target["verified_published_language_count"] is None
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
    q=Page()
    q.feed('<title>Example</title><div class="ig-language"><a lang="tr">TR</a></div><meta name="robots" content="noindex">')
    assert q.has_title and q.lang_menu_marker and q.langs=={"tr"} and q.noindex

def probe(p):
    row={"id":p["id"],"url":p["url"],"homepage_accessible":False,"language_links_observed":None,"all_33_translations_verified":None,"upper_left_position_verified":None}
    try:
        req=urllib.request.Request(p["url"], headers={"User-Agent":"GlobalProjectsQualityAudit/1.0"})
        with urllib.request.build_opener(SameOrigin()).open(req,timeout=15) as r:
            body=r.read(2*1024*1024)
            q=Page()
            q.feed(body.decode("utf-8",errors="replace"))
            row.update(http_status=r.status,homepage_accessible=r.status==200 and q.has_title,language_links_observed=len(q.langs.intersection(REG["locales"])),language_menu_marker_observed=q.lang_menu_marker,noindex=q.noindex or "noindex" in r.headers.get("X-Robots-Tag","").lower(),https=True)
    except Exception as e:
        row["error"]=str(e)[:200]
    return row

if __name__=="__main__":
    validate()
    if "--live" not in sys.argv:
        print("Registry and parser checks passed; no live checks performed.")
        sys.exit(0)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(probe,REG["projects"]+REG.get("shared_profiles",[])))
    count=sum(r["homepage_accessible"] for r in results)
    print(json.dumps({"checked":len(results),"accessible":count,"homepage_access_percent":round(count*100/len(results),1),"overall_completion":None,"results":results},ensure_ascii=False,indent=2))
    if count!=len(results): sys.exit(1)
