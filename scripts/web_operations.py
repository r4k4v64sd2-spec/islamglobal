"""Read-only production smoke checks. No user IDs, keys, or analytics data."""
import json
import re
import sys
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

BASE = "https://islamglobal.pages.dev"
PAGES = ["/","/kuran","/akademi","/languages","/istatistik","/privacy"]
failed = []
warnings = []
for path in PAGES:
    try:
        req = Request(BASE + path, headers={"User-Agent":"SiteOperationsMonitor/1.0", "Accept":"*/*"})
        with urlopen(req, timeout=15) as resp:
            if resp.status != 200 or urlsplit(resp.url).hostname != urlsplit(BASE).hostname:
                raise RuntimeError("Unexpected response or redirect")
            ctype = resp.headers.get("Content-Type", "")
            body = resp.read(2_000_001)
            if len(body) > 2_000_000 or not body:
                raise RuntimeError("Empty or oversized response")
            html = body.decode("utf-8", errors="replace")
            if path.startswith("/api/"):
                json.loads(html)
            elif path in ("/robots.txt", "/llms.txt", "/sitemap.xml"):
                if "text/html" in ctype:
                    raise RuntimeError("Discovery endpoint returns HTML")
            else:
                if "text/html" not in ctype or not re.search(r"<title[^>]*>[^<]+</title>", html, re.I):
                    raise RuntimeError("Missing HTML title")
                csp = resp.headers.get("Content-Security-Policy", "")
                if "beacon.min.js" not in html or "data-cf-beacon" not in html:
                    warnings.append(path + ": measurement beacon not observed")
                elif csp and "static.cloudflareinsights.com" not in csp and "'*'" not in csp:
                    warnings.append(path + ": beacon may be blocked by CSP")
                if "noindex" in (resp.headers.get("X-Robots-Tag", "") + html[:12000]).lower():
                    warnings.append(path + ": indexing restricted; respect review gate")
                if not resp.headers.get("X-Content-Type-Options"):
                    warnings.append(path + ": missing nosniff header")
            print("OK", path, resp.status, ctype)
    except Exception as exc:
        failed.append(path + ": " + str(exc))
for warning in warnings:
    print("::warning::" + warning)
for error in failed:
    print("::error::" + error)
print("Checked", len(PAGES), "endpoints;", len(failed), "errors;", len(warnings), "warnings.")
sys.exit(1 if failed else 0)
