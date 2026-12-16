"""Read-only PWA preparation inventory; never grants deployment approval."""
import json
import pathlib
import re
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
GATES = ("source_recovery", "rights_and_review", "scope_and_cache_isolation",
         "manifest_and_icons", "offline_and_update", "accessibility",
         "device_and_browser", "privacy_and_security", "source_and_data_quality",
         "preview_and_rollback", "production_verification")
SHARED_HOST = "global-research.kmh-intelligence.workers.dev"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def inventory(registry):
    rows = []
    ids = set()
    scopes = set()
    for key, shared in (("projects", False), ("shared_profiles", True)):
        projects = registry[key]
        require(isinstance(projects, list), "invalid registry collection")
        for p in projects:
            ident = p["id"]
            require(isinstance(ident, str) and bool(ident) and not any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in ident),
                    "invalid project id")
            require(ident not in ids, "duplicate project id")
            url = p["url"]
            require(isinstance(url, str) and not any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url)
                    and not any(c in url for c in ("%", chr(92), "?", "#")),
                    "unsafe URL")
            u = urlsplit(url)
            require(u.scheme == "https" and u.netloc == u.hostname and
                    bool(u.hostname) and not u.query and not u.fragment and url == "https://" + u.hostname + u.path,
                    "noncanonical HTTPS URL")
            if shared:
                require(all(c not in ident for c in ("/", ".", "%", chr(92), "?", "#"))
                        and not any(c.isspace() for c in ident), "invalid shared id")
                require(u.hostname == SHARED_HOST and u.path == "/s/" + ident + "/",
                        "shared scope mismatch")
            else:
                platform = p["platform"]
                require(platform in ("pages", "workers"), "unknown platform")
                slug = p.get("deployment_slug", ident)
                require(isinstance(slug, str) and bool(re.fullmatch(
                    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", slug)),
                    "invalid deployment slug")
                suffix = ".pages.dev" if platform == "pages" else ".kmh-intelligence.workers.dev"
                require(u.hostname == slug + suffix and u.path == "/",
                        "independent scope mismatch")
            origin = "https://" + u.hostname
            scope = (origin, u.path)
            require(not any(o == origin and (p.startswith(u.path) or u.path.startswith(p))
                            for o, p in scopes), "overlapping application scope")
            ids.add(ident)
            scopes.add(scope)
            rows.append({"id": ident, "url": url, "origin": origin, "scope": u.path,
                         "hosting": "shared" if shared else "independent",
                         "status": "preparation_only", "deployment_authorized": False,
                         "gates": {gate: None for gate in GATES}})
    require(bool(rows), "empty inventory")
    require(registry.get("priority") == "islamglobal" and rows[0]["id"] == "islamglobal",
            "flagship priority not preserved")
    return {"schema_version": 1, "registered": len(rows),
            "independent": sum(r["hosting"] == "independent" for r in rows),
            "shared": sum(r["hosting"] == "shared" for r in rows),
            "verified_pwa_count": None, "production_ready_count": None,
            "note": "Null means not measured by this inventory, not zero.",
            "projects": rows}

if __name__ == "__main__":
    reg = json.loads((ROOT / "portfolio/registry.json").read_text(encoding="utf-8"))
    print(json.dumps(inventory(reg), ensure_ascii=False, indent=2))
