#!/usr/bin/env python3
"""Q1 read-only adapter: real ISLAMGLOBAL inventory -> kit manifests.

Reads (from a LOCAL checkout, never from the network):
  portfolio/islamglobal-language-target.json   (target count, baseline locales)
  deploy/holding-20261230/language-gaps.json   (ISO 639-3 identity rows)
and emits ui/content/features manifests conforming to
schemas/manifest.schema.json. Evidence that the repo does not record is
emitted as evidence_status=not_recorded, which the checker reports as
BLOCKED (UNKNOWN) - never as PASS, never as fabricated approval.

--self-test runs the conversion against bundled SYNTHETIC STRUCTURAL
REPLICAS (fixtures/repo-replica/) that mirror the observed public file
formats; replicas are not copies of repo data. License: MIT.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

KIT_VERSION = "1.0.0"
# Factual BCP 47 -> ISO 639-3 code mappings for the observed baseline set.
BASELINE_BCP47_TO_ISO = {
    "tr": "tur", "en": "eng", "es": "spa", "ar": "ara", "fr": "fra",
    "de": "deu", "pt": "por", "ru": "rus", "zh-Hans": "zho", "zh-Hant": "zho",
    "hi": "hin", "bn": "ben", "ur": "urd", "id": "ind", "ms": "msa",
    "fil": "fil", "ja": "jpn", "ko": "kor", "it": "ita", "nl": "nld",
    "pl": "pol", "fa": "fas", "sw": "swa", "vi": "vie", "th": "tha",
    "ta": "tam", "te": "tel", "pa": "pan", "ha": "hau", "am": "amh",
    "so": "som", "uz": "uzb", "uk": "ukr",
}
RTL_ISO = {"ara", "heb", "fas", "urd", "pus", "snd", "uig", "yid",
           "div", "arc", "ckb", "nqo"}
TARGET_REL = "portfolio/islamglobal-language-target.json"
GAPS_REL = "deploy/holding-20261230/language-gaps.json"


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def convert(root, out_dir):
    root, out_dir = Path(root), Path(out_dir)
    notes, sources = [], []
    tp, gp = root / TARGET_REL, root / GAPS_REL
    if not tp.is_file() or not gp.is_file():
        print("BLOCKED adapter: missing input(s): %s%s" % (
            "" if tp.is_file() else TARGET_REL + " ",
            "" if gp.is_file() else GAPS_REL))
        return 2
    target = json.loads(tp.read_text(encoding="utf-8"))
    gaps = json.loads(gp.read_text(encoding="utf-8"))
    for p in (tp, gp):
        sources.append({"path": str(p), "sha256": sha256_file(p)})
    iso_to_locales = {}
    for tag in target.get("baseline_locale_codes", []):
        iso = BASELINE_BCP47_TO_ISO.get(tag)
        if iso:
            iso_to_locales.setdefault(iso, []).append(tag)
        else:
            notes.append("unmapped baseline tag: " + tag)
    rows = gaps.get("rows", [])
    languages, content_rows, feature_rows, seen = [], [], [], set()
    for row in rows:
        iso = row.get("iso6393", "")
        if iso in seen:
            notes.append("duplicate iso row: " + iso)
            continue
        seen.add(iso)
        languages.append({"iso6393": iso,
                          "locales": sorted(iso_to_locales.get(iso, [])),
                          "dir": "rtl" if iso in RTL_ISO else "ltr",
                          "human_approval": False,
                          "evidence_status": "not_recorded"})
        content_rows.append({"iso6393": iso, "content_ids": None,
                             "evidence_status": "not_recorded"})
        feature_rows.append({"iso6393": iso, "feature_ids": None,
                             "evidence_status": "not_recorded"})
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    common = {"schema_version": "1.0", "generated_at": stamp,
              "reference_locale": (target.get("baseline_locale_codes") or ["tr"])[0],
              "source_files": sources, "adapter_notes": notes}
    ui = dict(common, manifest_type="ui",
              expected_language_count=int(target.get("language_target", 181)),
              languages=languages, layout={"constrained_components": []})
    content = dict(common, manifest_type="content", languages=content_rows)
    features = dict(common, manifest_type="features", languages=feature_rows)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, doc in (("ui", ui), ("content", content), ("features", features)):
        p = out_dir / ("adapter-%s.json" % name)
        p.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("wrote %s (%d identities)" % (p, len(languages)))
    declared = int(gaps.get("counts", {}).get("target_iso_identities", -1))
    print("identities=%d declared_count=%s language_target=%s" % (
        len(languages), declared, target.get("language_target")))
    if declared != len(languages):
        print("NOTE: rows vs declared count differ; checker will flag it")
    print("coverage evidence is not_recorded -> checker reports BLOCKED "
          "(UNKNOWN); human approval stays NOT RUN")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Q1 read-only repo inventory adapter")
    ap.add_argument("--repo-root", help="local checkout root (read-only)")
    ap.add_argument("--out-dir", default="out/adapter")
    ap.add_argument("--self-test", action="store_true",
                    help="run against bundled synthetic structural replicas")
    args = ap.parse_args()
    kit_dir = Path(__file__).resolve().parent
    if args.self_test:
        print("adapter self-test: SYNTHETIC structural replicas (not repo data)")
        return convert(kit_dir / "fixtures" / "repo-replica", Path(args.out_dir))
    if not args.repo_root:
        print("BLOCKED adapter: provide --repo-root (local checkout) or --self-test")
        return 2
    return convert(args.repo_root, Path(args.out_dir))


if __name__ == "__main__":
    sys.exit(main())
