"""Makinece okunabilir dogrulama raporu + insan okunur ozet."""
import json
import os
import platform
import sys
from . import REPORT_VERSION
from .status import summarize
def build(report, vectors=None, environment=None):
    doc = {"report_version": REPORT_VERSION, "generated_at": report["evaluated_at"],
           "engine": {"package": "igbook", "schema_version": report["schema_version"]},
           "environment": environment or {"python": sys.version.split()[0],
                                          "platform": platform.platform()},
           "policy": {"network_calls": "none", "third_party_data_transfer": "none",
                      "public_release": False, "paid_services": "none",
                      "scholarly_or_copyright_approval_claimed": False},
           "config": report.get("config", {}), "registry": report["registry"],
           "schema_problems": report["schema_problems"], "summary": report["summary"],
           "asset_status_counts": summarize(report["assets"]),
           "assets": report["assets"], "coverage": report["coverage"]}
    if vectors is not None:
        doc["vectors"] = {"summary": summarize(vectors), "results": vectors}
    return doc
def to_json(doc, path=None):
    text = json.dumps(doc, ensure_ascii=False, indent=2) + chr(10)
    if path:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as h:
            h.write(text)
    return text
def to_markdown(doc):
    L = ["# ISLAMGLOBAL Q4 - kitap dogrulama raporu", "",
         "- Uretim: " + str(doc["generated_at"]),
         "- Ortam: Python " + doc["environment"].get("python", "?") + " / " +
         doc["environment"].get("platform", "?"),
         "- Ag cagrisi: yok | Ucuncu tarafa veri: yok | Halka yayin: yok", "",
         "## Ozet", "", "| Olcu | Deger |", "|---|---|"]
    for k, v in doc["summary"].items():
        if isinstance(v, (int, str)):
            L.append("| %s | %s |" % (k, v))
    L += ["", "## Varlik durumlari", "", "| Durum | Adet |", "|---|---|"]
    for k, v in doc["asset_status_counts"].items():
        L.append("| %s | %d |" % (k, v))
    L += ["", "## Varliklar", "",
          "| Varlik | Mod | Dil | Durum | Yasam dongusu | Neden |", "|---|---|---|---|---|---|"]
    for a in doc["assets"]:
        L.append("| %s | %s | %s | %s | %s | %s |" %
                 (a["asset_id"], a["mode"], a["language"], a["status"], a["lifecycle"],
                  a["reason"] or "-"))
    cov = doc["coverage"]
    L += ["", "## Dil kapsami", "", "- Durum: " + cov["status"] + " " + (cov.get("reason") or "")]
    for row in cov.get("works", []):
        L.append("- %s: %d/%d dil kapsandi" % (row["work_id"], row["covered_languages"],
                                              row["language_count"]))
    if "vectors" in doc:
        L += ["", "## Test vektorleri", "", "| Durum | Adet |", "|---|---|"]
        for k, v in doc["vectors"]["summary"].items():
            L.append("| %s | %d |" % (k, v))
        L += ["", "| Kimlik | Senaryo | Beklenen | Durum |", "|---|---|---|---|"]
        for v in doc["vectors"]["results"]:
            L.append("| %s | %s | %s | %s |" % (v["id"], v["name"], v["expected"], v["status"]))
    L += ["", "## Sinirlar",
          "- Gercek ilmî/telif onayi iddia edilmez; kanitlar sentetiktir.",
          "- Halka yayin yapilmaz; kapi gecmeyen dosya karantinada tutulur.",
          "- Kanonik 181 dil kaydi girdi olarak verilmelidir; liste uydurulmaz.",
          "- PDF metin katmani yerelde cikarilmaz; ilgili kapi NOT RUN kalir."]
    return chr(10).join(L) + chr(10)
