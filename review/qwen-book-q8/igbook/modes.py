"""Dort bagimsiz kullanim bicimi: digital / download / print / listen."""
import os
from . import probes
from .hashing import file_facts
from .rights import evaluate as rights_gates
from .safepath import resolve_inside
from .status import BLOCKED, FAIL, NOT_RUN, PASS, Gate
DEFAULTS = {"ppi_tolerance": 1.0, "pt_tolerance": 0.6, "duration_tolerance": 0.02,
            "chapter_gap_ms": 1500, "zip_max_entry_mib": 32, "zip_max_total_mib": 64,
            "required_ppi": 300, "allow_upscale": False, "require_font_embedding": True}
DIGITAL_FORMATS = ("html", "epub", "pdf")
AUDIO_FORMATS = ("wav", "mp3")
def primary(tag):
    return (tag or "").split("-")[0].lower()
def common_gates(asset, edition, work, root, registry, now, cfg):
    g = []
    if work is None:
        g.append(Gate("work", FAIL, "WORK_MISSING"))
    if edition is None:
        g.append(Gate("edition", FAIL, "EDITION_MISSING"))
        return g, None, None
    if work is not None and edition["work_id"] != work["work_id"]:
        g.append(Gate("edition", FAIL, "EDITION_WORK_LINK_MISMATCH"))
    g.append(Gate("volume", PASS) if asset["volume_id"] in
             [v["volume_id"] for v in edition["volumes"]]
             else Gate("volume", FAIL, "VOLUME_MISSING"))
    g.append(Gate("language", PASS) if asset["language"] == edition["language"]
             else Gate("language", FAIL, "ASSET_EDITION_LANGUAGE_MISMATCH"))
    if registry is None:
        g.append(Gate("language_registry", BLOCKED, "LANGUAGE_REGISTRY_MISSING"))
    elif asset["language"]["bcp47"].lower() not in registry["by_tag"]:
        g.append(Gate("language_registry", FAIL, "LANGUAGE_NOT_IN_CANONICAL_REGISTRY"))
    else:
        reg = registry["by_tag"][asset["language"]["bcp47"].lower()]
        g.append(Gate("language_registry", PASS) if all(reg.get(k) == asset["language"].get(k) for k in ("direction", "iso639_3", "script"))
                 else Gate("language_registry", FAIL, "REGISTRY_LANGUAGE_IDENTITY_MISMATCH"))
    if asset.get("catalog_only") or not asset.get("path"):
        g.append(Gate("file", BLOCKED, "CATALOG_ONLY_NO_FILE"))
        return g, None, None
    target, reasons = resolve_inside(root, asset["path"])
    if reasons:
        g.append(Gate("path", FAIL, ",".join(reasons)))
        return g, None, None
    g.append(Gate("path", PASS))
    if not target or not os.path.isfile(target):
        g.append(Gate("file", BLOCKED, "FILE_MISSING"))
        return g, None, None
    ff = file_facts(target)
    g.append(Gate("file", PASS, "", ff))
    if not asset.get("declared_sha256"):
        g.append(Gate("sha256", FAIL, "SHA256_NOT_DECLARED"))
    elif asset["declared_sha256"] != ff["sha256"]:
        g.append(Gate("sha256", FAIL, "SHA256_MISMATCH",
                      {"declared": asset["declared_sha256"], "actual": ff["sha256"]}))
    else:
        g.append(Gate("sha256", PASS))
    if asset.get("declared_bytes") is None:
        g.append(Gate("size", FAIL, "SIZE_NOT_DECLARED"))
    elif asset["declared_bytes"] != ff["bytes"]:
        g.append(Gate("size", FAIL, "SIZE_MISMATCH",
                      {"declared": asset["declared_bytes"], "actual": ff["bytes"]}))
    else:
        g.append(Gate("size", PASS))
    fmt, mime = probes.sniff(target)
    g.append(Gate("format", PASS) if fmt == asset["format"]
             else Gate("format", FAIL, "FORMAT_MISMATCH", {"declared": asset["format"], "actual": fmt}))
    g.append(Gate("mime", PASS) if mime == asset["declared_mime"]
             else Gate("mime", FAIL, "MIME_MISMATCH", {"declared": asset["declared_mime"], "actual": mime}))
    g.append(Gate("version", PASS) if asset.get("version") else Gate("version", FAIL, "VERSION_MISSING"))
    if fmt == "epub":
        facts = probes.epub_probe(target, int(cfg["zip_max_total_mib"]) << 20,
                                  int(cfg["zip_max_entry_mib"]) << 20)
    else:
        facts = probes.probe(target, fmt or asset["format"])
    for reason in facts.get("reasons", []):
        g.append(Gate("structure", FAIL, reason))
    if not facts.get("reasons"):
        g.append(Gate("structure", PASS))
    g += rights_gates(edition, asset["mode"], now)
    return g, facts, ff
def digital_gates(asset, facts):
    if asset["format"] not in DIGITAL_FORMATS:
        return [Gate("digital_format", FAIL, "DIGITAL_FORMAT_UNSUPPORTED")]
    if facts is None:
        return [Gate("digital", BLOCKED, "NO_FILE_TO_READ")]
    g = []
    ch = facts.get("chapters") or []
    if not ch:
        g.append(Gate("chapters", FAIL, "CHAPTER_NAVIGATION_MISSING"))
    else:
        g.append(Gate("chapters", PASS, "", {"count": len(ch)}))
        dec = asset.get("chapters") or []
        if dec and len(dec) != len(ch):
            g.append(Gate("chapters", FAIL, "CHAPTER_COUNT_MISMATCH",
                          {"declared": len(dec), "actual": len(ch)}))
    lang = (facts.get("languages") or [None])[0] if facts.get("languages") else facts.get("html_lang")
    if lang is None:
        g.append(Gate("content_language", FAIL, "CONTENT_LANGUAGE_MISSING"))
    elif primary(lang) != primary(asset["language"]["bcp47"]):
        g.append(Gate("content_language", FAIL, "LANGUAGE_MISMATCH",
                      {"declared": asset["language"]["bcp47"], "content": lang}))
    else:
        g.append(Gate("content_language", PASS))
    if asset["format"] in ("html", "epub"):
        d = facts.get("direction") if asset["format"] == "epub" else facts.get("html_dir")
        if d is None:
            g.append(Gate("direction", FAIL, "WRITING_DIRECTION_MISSING"))
        elif d != asset["language"]["direction"]:
            g.append(Gate("direction", FAIL, "WRITING_DIRECTION_MISMATCH",
                          {"declared": asset["language"]["direction"], "content": d}))
        else:
            g.append(Gate("direction", PASS))
    if asset["format"] == "pdf":
        g.append(Gate("accessible_text", NOT_RUN, "PDF_TEXT_LAYER_NOT_EXTRACTED_LOCALLY"))
    elif asset["format"] == "html":
        ok = facts.get("utf8") and facts.get("unicode_nfc") and not facts.get("images_missing_alt")
        g.append(Gate("accessible_text", PASS, "", {"text_chars": facts.get("text_chars")}) if ok
                 else Gate("accessible_text", FAIL, "ACCESSIBLE_TEXT_REQUIREMENTS_UNMET"))
    else:
        g.append(Gate("accessible_text", PASS) if facts.get("nav_found") and ch
                 else Gate("accessible_text", FAIL, "EPUB_NAV_OR_HEADINGS_MISSING"))
    return g
def download_gates(asset, ff):
    if ff is None:
        return [Gate("download", BLOCKED, "NO_REAL_FILE")]
    return [Gate("download", PASS, "", {"bytes": ff["bytes"], "sha256": ff["sha256"],
                                        "version": asset.get("version"),
                                        "mime": asset.get("declared_mime")})]
def print_gates(asset, edition, facts, cfg):
    if asset["format"] != "pdf":
        return [Gate("print_format", FAIL, "PRINT_REQUIRES_PDF")]
    if facts is None:
        return [Gate("print", BLOCKED, "NO_FILE_TO_MEASURE")]
    spec = asset.get("print")
    if not spec:
        return [Gate("print_spec", FAIL, "PRINT_SPEC_MISSING")]
    g = []
    if facts.get("confidence") != "high":
        g.append(Gate("print_structure", BLOCKED, "PDF_STRUCTURE_NOT_VERIFIABLE"))
    pages = facts.get("pages") or []
    ww = (spec["trim_mm"][0] + 2 * spec["bleed_mm"]) * 72.0 / 25.4
    wh = (spec["trim_mm"][1] + 2 * spec["bleed_mm"]) * 72.0 / 25.4
    bad = [p["object"] for p in pages if p["width_pt"] is None
           or abs(p["width_pt"] - ww) > cfg["pt_tolerance"]
           or abs(p["height_pt"] - wh) > cfg["pt_tolerance"]]
    if not pages:
        g.append(Gate("trim_bleed", BLOCKED, "NO_PAGE_BOX_MEASURED"))
    elif bad:
        g.append(Gate("trim_bleed", FAIL, "TRIM_OR_BLEED_MISMATCH", {"pages": bad}))
    else:
        g.append(Gate("trim_bleed", PASS, "",
                      {"media_pt": [pages[0]["width_pt"], pages[0]["height_pt"]]}))
    actual = facts.get("page_count_actual") or 0
    declared = asset.get("declared_page_count")
    if declared is None:
        for v in edition["volumes"]:
            if v["volume_id"] == asset["volume_id"]:
                declared = v["page_count"]
    if declared is not None and actual != declared:
        g.append(Gate("page_order", FAIL, "PAGE_COUNT_MISMATCH",
                      {"declared": declared, "actual": actual}))
    elif spec["page_order"] == "signatures":
        size = spec.get("signature_size") or 16
        g.append(Gate("page_order", PASS) if actual % size == 0
                 else Gate("page_order", FAIL, "SIGNATURE_PAGE_COUNT_INVALID",
                           {"pages": actual, "signature": size}))
    else:
        g.append(Gate("page_order", PASS, "", {"pages": actual}))
    fonts = facts.get("fonts") or []
    req = True
    if not fonts:
        g.append(Gate("fonts", BLOCKED if req else NOT_RUN, "NO_FONT_FOUND_IN_PDF"))
    elif req and any(not f["embedded"] for f in fonts):
        g.append(Gate("fonts", FAIL, "PRINT_FONTS_NOT_EMBEDDED",
                      {"fonts": [f["base_font"] for f in fonts if not f["embedded"]]}))
    else:
        g.append(Gate("fonts", PASS))
    need = max(300, cfg["required_ppi"], spec["required_ppi"])
    eff = facts.get("min_effective_ppi")
    if eff is None:
        g.append(Gate("resolution", BLOCKED, "SCAN_RESOLUTION_NOT_MEASURABLE"))
    elif eff < need - cfg["ppi_tolerance"]:
        g.append(Gate("resolution", FAIL, "PRINT_RESOLUTION_BELOW_REQUIRED",
                      {"effective_ppi": eff, "required_ppi": need}))
    else:
        g.append(Gate("resolution", PASS, "", {"effective_ppi": eff}))
    native = asset.get("native_capture_ppi")
    if native is None:
        g.append(Gate("native_resolution", FAIL, "NATIVE_CAPTURE_PPI_NOT_DECLARED"))
    elif asset.get("upscaled"):
        g.append(Gate("native_resolution", FAIL, "UPSCALE_NOT_NATIVE_RESOLUTION",
                      {"native_ppi": native, "effective_ppi": eff}))
    elif native < need:
        g.append(Gate("native_resolution", FAIL, "NATIVE_CAPTURE_BELOW_REQUIRED",
                      {"native_ppi": native, "required_ppi": need}))
    else:
        g.append(Gate("native_resolution", PASS, "", {"native_ppi": native}))
    return g
def listen_gates(asset, edition, facts, text_sha, cfg):
    if asset["format"] not in AUDIO_FORMATS:
        return [Gate("listen_format", FAIL, "LISTEN_REQUIRES_AUDIO")]
    if facts is None:
        return [Gate("listen", BLOCKED, "NO_AUDIO_FILE")]
    spec = asset.get("audio")
    if not spec:
        return [Gate("audio_spec", FAIL, "AUDIO_SPEC_MISSING")]
    g = []
    dur = facts.get("duration_ms")
    if not dur:
        g.append(Gate("duration", FAIL, "AUDIO_DURATION_UNKNOWN"))
    else:
        g.append(Gate("duration", PASS, "", {"duration_ms": dur}))
        dec = spec.get("declared_duration_ms")
        if dec is not None and abs(dec - dur) > max(250, dur * cfg["duration_tolerance"]):
            g.append(Gate("duration", FAIL, "AUDIO_DURATION_MISMATCH",
                          {"declared_ms": dec, "actual_ms": dur}))
    if spec["source_edition_id"] != edition["edition_id"]:
        g.append(Gate("audio_edition", FAIL, "AUDIO_EDITION_MISMATCH",
                      {"declared": spec["source_edition_id"], "edition": edition["edition_id"]}))
    elif text_sha is None:
        g.append(Gate("audio_edition", BLOCKED, "TEXT_EDITION_SHA_UNAVAILABLE"))
    elif spec.get("source_edition_sha256") != text_sha:
        g.append(Gate("audio_edition", FAIL, "AUDIO_SOURCE_SHA_MISMATCH"))
    else:
        g.append(Gate("audio_edition", PASS))
    chs = asset.get("chapters") or []
    if not chs:
        g.append(Gate("audio_index", FAIL, "AUDIO_CHAPTER_INDEX_MISSING"))
    else:
        probs, prev = [], None
        for i, c in enumerate(chs):
            s, e = c.get("start_ms"), c.get("end_ms")
            if s is None or e is None:
                probs.append("INDEX_BOUNDS_MISSING:" + c["chapter_id"])
                continue
            if e <= s:
                probs.append("INDEX_NON_MONOTONIC:" + c["chapter_id"])
            if dur and e > dur + 250:
                probs.append("INDEX_BEYOND_DURATION:" + c["chapter_id"])
            if prev is not None:
                if s < prev:
                    probs.append("INDEX_OVERLAP:" + c["chapter_id"])
                elif s - prev > cfg["chapter_gap_ms"]:
                    probs.append("INDEX_GAP:" + c["chapter_id"])
            if i == 0 and s > 500:
                probs.append("INDEX_LATE_START:" + c["chapter_id"])
            prev = e
        g.append(Gate("audio_index", FAIL, "AUDIO_CHAPTER_INDEX_INVALID", probs) if probs
                 else Gate("audio_index", PASS, "", {"chapters": len(chs)}))
    rv = spec["native_review"]
    if rv["status"] != "verified":
        g.append(Gate("native_review", FAIL, "AUDIO_NATIVE_REVIEW_" + rv["status"].upper()))
    elif not rv.get("reviewer") or not rv.get("reviewed_at"):
        g.append(Gate("native_review", FAIL, "AUDIO_NATIVE_REVIEW_RECORD_INCOMPLETE"))
    elif primary(rv.get("reviewer_native_language")) != primary(edition["language"]["bcp47"]):
        g.append(Gate("native_review", FAIL, "AUDIO_REVIEWER_NOT_NATIVE_SPEAKER",
                      {"reviewer_language": rv.get("reviewer_native_language"),
                       "edition_language": edition["language"]["bcp47"]}))
    else:
        g.append(Gate("native_review", PASS, "", {"synthetic": bool(rv.get("synthetic"))}))
    return g
