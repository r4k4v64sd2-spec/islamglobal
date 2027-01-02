"""181 hedef dil: kanonik proje kaydi GIRDI olarak alinir; liste UYDURULMAZ."""
import json
import os
from .jsonschema_lite import validate
from .schemas import LANGUAGE_REGISTRY
from .status import BLOCKED, PASS
EXPECTED_LANGUAGE_COUNT = 181
DEFAULT_REGISTRY = os.path.join("data", "language_registry.json")
RTL_SCRIPTS = ("Arab", "Hebr", "Thaa", "Nkoo", "Adlm", "Syrc", "Rohg")
def expected_direction(script):
    return "rtl" if script in RTL_SCRIPTS else "ltr"
def registry_path(root, override=None):
    if override:
        return override
    env = os.environ.get("IG_LANGUAGE_REGISTRY")
    return env if env else os.path.join(root, DEFAULT_REGISTRY)
def load_registry(root, path=None, want=None):
    """(registry|None, blocked|None). Kayit yok/bozuk/sayi uyusmaz -> BLOCKED."""
    target = registry_path(root, path)
    expected = EXPECTED_LANGUAGE_COUNT if want is None else int(want)
    if not os.path.isfile(target):
        return None, {"status": BLOCKED, "reason": "LANGUAGE_REGISTRY_MISSING",
                      "expected_count": expected, "searched_path": target,
                      "detail": "Kanonik proje dil kaydi saglanmadi; dil listesi uydurulmaz."}
    try:
        with open(target, "r", encoding="utf-8") as h:
            data = json.load(h)
    except (OSError, ValueError) as exc:
        return None, {"status": BLOCKED, "reason": "LANGUAGE_REGISTRY_INVALID",
                      "expected_count": expected, "searched_path": target, "detail": str(exc)}
    problems = validate(data, LANGUAGE_REGISTRY)
    if problems:
        return None, {"status": BLOCKED, "reason": "LANGUAGE_REGISTRY_INVALID",
                      "expected_count": expected, "searched_path": target, "detail": problems[:10]}
    records = data["languages"]
    ids, tags, iso_ids = set(), set(), set()
    for rec in records:
        if rec["project_language_id"] in ids:
            problems.append("tekrarli project_language_id: " + rec["project_language_id"])
        if rec["bcp47"].lower() in tags:
            problems.append("tekrarli bcp47: " + rec["bcp47"])
        if rec["iso639_3"] in iso_ids:
            problems.append("tekrarli iso639_3: " + rec["iso639_3"])
        iso_ids.add(rec["iso639_3"])
        ids.add(rec["project_language_id"])
        tags.add(rec["bcp47"].lower())
        if rec["direction"] != expected_direction(rec["script"]):
            problems.append("yon/script uyusmazligi: " + rec["project_language_id"])
    if problems:
        return None, {"status": BLOCKED, "reason": "LANGUAGE_REGISTRY_INVALID",
                      "expected_count": expected, "searched_path": target, "detail": problems[:10]}
    if len(records) != expected:
        return None, {"status": BLOCKED, "reason": "LANGUAGE_REGISTRY_COUNT_MISMATCH",
                      "expected_count": expected, "found_count": len(records),
                      "searched_path": target,
                      "detail": "Beklenen hedef dil sayisi ile kayit sayisi uyusmuyor."}
    return {"status": PASS, "path": target, "count": len(records), "languages": records,
            "fixture": bool(data.get("fixture", False)),
            "source": data.get("source", "project_registry"),
            "by_tag": dict((r["bcp47"].lower(), r) for r in records)}, None
def language_in_registry(registry, bcp47):
    return None if registry is None else registry["by_tag"].get(bcp47.lower())
