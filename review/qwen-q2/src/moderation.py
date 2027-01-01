"""Q2 moderation, anti-spam, PII protection and child-safety heuristics.

Honest coverage: lexical rules exist for LEXICON_LANGS only. For every other
language structural/behavioural signals still run and low-confidence cases go to
a human queue instead of being auto-approved. License: MIT.
"""
import re
import unicodedata
from collections import deque

ZERO_WIDTH = "".join(["\u200b", "\u200c", "\u200d", "\u2060", "\ufeff"])
BIDI_CONTROLS = "".join(chr(c) for c in range(0x202A, 0x202F)) + "\u2066\u2067\u2068\u2069"
CONFUSABLES = {
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0441": "c",
    "\u0443": "y", "\u0445": "x", "\u0456": "i", "\u0458": "j", "\u04bb": "h",
    "\u03bf": "o", "\u03b1": "a", "\u03b5": "e", "\u03c1": "p", "\u03ba": "k",
    "\u0131": "i", "\u015f": "s", "\u011f": "g", "\u00e7": "c", "\u00f6": "o",
    "\u00fc": "u", "\u0455": "s",
}
LEXICON_LANGS = ("tur", "eng", "ara", "deu", "fra")
ABUSE = {
    "tur": ["salak", "aptal", "geber", "defol", "rezil"],
    "eng": ["idiot", "moron", "kill yourself", "shut up", "loser"],
    "ara": ["\u0627\u062e\u0631\u0633", "\u0627\u062d\u0645\u0642"],
    "deu": ["bl\u00f6dmann", "halt die klappe"],
    "fra": ["imb\u00e9cile", "tais-toi"],
}
GROOMING = {
    "tur": ["ya\u015f\u0131n ka\u00e7", "ailene s\u00f6yleme", "aram\u0131zda kals\u0131n", "kamera a\u00e7"],
    "eng": ["how old are you", "dont tell your parents", "keep this secret",
            "send a private photo", "turn on your camera", "are you alone"],
    "deu": ["wie alt bist du", "sag es deinen eltern nicht"],
    "fra": ["quel age as-tu", "ne dis pas a tes parents"],
}
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)")
IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,26}\b")
LONG_DIGITS_RE = re.compile(r"(?<!\d)\d{11,19}(?!\d)")
URL_RE = re.compile(r"https?://([^\s/]+)", re.I)
ALLOWED_DOMAINS = ("islamglobal.org", "islamglobal.pages.dev", "example.invalid")


def fold(text):
    """Matching-only normalisation. The stored original is never modified."""
    t = unicodedata.normalize("NFKC", text)
    t = "".join(ch for ch in t if ch not in ZERO_WIDTH and ch not in BIDI_CONTROLS)
    t = "".join(CONFUSABLES.get(ch, ch) for ch in t.lower())
    t = re.sub(r"(.)\1{2,}", r"\1\1", t)
    return re.sub(r"\s+", " ", t).strip()


def strip_dangerous_controls(text):
    return "".join(ch for ch in text if ch not in BIDI_CONTROLS)


def find_pii(text):
    hits = []
    if EMAIL_RE.search(text):
        hits.append("email")
    if IBAN_RE.search(text):
        hits.append("iban")
    if LONG_DIGITS_RE.search(text):
        hits.append("long_digits")
    for m in PHONE_RE.finditer(text):
        if 9 <= len(re.sub(r"\D", "", m.group(0))) <= 15:
            hits.append("phone")
            break
    return sorted(set(hits))


def redact(text):
    out = EMAIL_RE.sub("[e-posta gizlendi]", text)
    out = IBAN_RE.sub("[iban gizlendi]", out)
    out = LONG_DIGITS_RE.sub("[numara gizlendi]", out)

    def phone_sub(m):
        return "[telefon gizlendi]" if 9 <= len(re.sub(r"\D", "", m.group(0))) <= 15 else m.group(0)

    return PHONE_RE.sub(phone_sub, out)


def disallowed_urls(text):
    hosts = [m.group(1).lower() for m in URL_RE.finditer(text)]
    return [h for h in hosts if not any(h == d or h.endswith("." + d) for d in ALLOWED_DOMAINS)]


class TokenBucket:
    def __init__(self, capacity, refill_seconds):
        self.capacity = capacity
        self.refill_seconds = refill_seconds
        self.state = {}

    def take(self, key, now, amount=1):
        tokens, last = self.state.get(key, (float(self.capacity), now))
        tokens = min(self.capacity, tokens + (now - last) / self.refill_seconds)
        if tokens < amount:
            self.state[key] = (tokens, now)
            return False
        self.state[key] = (tokens - amount, now)
        return True


class ModerationEngine:
    def __init__(self, bucket=None, duplicate_window=60.0, duplicate_limit=3):
        self.bucket = bucket or TokenBucket(capacity=6, refill_seconds=10.0)
        self.recent = {}
        self.duplicate_window = duplicate_window
        self.duplicate_limit = duplicate_limit

    def _dup_count(self, key, folded, now):
        q = self.recent.setdefault(key, deque())
        while q and now - q[0][0] > self.duplicate_window:
            q.popleft()
        q.append((now, folded))
        return sum(1 for _, f in q if f == folded)

    def evaluate(self, text, author, room, now, peer_profile=None, source_iso=None):
        reasons, action = [], "allow"
        folded = fold(text)
        if not folded:
            return {"action": "block", "reasons": ["empty"], "display_text": text,
                    "coverage": "structural", "pii": []}
        if not self.bucket.take((author.id, room.id), now):
            reasons.append("rate_limited"); action = "throttle"
        if self._dup_count((author.id, room.id), folded, now) > self.duplicate_limit:
            reasons.append("duplicate_flood"); action = "throttle"
        if disallowed_urls(text):
            reasons.append("link_policy")
            action = "hold_for_review" if action == "allow" else action
        pii = find_pii(text)
        display = text
        if pii:
            reasons.append("pii:" + ",".join(pii)); display = redact(text)
            if action == "allow":
                action = "redact"
        minor = author.is_minor or (peer_profile is not None and peer_profile.is_minor)
        groom = any(g in folded for lex in GROOMING.values() for g in lex)
        if minor and (pii or groom):
            reasons.append("child_safety"); action = "block"
        elif groom:
            reasons.append("grooming_pattern"); action = "hold_for_review"
        if any(w in folded for lex in ABUSE.values() for w in lex):
            reasons.append("abuse_lexicon")
            if action in ("allow", "redact"):
                action = "hold_for_review"
        coverage = "lexical+structural" if source_iso in LEXICON_LANGS else "structural_only"
        if coverage == "structural_only" and action == "allow":
            reasons.append("unreviewed_language"); action = "hold_for_review"
        return {"action": action, "reasons": reasons, "display_text": strip_dangerous_controls(display),
                "coverage": coverage, "pii": pii}
