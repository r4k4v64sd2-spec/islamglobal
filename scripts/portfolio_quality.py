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

# Current unreviewed production route baseline. Keep noindex until approved release.
# Title markers distinguish real routes from a generic homepage / SPA fallback.
ISLAM_ROUTES = {
    "/": "İlimle öğren",
    "/kuran": "Kur’ân-ı Kerîm",
    "/dinle": "Kur’ân dinle",
    "/akademi": "İlim ve hayat ansiklopedisi",
    "/originals": "Asıl metinler",
    "/library": "Asıl kaynaklar",
    "/languages": "Dünya dilleri",
    "/videolar": "Hayalhanem video merkezi",
    "/kaynaklar": "Kaynaklar ve yayın ilkeleri",
    "/privacy": "Mahremiyet",
    "/gelistirme": "Geliştirme durumu",
}

class RoutePage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title=False
        self.title=[]
        self.noindex=False
    def handle_starttag(self, tag, attrs):
        if tag=="title":
            self.in_title=True
        if tag=="meta":
            a=dict(attrs)
            if (a.get("name") or "").lower()=="robots":
                self.noindex |= "noindex" in (a.get("content") or "").lower().replace(",", " ").split()
    def handle_endtag(self, tag):
        if tag=="title":
            self.in_title=False
    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)

def route_check(path, status, final_url, mime, body, robots_header=""):
    q=RoutePage()
    q.feed(body)
    final=urllib.parse.urlsplit(final_url)
    title=" ".join("".join(q.title).split())
    title_marker=ISLAM_ROUTES[path]
    identity=(final.scheme=="https" and final.netloc=="islamglobal.pages.dev"
              and final.path==path and not final.query and not final.fragment)
    noindex=q.noindex or "noindex" in robots_header.lower().replace(",", " ").split()
    checks={"http":status==200,"identity":identity,"html":mime=="text/html",
            "route_title":title_marker.casefold() in title.casefold(),"noindex":noindex}
    return {"path":path,"title":title,"checks":checks,"passed":all(checks.values())}

def validate_islam_route_probe():
    for path, marker in ISLAM_ROUTES.items():
        url="https://islamglobal.pages.dev"+path
        body='<title>'+marker+'</title><meta name="robots" content="noindex,follow">'
        assert route_check(path,200,url,"text/html",body)["passed"], path
    p="/kuran"
    url="https://islamglobal.pages.dev"+p
    html='<title>Kur’ân-ı Kerîm</title><meta name="robots" content="noindex">'
    assert not route_check(p,404,url,"text/html",html)["passed"]
    assert not route_check(p,200,"https://islamglobal.pages.dev/","text/html",html)["passed"]
    assert not route_check(p,200,"https://example.org/kuran","text/html",html)["passed"]
    assert not route_check(p,200,url+"?redirect=1","text/html",html)["passed"]
    assert not route_check(p,200,url,"application/json",html)["passed"]
    assert not route_check(p,200,url,"text/html",'<title>İlimle öğren</title><meta name="robots" content="noindex">')["passed"]
    assert not route_check(p,200,url,"text/html",'<title>Kur’ân-ı Kerîm</title>')["passed"]
    assert route_check(p,200,url,"text/html",'<title>Kur’ân-ı Kerîm</title>',"noindex")["passed"]

def probe_islam_route(path):
    url="https://islamglobal.pages.dev"+path
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"GlobalProjectsQualityAudit/1.0"})
        with urllib.request.build_opener(SameOrigin()).open(req,timeout=15) as r:
            raw=r.read(2*1024*1024+1)
            if len(raw)>2*1024*1024:
                raise ValueError("route body exceeds audit limit")
            return route_check(path,r.status,r.geturl(),r.headers.get_content_type(),
                               raw.decode("utf-8"),r.headers.get("X-Robots-Tag",""))
    except Exception as e:
        return {"path":path,"passed":False,"error":str(e)[:200]}


if __name__=="__main__":
    validate()
    validate_islam_route_probe()
    if "--islamglobal-live" in sys.argv:
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            routes=list(pool.map(probe_islam_route,ISLAM_ROUTES))
        print(json.dumps({"scope":"route identity and current noindex only, not scholarly approval","routes":routes},ensure_ascii=False,indent=2))
        sys.exit(0 if all(x["passed"] for x in routes) else 1)
    if "--live" not in sys.argv:
        print("Registry and parser checks passed; no live checks performed.")
        sys.exit(0)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(probe,REG["projects"]+REG.get("shared_profiles",[])))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        routes=list(pool.map(probe_islam_route,ISLAM_ROUTES))
    count=sum(r["homepage_accessible"] for r in results)
    print(json.dumps({"checked":len(results),"accessible":count,"homepage_access_percent":round(count*100/len(results),1),"overall_completion":None,"islamglobal_routes":routes,"results":results},ensure_ascii=False,indent=2))
    if count!=len(results) or not all(x["passed"] for x in routes): sys.exit(1)
