#!/usr/bin/env python3
"""Q1 independent review checker for ISLAMGLOBAL (review/qwen-q1).

Standard library only. Read-only. No network. No production access.
Audits UI/content/feature manifests against the 181 distinct ISO 639-3
language-identity policy: variants and fallback never count as translation,
and human approval is never simulated (always reported as NOT RUN).

Statuses: PASS / FAIL / BLOCKED / NOT RUN (kept strictly separate).
License: MIT (see review/qwen-q1/LICENSE).
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

KIT_VERSION = "1.0.0"
PASS, FAIL, NOT_RUN, BLOCKED = "PASS", "FAIL", "NOT RUN", "BLOCKED"

ISO_RE = re.compile(r"^[a-z]{3}$")
TAG_RE = re.compile(
    r"^[A-Za-z]{2,3}(-[A-Za-z]{4})?(-([A-Za-z]{2}|[0-9]{3}))?"
    r"(-([A-Za-z0-9]{5,8}|[0-9][A-Za-z0-9]{3}))*$"
)
RTL_ISO = {"ara", "heb", "fas", "urd", "pus", "snd", "uig", "yid",
           "div", "arc", "ckb", "nqo"}
BIDI_BAD = re.compile("[\u202a-\u202e]")  # embedding/override controls
PH_RE = re.compile(
    r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}"
    r"|\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*[,}]"
    r"|%\(([A-Za-z_][A-Za-z0-9_]*)\)s|%[sd]"
)
MIME_EXT = {
    "audio/mpeg": {".mp3"}, "audio/mp4": {".m4a", ".mp4"},
    "audio/ogg": {".ogg", ".oga"}, "audio/wav": {".wav"},
    "application/pdf": {".pdf"}, "application/epub+zip": {".epub"},
    "text/html": {".html", ".htm"},
}
STRESS_WORDS = [
    "Donaudampfschifffahrtsgesellschaftskapit\u00e4nsm\u00fctzenabzeichen",
    "Cekoslovakyalilastiramadiklarimizdanmissinizcasina",
    "epajarjestelmallistyttamattomyydellansakaan",
]


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def schema_errors(inst, sch, root, path="$"):
    """Minimal JSON Schema draft-07 subset validator (stdlib only).

    Supported: $ref (local), type, enum, const, required, properties,
    additionalProperties (bool/schema), items, pattern, minLength,
    maxLength, minimum, maximum, minItems, maxItems.
    """
    errs = []
    if "$ref" in sch:
        ref = sch["$ref"]
        if not ref.startswith("#/"):
            return [path + ": unsupported $ref " + ref]
        node = root
        for part in ref[2:].split("/"):
            node = node[part]
        return schema_errors(inst, node, root, path)
    types = sch.get("type")
    if types:
        types = types if isinstance(types, list) else [types]

        def is_type(x, t):
            table = {
                "object": isinstance(x, dict), "array": isinstance(x, list),
                "string": isinstance(x, str),
                "integer": isinstance(x, int) and not isinstance(x, bool),
                "number": isinstance(x, (int, float)) and not isinstance(x, bool),
                "boolean": isinstance(x, bool), "null": x is None,
            }
            return table.get(t, False)

        if not any(is_type(inst, t) for t in types):
            return [path + ": expected type " + str(types)]
    if "enum" in sch and inst not in sch["enum"]:
        errs.append(path + ": value not in enum")
    if "const" in sch and inst != sch["const"]:
        errs.append(path + ": value != const " + str(sch["const"]))
    if isinstance(inst, str):
        if "pattern" in sch and not re.search(sch["pattern"], inst):
            errs.append(path + ": pattern mismatch")
        if "minLength" in sch and len(inst) < sch["minLength"]:
            errs.append(path + ": shorter than minLength")
        if "maxLength" in sch and len(inst) > sch["maxLength"]:
            errs.append(path + ": longer than maxLength")
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in sch and inst < sch["minimum"]:
            errs.append(path + ": below minimum")
        if "maximum" in sch and inst > sch["maximum"]:
            errs.append(path + ": above maximum")
    if isinstance(inst, list):
        if "minItems" in sch and len(inst) < sch["minItems"]:
            errs.append(path + ": fewer than minItems")
        if "maxItems" in sch and len(inst) > sch["maxItems"]:
            errs.append(path + ": more than maxItems")
        if "items" in sch:
            for i, item in enumerate(inst):
                errs += schema_errors(item, sch["items"], root,
                                      "%s[%d]" % (path, i))
    if isinstance(inst, dict):
        for req in sch.get("required", []):
            if req not in inst:
                errs.append(path + ": missing required '" + req + "'")
        props = sch.get("properties", {})
        for key, val in inst.items():
            if key in props:
                errs += schema_errors(val, props[key], root, path + "." + key)
        extra = sch.get("additionalProperties", True)
        if extra is False:
            for key in inst:
                if key not in props:
                    errs.append(path + ": additional property '" + key + "'")
        elif isinstance(extra, dict):
            for key in inst:
                if key not in props:
                    errs += schema_errors(inst[key], extra, root,
                                          path + "." + key)
    return errs


def placeholders(text):
    out, pos = [], 0
    for m in PH_RE.finditer(text):
        name = m.group(1) or m.group(2) or m.group(3)
        if name:
            out.append(name)
        else:
            pos += 1
            out.append("%%pos%d:%s" % (pos, m.group(0)[-1]))
    return sorted(out)


def add(checks, cid, title, status, category=None, details=""):
    row = {"id": cid, "title": title, "status": status, "details": details}
    if category:
        row["category"] = category
    checks.append(row)


def locale_path(base, ent, pattern):
    if ent.get("locale_file"):
        return (base / ent["locale_file"]).resolve()
    tags = ent.get("locales", [])
    if not tags:
        return None
    return (base / pattern.format(tag=tags[0])).resolve()


def classify_ui(ent, data, ref_keys, ref_data, not_recorded, fallback):
    if not_recorded:
        return BLOCKED, "UNKNOWN", "evidence not recorded in repo"
    if fallback:
        return FAIL, "FALLBACK", "declared fallback is not translation"
    if data is None:
        if fallback:
            return FAIL, "FALLBACK", "falls back to %s; fallback is not translation" % fallback
        return FAIL, "MISSING", "no locale bundle provided"
    if not isinstance(ref_data, dict) or not ref_data:
        return BLOCKED, "UNKNOWN", "reference bundle absent or empty"
    if not isinstance(data, dict):
        return FAIL, "INCONSISTENT", "locale bundle is not an object"
    if data is not ref_data:
        missing = set(ref_keys) - set(data.keys())
        if missing:
            return FAIL, "MISSING", "missing %d keys" % len(missing)
        for k in ref_keys:
            if k in data:
                if not isinstance(data[k], str) or not isinstance(ref_data[k], str) or placeholders(ref_data[k]) != placeholders(data[k]):
                    return FAIL, "INCONSISTENT", "placeholder mismatch at " + k
        if ent.get("iso6393") in RTL_ISO and ent.get("dir") != "rtl":
            return FAIL, "INCONSISTENT", "RTL dir not declared"
    return PASS, "TRANSLATED", "own bundle, keys and placeholders OK"


def parity(checks, manifest, name, ids_field, ref_iso, by_iso, partial_cat):
    if manifest is None:
        add(checks, "coverage.%s.all" % name, name + " parity", BLOCKED,
            details="manifest unavailable")
        return
    rows = {}
    duplicate = set()
    for r in manifest.get("languages", []):
        code = r.get("iso6393")
        if code in rows: duplicate.add(code)
        rows[code] = r
    if duplicate:
        add(checks, "coverage.%s.duplicate_rows" % name, name + " duplicate identity rows", FAIL, "INCONSISTENT", repr(sorted(duplicate)))
    ref_row = rows.get(ref_iso)
    ref_ids = set(ref_row.get(ids_field) or []) if ref_row else set()
    ref_valid = bool(ref_ids and ref_iso not in duplicate and ref_row.get("evidence_status") != "not_recorded" and not ref_row.get("fallback"))
    for iso in sorted(by_iso):
        row = rows.get(iso)
        cid = "coverage.%s.%s" % (name, iso)
        title = "%s coverage parity: %s" % (name, iso)
        if iso in duplicate:
            add(checks, cid, title, BLOCKED, "UNKNOWN", "duplicate identity evidence")
            continue
        if row is None or row.get("evidence_status") == "not_recorded" \
                or row.get(ids_field) is None:
            add(checks, cid, title, BLOCKED, "UNKNOWN",
                "no recorded evidence for this identity")
            continue
        if row.get("fallback"):
            add(checks, cid, title, FAIL, "FALLBACK",
                "fallback=%s is not translation" % row["fallback"])
            continue
        ids = set(row.get(ids_field) or [])
        if not ids:
            add(checks, cid, title, FAIL, "MISSING", "declared empty set")
            continue
        if not ref_valid:
            add(checks, cid, title, BLOCKED, "UNKNOWN", "reference coverage absent or invalid")
            continue
        missing = sorted(ref_ids - ids)
        if missing:
            cat = "MISSING" if name == "content" else partial_cat
            add(checks, cid, title, FAIL, cat, "missing ids: %s" % missing)
            continue
        cat = "TRANSLATED" if name == "content" else "PRESENT"
        add(checks, cid, title, PASS, cat,
            "%d/%d reference ids present" % (len(ids & ref_ids), len(ref_ids)))


def downloads(checks, feats):
    if feats is None:
        add(checks, "downloads.all", "Download/playback checks (C4)", BLOCKED,
            details="features manifest unavailable")
        return
    items = feats.get("downloads")
    if not items:
        add(checks, "downloads.all", "Download/playback checks (C4)", BLOCKED,
            details="no downloads section recorded")
        return
    insecure, bad_type, no_offline, no_alt = [], [], [], []
    for it in items:
        url = it.get("url", "")
        try:
            parsed = urlsplit(url)
            secure = parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password
            ext = Path(parsed.path).suffix.lower()
        except ValueError:
            secure, ext = False, ""
        if not secure:
            insecure.append(it.get("id"))
        allowed = MIME_EXT.get(it.get("declared_type", ""), set())
        if not allowed or ext not in allowed:
            bad_type.append(it.get("id"))
        if not it.get("offline_available") and not it.get("streaming_only_reason"):
            no_offline.append(it.get("id"))
        if not it.get("transcript_key") and not it.get("accessible_alternative"):
            no_alt.append(it.get("id"))
    add(checks, "downloads.secure_link", "C4 download links use https",
        FAIL if insecure else PASS, "INCONSISTENT" if insecure else None,
        ("insecure: %s" % insecure) if insecure else "all https (static check, no fetch)")
    add(checks, "downloads.file_type", "C4 declared type matches extension",
        FAIL if bad_type else PASS, "INCONSISTENT" if bad_type else None,
        ("mismatch: %s" % bad_type) if bad_type else "extension/type consistent")
    add(checks, "downloads.offline_option", "C4 offline option or explicit reason",
        FAIL if no_offline else PASS, "MISSING" if no_offline else None,
        ("missing: %s" % no_offline) if no_offline else "offline or reason declared")
    add(checks, "downloads.accessible_alternative",
        "C4 transcript/accessible alternative declared",
        FAIL if no_alt else PASS, "MISSING" if no_alt else None,
        ("missing: %s" % no_alt) if no_alt else
        "alternatives declared; on-device listening remains a manual NOT RUN scenario")


def manual(checks, kit_dir):
    p = kit_dir / "scenarios" / "manual.scenarios.json"
    if not p.is_file():
        add(checks, "manual.all", "Manual scenarios", BLOCKED,
            details="scenario file missing")
        return
    for sc in load_json(p).get("scenarios", []):
        add(checks, "manual." + sc["id"], sc["title"], NOT_RUN, "HUMAN_REQUIRED",
            "requires: %s; %s" % (sc.get("requires", "human"), sc.get("note", "")))


def audit(cfg, cfg_path, kit_dir):
    checks, advisories, hashes = [], [], {}
    base = Path(cfg_path).resolve().parent

    def read_manifest(key, cid, title):
        rel = cfg.get(key)
        if not rel:
            add(checks, cid, title, BLOCKED, details="input path not configured")
            return None
        p = (base / rel).resolve()
        if not p.is_file():
            add(checks, cid, title, BLOCKED, details="file not found: " + str(p))
            return None
        try:
            data = load_json(p)
        except Exception as exc:
            add(checks, cid, title, BLOCKED, details="invalid JSON: %s" % exc)
            return None
        hashes[key] = {"path": str(p), "sha256": sha256_file(p)}
        return data

    ui = read_manifest("ui_manifest", "schema.ui", "UI manifest schema")
    content = read_manifest("content_manifest", "schema.content",
                          "Content manifest schema")
    feats = read_manifest("features_manifest", "schema.features",
                        "Feature manifest schema")
    schema_doc = load_json(kit_dir / "schemas" / "manifest.schema.json")
    for data, kind, cid in ((ui, "ui_manifest", "schema.ui"),
                            (content, "content_manifest", "schema.content"),
                            (feats, "features_manifest", "schema.features")):
        if data is None:
            continue
        errs = schema_errors(data, schema_doc["definitions"][kind], schema_doc)
        checks[:] = [c for c in checks if c["id"] != cid]
        add(checks, cid, kind + " schema", FAIL if errs else PASS,
            details="; ".join(errs[:8]) if errs else "schema subset OK")
        if errs:
            if cid == "schema.ui": ui = None
            elif cid == "schema.content": content = None
            else: feats = None
    if ui is None:
        add(checks, "identity.all", "Identity checks", BLOCKED,
            details="UI manifest unavailable")
        return finish_report(cfg, cfg_path, checks, advisories, hashes)

    ref_tag = cfg.get("reference_locale", "en")
    ref_iso = None
    invalid_iso, invalid_tags, dup_iso, by_iso = [], [], [], {}
    locale_owners = {}
    conflicting_tags = set()
    for ent in ui.get("languages", []):
        iso = ent.get("iso6393", "")
        if not ISO_RE.match(iso):
            invalid_iso.append(iso)
        for tag in ent.get("locales", []):
            if not TAG_RE.match(tag):
                invalid_tags.append(tag)
            if tag.lower() in locale_owners and locale_owners[tag.lower()] != iso:
                conflicting_tags.add(tag.lower())
            locale_owners[tag.lower()] = iso
        if not ISO_RE.match(iso):
            continue
        if iso in by_iso:
            dup_iso.append(iso)
            by_iso[iso]["locales"] = sorted(
                set(by_iso[iso].get("locales", []) + ent.get("locales", [])))
            continue
        by_iso[iso] = dict(ent)
        if ref_tag in ent.get("locales", []):
            ref_iso = iso
    add(checks, "identity.invalid_iso", "ISO 639-3 structural validity",
        FAIL if invalid_iso else PASS,
        details=("invalid: %s" % invalid_iso) if invalid_iso else "all 3-letter")
    add(checks, "identity.invalid_locale_tags", "BCP 47 structural validity",
        FAIL if invalid_tags else PASS,
        details=("invalid: %s" % invalid_tags) if invalid_tags else "all parse")
    add(checks, "identity.duplicate_iso", "Variant inflation (duplicate identity)",
        FAIL if dup_iso else PASS,
        details=("duplicate identity entries: %s (variants must live inside one "
                 "identity, not as new entries)" % sorted(set(dup_iso)))
        if dup_iso else "one entry per identity")
    if conflicting_tags:
        add(checks, "identity.conflicting_locale_tags", "Locale tags assigned to multiple identities", FAIL, "INCONSISTENT", repr(sorted(conflicting_tags)))
    expected = int(cfg.get("expected_language_count", 181))
    add(checks, "identity.expected_count",
        "Distinct identity count vs target (%d)" % expected,
        PASS if len(by_iso) == expected else FAIL,
        details="%d distinct valid identities declared (sample input is a subset)"
        % len(by_iso))
    reg = cfg.get("iso_registry_file")
    if reg and (base / reg).is_file():
        registry = set(load_json(base / reg))
        unknown = sorted(i for i in by_iso if i not in registry)
        add(checks, "identity.iso_registry", "ISO 639-3 registry membership",
            FAIL if unknown else PASS, details="unknown: %s" % unknown)
    else:
        add(checks, "identity.iso_registry", "ISO 639-3 registry membership",
            BLOCKED, details="no registry input; structural checks only, "
            "membership unverified (provide iso_registry_file)")

    pattern = cfg.get("locale_file_pattern", "locales/{tag}.json")
    ref_data, ref_keys = None, []
    if ref_iso:
        rp = locale_path(base, by_iso[ref_iso], pattern)
        if rp and rp.is_file():
            ref_data = load_json(rp)
            ref_keys = sorted(ref_data.keys())
            hashes["reference_locale"] = {"path": str(rp), "sha256": sha256_file(rp)}
    if ref_data is None:
        add(checks, "locale.reference", "Reference locale bundle", BLOCKED,
            details="reference locale file unavailable")

    bidi_hits, nfc_hits, expansion = [], [], []
    inspected = 0
    hard = float(cfg.get("max_expansion_ratio", 10.0))
    soft = float(cfg.get("expansion_advisory_ratio", 3.0))
    worst, scanned = 0.0, 0
    for iso in sorted(by_iso):
        ent = by_iso[iso]
        not_recorded = ent.get("evidence_status") == "not_recorded"
        fallback = ent.get("fallback")
        lp = locale_path(base, ent, pattern)
        data = None
        if not_recorded:
            add(checks, "keys." + iso, "UI keys: " + iso, BLOCKED, "UNKNOWN",
                "evidence_status=not_recorded in manifest")
            add(checks, "placeholders." + iso, "Placeholders: " + iso, BLOCKED,
                "UNKNOWN", "evidence_status=not_recorded in manifest")
        elif lp is None or not lp.is_file():
            cat = "FALLBACK" if fallback else "MISSING"
            why = "locale file absent; fallback=%s declared" % fallback
            add(checks, "keys." + iso, "UI keys: " + iso, BLOCKED, cat, why)
            add(checks, "placeholders." + iso, "Placeholders: " + iso, BLOCKED, cat, why)
        else:
            try:
                data = load_json(lp)
                hashes["locale." + iso] = {"path": str(lp), "sha256": sha256_file(lp)}
            except Exception as exc:
                add(checks, "keys." + iso, "UI keys: " + iso, BLOCKED,
                    details="invalid JSON: %s" % exc)
        if isinstance(data, dict):
            inspected += 1
            for k, v in data.items():
                if isinstance(v, str):
                    if BIDI_BAD.search(v): bidi_hits.append("%s:%s" % (iso, k))
                    if unicodedata.normalize("NFC", v) != v: nfc_hits.append("%s:%s" % (iso, k))
        if isinstance(data, dict) and isinstance(ref_data, dict) and iso != ref_iso:
            scanned += 1
            missing = sorted(set(ref_keys) - set(data.keys()))
            extra = sorted(set(data.keys()) - set(ref_keys))
            if extra:
                advisories.append("%s: extra keys %s" % (iso, extra))
            add(checks, "keys." + iso, "UI keys: " + iso,
                FAIL if missing else PASS, "MISSING" if missing else None,
                ("missing keys: %s" % missing) if missing else
                "%d/%d reference keys present" % (len(ref_keys), len(ref_keys)))
            ph_bad = [k for k in ref_keys if k in data and (not isinstance(data[k], str) or not isinstance(ref_data[k], str)
                      or placeholders(ref_data[k]) != placeholders(data[k]))]
            add(checks, "placeholders." + iso, "Placeholders: " + iso,
                FAIL if ph_bad else PASS, "INCONSISTENT" if ph_bad else None,
                ("mismatch: %s" % ph_bad) if ph_bad else "placeholder sets match")
            for k, v in data.items():
                if isinstance(v, str):
                    if k in ref_data and isinstance(ref_data[k], str) and ref_data[k]:
                        ratio = len(v) / max(1, len(ref_data[k]))
                        worst = max(worst, ratio)
                        if ratio > soft:
                            expansion.append("%s:%s x%.1f" % (iso, k, ratio))
        if iso in RTL_ISO and not not_recorded:
            ok = ent.get("dir") == "rtl"
            add(checks, "rtl.dir." + iso, "RTL direction declared: " + iso,
                PASS if ok else FAIL, None if ok else "INCONSISTENT",
                "dir=%s" % ent.get("dir"))
        if iso != ref_iso:
            add(checks, "approval." + iso, "Human approval: " + iso, NOT_RUN,
                "HUMAN_APPROVAL",
                "declared human_approval=%s; kit never verifies or simulates "
                "human/scholarly approval; locale SHA-256 recorded, any revision "
                "invalidates prior approval evidence (B1)" % ent.get("human_approval"))
        st, cat, why = classify_ui(ent, data, ref_keys, ref_data, not_recorded, fallback)
        add(checks, "coverage.ui." + iso, "UI coverage parity: " + iso, st, cat, why)

    add(checks, "rtl.bidi_controls", "No dangerous bidi overrides in bundles",
        FAIL if bidi_hits else (PASS if inspected else BLOCKED), "INCONSISTENT" if bidi_hits else (None if inspected else "UNKNOWN"),
        ("hits: %s" % bidi_hits) if bidi_hits else "no U+202A..U+202E found")
    add(checks, "unicode.nfc", "Diacritic integrity (NFC normalization)",
        FAIL if nfc_hits else (PASS if inspected else BLOCKED), "INCONSISTENT" if nfc_hits else (None if inspected else "UNKNOWN"),
        ("non-NFC values: %s" % nfc_hits) if nfc_hits else "all values NFC")
    comps = (ui.get("layout") or {}).get("constrained_components", [])
    if not comps:
        add(checks, "layout.overflow_policy",
            "Constrained components declare overflow policy", BLOCKED, "UNKNOWN",
            "no layout evidence recorded")
    else:
        bad = [c.get("id") for c in comps if c.get("overflow_policy") not in
               ("ellipsis", "wrap", "scroll", "marquee")]
        add(checks, "layout.overflow_policy",
            "Constrained components declare overflow policy",
            FAIL if bad else PASS,
            details=("missing/invalid policy: %s" % bad) if bad else
            "%d components declare policy" % len(comps))
    if scanned == 0:
        add(checks, "layout.expansion", "Translation expansion within hard limit",
            BLOCKED, "UNKNOWN", "no non-reference locale bundles scanned")
    else:
        add(checks, "layout.expansion",
            "Translation expansion within hard limit x%.1f" % hard,
            FAIL if worst > hard else PASS,
            details="worst ratio x%.1f; stress words for visual/browser checks: %s"
            % (worst, " | ".join(STRESS_WORDS)))
    if expansion:
        advisories.append("expansion > x%.1f (layout review): %s" % (soft, expansion))

    parity(checks, content, "content", "content_ids", ref_iso, by_iso, "MISSING")
    parity(checks, feats, "features", "feature_ids", ref_iso, by_iso, "INCONSISTENT")
    downloads(checks, feats)
    manual(checks, kit_dir)
    return finish_report(cfg, cfg_path, checks, advisories, hashes)


def finish_report(cfg, cfg_path, checks, advisories, hashes):
    checks.sort(key=lambda c: c["id"])
    summary = {s: 0 for s in (PASS, FAIL, NOT_RUN, BLOCKED)}
    cats = {}
    for c in checks:
        summary[c["status"]] += 1
        if c.get("category"):
            cats[c["category"]] = cats.get(c["category"], 0) + 1
    return {
        "kit": "qwen-q1", "version": KIT_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "target": cfg.get("target_label", "unlabelled"),
        "config": str(Path(cfg_path).resolve()),
        "input_hashes": hashes, "summary": summary, "categories": cats,
        "advisories": advisories, "checks": checks,
        "release_approved": False,
        "disclaimer": "Synthetic/configured inputs only. No production access, "
        "no publication, no store approval, no scholarly approval, no claim of "
        "100% correctness. Human approval is never simulated.",
    }


def self_test(report, expected_path):
    exp = load_json(expected_path).get("checks", {})
    lines, ok, seen = [], True, set()
    for c in report["checks"]:
        seen.add(c["id"])
        want = exp.get(c["id"])
        if want is None:
            ok = False
            lines.append("MISMATCH %s: no expectation defined" % c["id"])
            continue
        good = c["status"] == want["status"]
        if "category" in want:
            good = good and c.get("category") == want["category"]
        if not good:
            ok = False
            lines.append("MISMATCH %s: got %s/%s want %s/%s" % (
                c["id"], c["status"], c.get("category"),
                want["status"], want.get("category")))
    for cid in exp:
        if cid not in seen:
            ok = False
            lines.append("MISMATCH %s: expected but not produced" % cid)
    return ok, lines


def write_md(report, path):
    lines = ["# Q1 review report", "", "Target: `%s`" % report["target"],
             "Generated: %s" % report["generated_at_utc"], "",
             "| Status | Count |", "|---|---|"]
    for s, n in report["summary"].items():
        lines.append("| %s | %d |" % (s, n))
    lines += ["", "| ID | Status | Category | Details |", "|---|---|---|---|"]
    for c in report["checks"]:
        lines.append("| %s | %s | %s | %s |" % (
            c["id"], c["status"], c.get("category", "-"),
            c["details"].replace("|", "/")))
    if report["advisories"]:
        lines += ["", "## Advisories"] + ["- " + a for a in report["advisories"]]
    lines += ["", report["disclaimer"]]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Q1 independent manifest/coverage audit")
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", default="out/report.json")
    ap.add_argument("--md", default=None)
    ap.add_argument("--release-gate", action="store_true", help="Fail closed: independent approval cannot be supplied by this kit")
    ap.add_argument("--self-test", dest="self_test", default=None,
                    help="expected-results JSON; exit 0 only if all match")
    args = ap.parse_args()
    if args.release_gate and args.self_test:
        ap.error("--release-gate cannot be combined with fixture --self-test")
    kit_dir = Path(__file__).resolve().parent
    try:
        cfg = load_json(args.config)
    except Exception as exc:
        print("BLOCKED config: %s" % exc)
        return 2
    report = audit(cfg, args.config, kit_dir)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    if args.md:
        Path(args.md).parent.mkdir(parents=True, exist_ok=True)
        write_md(report, args.md)
    print("qwen-q1 v%s  target=%s" % (KIT_VERSION, report["target"]))
    for c in report["checks"]:
        print("%-8s %-38s %s" % (c["status"], c["id"],
                                 ("[" + c["category"] + "]") if c.get("category") else ""))
    print("SUMMARY " + "  ".join("%s=%d" % (s, n) for s, n in report["summary"].items()))
    print("CATEGORIES " + json.dumps(report["categories"], sort_keys=True))
    for a in report["advisories"]:
        print("ADVISORY " + a)
    print("report: %s" % out)
    if args.self_test:
        ok, lines = self_test(report, args.self_test)
        for ln in lines:
            print(ln)
        print("SELF-TEST: %s (%d checks vs expectations)" %
              ("PASS" if ok else "FAIL", len(report["checks"])))
        return 0 if ok else 2
    if args.release_gate:
        print("BLOCKED: this review kit cannot establish independent release approval")
        return 3
    return 1 if report["summary"][FAIL] else 0


if __name__ == "__main__":
    sys.exit(main())
