"""Q2 low-bandwidth transport: idempotent outbox, backoff, delta sync.
No sockets here: the adapter is injected, so the same logic runs offline in tests.
License: MIT."""
import json, random, zlib

MAX_ATTEMPTS, BASE_DELAY, MAX_DELAY, PAYLOAD_BUDGET_BYTES = 6, 1.0, 60.0, 24000


def payload_size(obj):
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return {"raw": len(raw), "gzip": len(zlib.compress(raw, 6))}


class Backoff:
    def __init__(self, seed=7, base=BASE_DELAY, cap=MAX_DELAY):
        self.rng, self.base, self.cap = random.Random(seed), base, cap

    def delay(self, attempt):
        exp = min(self.cap, self.base * (2 ** max(0, attempt - 1)))
        return round(exp * (0.5 + self.rng.random() / 2.0), 3)


class Outbox:
    """Idempotent queue. Re-enqueueing the same key never creates a second item."""

    def __init__(self, backoff=None):
        self.items, self.order, self.backoff = {}, [], backoff or Backoff()

    def enqueue(self, key, payload, now):
        if key in self.items:
            return self.items[key]
        item = {"key": key, "payload": payload, "state": "queued", "attempts": 0,
                "next_at": now, "created_at": now, "last_error": ""}
        self.items[key] = item
        self.order.append(key)
        return item

    def pending(self, now):
        return [self.items[k] for k in self.order
                if self.items[k]["state"] == "queued" and self.items[k]["next_at"] <= now]

    def flush(self, now, send):
        results = []
        for item in self.pending(now):
            item["attempts"] += 1
            try:
                ok, err = bool(send(item["payload"])), ""
            except Exception as exc:
                ok, err = False, str(exc)
            if ok:
                item["state"] = "sent"; results.append((item["key"], "sent"))
            elif item["attempts"] >= MAX_ATTEMPTS:
                item["state"] = "failed"; item["last_error"] = err or "adapter_rejected"
                results.append((item["key"], "failed"))
            else:
                item["next_at"] = now + self.backoff.delay(item["attempts"])
                item["last_error"] = err or "adapter_rejected"
                results.append((item["key"], "retry"))
        return results

    def retry_failed(self, now):
        n = 0
        for item in self.items.values():
            if item["state"] == "failed":
                item.update(state="queued", attempts=0, next_at=now, last_error=""); n += 1
        return n


class DeltaSync:
    """Cursor catch-up with de-duplication; low-data mode drops translation bodies."""

    def __init__(self, low_data=False):
        self.cursor, self.byId, self.low_data = 0.0, {}, low_data

    def apply(self, batch):
        added = updated = skipped = 0
        for row in sorted(batch, key=lambda r: (r["created_at"], r["id"])):
            known = self.byId.get(row["id"])
            if known and known["revision"] == row["revision"]:
                skipped += 1; continue
            slim = dict(row)
            if self.low_data:
                slim["translations"] = []
                slim["translations_available"] = bool(row.get("translations"))
            self.byId[row["id"]] = slim
            updated += 1 if known else 0
            added += 0 if known else 1
            self.cursor = max(self.cursor, row["created_at"])
        return {"added": added, "updated": updated, "skipped": skipped, "cursor": self.cursor}
