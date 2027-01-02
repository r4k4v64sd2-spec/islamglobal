"""PASS / FAIL / NOT RUN / BLOCKED + kabul yasam dongusu."""
PASS = "PASS"; FAIL = "FAIL"; NOT_RUN = "NOT RUN"; BLOCKED = "BLOCKED"
ALL = (PASS, FAIL, NOT_RUN, BLOCKED)
INGESTED = "INGESTED"; INGESTED_UNVERIFIED = "INGESTED_UNVERIFIED"
QUARANTINED = "QUARANTINED"; CATALOG_ONLY = "CATALOG_ONLY"; MISSING_SOURCE = "MISSING_SOURCE"
class Gate:
    __slots__ = ("gate", "status", "reason", "detail")
    def __init__(self, gate, status, reason="", detail=None):
        if status not in ALL:
            raise ValueError("gecersiz durum: %r" % status)
        if status != PASS and not reason:
            raise ValueError("PASS disinda reason zorunlu: " + gate)
        self.gate, self.status, self.reason, self.detail = gate, status, reason, detail
    def as_dict(self):
        return {"gate": self.gate, "status": self.status, "reason": self.reason, "detail": self.detail}
def worst(gates):
    order = {FAIL: 3, BLOCKED: 2, NOT_RUN: 1, PASS: 0}
    return max((g.status for g in gates), key=lambda s: order[s]) if gates else NOT_RUN
def summarize(items):
    counts = dict((s, 0) for s in ALL)
    for it in items:
        st = it["status"] if isinstance(it, dict) else it.status
        counts[st] = counts.get(st, 0) + 1
    return counts
