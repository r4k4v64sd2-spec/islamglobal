"""Q2 language identity + translation policy. Standard library only. License: MIT.

  * one BCP 47 access tag maps to exactly one ISO 639-3 identity (variants collapse);
  * the original message is never replaced by a translation;
  * a translation is returned ONLY from a human-reviewed store entry matching the exact
    source revision; otherwise status is "unavailable" and no text is invented;
  * unknown identities are reported explicitly, never silently fallen back.
"""
import json
import re
from pathlib import Path

TAG_RE = re.compile(r"^([A-Za-z]{2,3})(?:-([A-Za-z]{4}))?(?:-([A-Za-z]{2}|[0-9]{3}))?$")

PRIMARY_TO_ISO = {
    "tr": "tur", "en": "eng", "ar": "ara", "de": "deu", "fr": "fra", "es": "spa",
    "pt": "por", "it": "ita", "nl": "nld", "pl": "pol", "uk": "ukr", "ru": "rus",
    "el": "ell", "sq": "sqi", "bs": "bos", "hr": "hrv", "sr": "srp", "sl": "slv",
    "mk": "mkd", "bg": "bul", "ro": "ron", "hu": "hun", "cs": "ces", "sk": "slk",
    "lt": "lit", "lv": "lav", "et": "est", "fi": "fin", "sv": "swe", "nb": "nob",
    "nn": "nno", "no": "nob", "da": "dan", "is": "isl", "ga": "gle", "cy": "cym",
    "eu": "eus", "ca": "cat", "gl": "glg", "mt": "mlt", "hy": "hye", "ka": "kat",
    "be": "bel", "az": "azj", "kk": "kaz", "ky": "kir", "uz": "uzb", "tk": "tuk",
    "tg": "tgk", "tt": "tat", "ba": "bak", "mn": "khk", "ug": "uig", "fa": "fas",
    "ps": "pus", "ku": "kmr", "ckb": "ckb", "ur": "urd", "sd": "snd", "ks": "kas",
    "he": "heb", "iw": "heb", "yi": "ydd", "dv": "div", "nqo": "nqo", "hi": "hin",
    "bn": "ben", "pa": "pan", "ta": "tam", "te": "tel", "kn": "kan", "ml": "mal",
    "mr": "mar", "gu": "guj", "or": "ori", "si": "sin", "ne": "nep", "as": "asm",
    "my": "mya", "th": "tha", "lo": "lao", "km": "khm", "vi": "vie", "zh": "zho",
    "ja": "jpn", "ko": "kor", "id": "ind", "in": "ind", "ms": "msa", "jv": "jav",
    "su": "sun", "tl": "tgl", "fil": "fil", "ceb": "ceb", "mg": "mlg", "sm": "smo",
    "to": "ton", "fj": "fij", "mh": "mah", "haw": "haw", "tpi": "tpi", "bi": "bis",
    "ht": "hat", "pap": "pap", "srn": "srn", "gn": "grn", "qu": "que", "ay": "ayr",
    "chr": "chr", "nv": "nav", "ha": "hau", "yo": "yor", "ig": "ibo", "ff": "ful",
    "sw": "swa", "am": "amh", "ti": "tir", "so": "som", "om": "orm", "wo": "wol",
    "bm": "bam", "dyu": "dyu", "ak": "aka", "tw": "twi", "ee": "ewe", "ln": "lin",
    "lg": "lug", "ny": "nya", "sn": "sna", "st": "sot", "tn": "tsn", "ts": "tso",
    "ss": "ssw", "ve": "ven", "xh": "xho", "zu": "zul", "rw": "kin", "rn": "run",
    "ki": "kik", "luo": "luo", "kam": "kam", "efi": "efi", "tiv": "tiv", "kr": "kau",
    "zgh": "zgh", "kab": "kab", "shi": "shi", "rif": "rif", "aa": "aar",
}
SCRIPT_DEFAULT_DIR = {"Arab": "rtl", "Hebr": "rtl", "Thaa": "rtl", "Syrc": "rtl", "Nkoo": "rtl"}


def load_catalog(path=None):
    p = Path(path) if path else Path(__file__).resolve().parent.parent / "languages" / "iso6393-catalog.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    return {row["iso6393"]: row for row in doc["languages"]}, doc


def parse_tag(tag):
    """Structural BCP 47 parse. Returns None for malformed tags (no silent repair)."""
    if not isinstance(tag, str):
        return None
    m = TAG_RE.fullmatch(tag.strip())
    if not m:
        return None
    return {"language": m.group(1).lower(), "script": (m.group(2) or "").title(),
            "region": (m.group(3) or "").upper()}


class LanguageRegistry:
    def __init__(self, catalog):
        self.catalog = catalog
        self.tags = {tag.lower(): iso for iso,row in catalog.items() for tag in row.get("tags",[])}

    def resolve(self, tag):
        parts = parse_tag(tag)
        if not parts:
            return None
        iso = self.tags.get(tag.strip().lower())
        if iso is None:
            iso = self.tags.get(parts["language"])
        if iso is None:
            iso = parts["language"] if len(parts["language"]) == 3 else PRIMARY_TO_ISO.get(parts["language"])
        return iso if iso in self.catalog else None

    def direction(self, tag):
        parts = parse_tag(tag)
        iso = self.resolve(tag)
        if iso is None:
            return "ltr"
        if parts and parts["script"]:
            return SCRIPT_DEFAULT_DIR.get(parts["script"], "ltr")
        return self.catalog[iso]["dir"]

    def is_rtl(self, tag):
        return self.direction(tag) == "rtl"

    def distinct_identities(self, tags):
        out = set()
        for t in tags:
            iso = self.resolve(t)
            if iso:
                out.add(iso)
        return out


class TranslationPolicy:
    """Never fabricates a translation. Human-reviewed store entries only."""

    def __init__(self, registry, capabilities=None, reviewed_store=None):
        self.registry = registry
        self.capabilities = capabilities or {}
        self.reviewed_store = reviewed_store or {}

    def request(self, text, source_tag, target_tag, source_revision=None):
        from .model import revision_of
        src = self.registry.resolve(source_tag)
        dst = self.registry.resolve(target_tag)
        base = {"status": "unavailable", "reason": "", "source_iso": src, "target_iso": dst,
                "is_translation": False, "original_preserved": True, "body": None,
                "provider": None, "reviewer_id": None, "source_revision": None}
        if not text or not text.strip():
            return dict(base, reason="empty_text")
        if src is None or dst is None:
            return dict(base, reason="unknown_identity")
        if src == dst:
            return dict(base, reason="same_language")
        cap = self.capabilities.get(dst)
        if not cap or not cap.get("enabled"):
            return dict(base, reason="target_not_enabled")
        if cap.get("provider") != "human" or not cap.get("reviewer_id"):
            return dict(base, reason="review_missing")
        rev = revision_of(text)
        if source_revision is not None and source_revision != rev:
            return dict(base, reason="stale_source_revision")
        entry = self.reviewed_store.get((src, dst, rev))
        if not entry:
            return dict(base, reason="no_reviewed_translation")
        if not isinstance(entry, dict) or entry.get("provider") != "human" or entry.get("reviewer_id") != cap.get("reviewer_id") or entry.get("source_revision") != rev or not isinstance(entry.get("body"),str) or not entry["body"].strip():
            return dict(base, reason="review_evidence_mismatch")
        return {"status": "ok", "reason": "", "source_iso": src, "target_iso": dst,
                "is_translation": True, "original_preserved": True, "body": entry["body"],
                "provider": "human", "reviewer_id": cap["reviewer_id"], "source_revision": rev}


LABELS = {
    "tr": {"original": "Orijinal", "translation": "Çeviri", "human": "insan onaylı",
           "unavailable": "Bu dil için onaylı çeviri yok; orijinal mesaj gösteriliyor."},
    "en": {"original": "Original", "translation": "Translation", "human": "human reviewed",
           "unavailable": "No reviewed translation for this language; showing the original."},
}


def label_set(ui_tag, registry):
    return LABELS.get({"tur":"tr","eng":"en"}.get(registry.resolve(ui_tag)), LABELS["tr"])


def render_blocks(message, translation_result, ui_tag, registry):
    """Original block always first and unmodified; translation block is labelled."""
    labels = label_set(ui_tag, registry)
    if message.is_deleted or message.held_for_review:
        return [{"kind":"notice","label":"Message unavailable","body":None,"iso":None,"dir":"auto"}]
    blocks = [{"kind": "original", "label": labels["original"], "body": message.original_body,
               "iso": message.original_iso, "dir": registry.direction(message.original_iso)}]
    if translation_result and translation_result.get("status") == "ok" and translation_result.get("source_revision") == message.revision and translation_result.get("source_iso") == message.original_iso and translation_result.get("provider") == "human" and translation_result.get("reviewer_id") and translation_result.get("body"):
        blocks.append({"kind": "translation",
                       "label": "%s (%s)" % (labels["translation"], labels["human"]),
                       "body": translation_result["body"], "iso": translation_result["target_iso"],
                       "dir": registry.direction(translation_result["target_iso"]),
                       "reviewer_id": translation_result["reviewer_id"],
                       "source_revision": translation_result["source_revision"]})
    else:
        blocks.append({"kind": "notice", "label": labels["unavailable"], "body": None,
                       "iso": None, "dir": "ltr"})
    return blocks
