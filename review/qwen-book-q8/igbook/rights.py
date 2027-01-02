"""Dort BAGIMSIZ hak kapisi; biri digerin yerine GECMEZ."""
from datetime import date
from .status import FAIL, PASS, Gate
TRANSLATION_KINDS = ("translation", "mixed_translation_commentary")
OWNER = {"digital": "redistribution", "download": "redistribution",
         "print": "redistribution", "listen": "audio"}
def _record(name, rec, mode, need_scope, now):
    st = rec.get("status")
    if st in ("missing", "denied", "disputed", "expired"):
        return [Gate(name, FAIL, name.upper() + "_RIGHT_" + st.upper())]
    if st != "granted":
        return [Gate(name, FAIL, name.upper() + "_RIGHT_STATUS_INVALID")]
    g = []
    if not rec.get("holder"):
        g.append(Gate(name, FAIL, name.upper() + "_HOLDER_MISSING"))
    if not rec.get("evidence_ref"):
        g.append(Gate(name, FAIL, name.upper() + "_EVIDENCE_MISSING"))
    try:
        current = date.fromisoformat(now)
        decided = date.fromisoformat(rec["decided_at"])
        if decided > current:
            g.append(Gate(name, FAIL, name.upper() + "_DECISION_IN_FUTURE"))
        expiry = date.fromisoformat(rec["expires_at"]) if rec.get("expires_at") else None
        if expiry is not None and expiry < current:
            g.append(Gate(name, FAIL, name.upper() + "_RIGHT_EXPIRED"))
        if expiry is not None and expiry < decided:
            g.append(Gate(name, FAIL, name.upper() + "_DATE_ORDER_INVALID"))
    except (TypeError, ValueError, KeyError):
        g.append(Gate(name, FAIL, name.upper() + "_DECISION_DATE_INVALID"))
    if need_scope and mode not in (rec.get("scope") or []):
        g.append(Gate(name, FAIL, name.upper() + "_SCOPE_MISSING:" + mode))
    return g or [Gate(name, PASS, "", {"synthetic": bool(rec.get("synthetic")),
                                      "holder": rec.get("holder")})]
def evaluate(edition, mode, now=None):
    now = now or date.today().isoformat()
    r = edition.get("rights", {})
    gates = _record("scholarly", r.get("scholarly", {"status": "missing"}), mode, False, now)
    if edition.get("content_kind") in TRANSLATION_KINDS:
        gates += _record("translation", r.get("translation", {"status": "missing"}), mode, False, now)
        if not edition.get("translators"):
            gates.append(Gate("translation", FAIL, "TRANSLATOR_RECORD_MISSING"))
    owner = OWNER[mode]
    gates += _record(owner, r.get(owner, {"status": "missing"}), mode, True, now)
    return gates
def synthetic_evidence(edition):
    return dict((name, bool(rec.get("synthetic")))
                for name, rec in (edition.get("rights") or {}).items())
