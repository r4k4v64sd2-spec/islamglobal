"""Testleri calistirir; PASS/FAIL/NOT RUN/BLOCKED ayrimini gercek sonuclara gore raporlar."""
import argparse
import json
import os
import platform
import sys
import unittest
from datetime import datetime, timezone
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from igbook.status import BLOCKED, FAIL, NOT_RUN, PASS, summarize  # noqa: E402
DECLARED = [
    {"name": "canonical_language_registry_181", "status": BLOCKED,
     "reason": "Kanonik proje dil kaydi girdi olarak saglanmadi; liste uydurulmadi."},
    {"name": "real_scholarly_approval", "status": BLOCKED,
     "reason": "Gercek ilmî kurul onayi yok; kanitlar sentetik."},
    {"name": "real_copyright_translation_audio_rights", "status": BLOCKED,
     "reason": "Gercek telif/tercume/ses hakki onayi yok; kanitlar sentetik."},
    {"name": "public_release", "status": BLOCKED,
     "reason": "Politika: halka yayin kapali; ana dal ve canli yayin degistirilmez."},
    {"name": "pdf_text_layer_accessibility", "status": NOT_RUN,
     "reason": "PDF metin katmani yerelde cikarilmiyor; ilgili kapi NOT RUN."},
    {"name": "live_publisher_fetch", "status": NOT_RUN,
     "reason": "Politika: canli ag cagrisi yok."},
]
class Collect(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.items = []
    def addSuccess(self, t):
        super().addSuccess(t)
        self.items.append({"name": str(t.id()), "status": PASS, "reason": ""})
    def addFailure(self, t, e):
        super().addFailure(t, e)
        self.items.append({"name": str(t.id()), "status": FAIL,
                           "reason": self._exc_info_to_string(e, t)[-800:]})
    def addError(self, t, e):
        super().addError(t, e)
        self.items.append({"name": str(t.id()), "status": FAIL,
                           "reason": self._exc_info_to_string(e, t)[-800:]})
    def addSkip(self, t, r):
        super().addSkip(t, r)
        self.items.append({"name": str(t.id()), "status": NOT_RUN, "reason": r})
def markdown(d):
    L = ["# Q4 test raporu", "", "- Uretim: " + d["generated_at"],
         "- Ortam: Python " + d["environment"]["python"] + " / " + d["environment"]["platform"],
         "- Komut: `python3 run_tests.py`", "", "## Ozet", "", "| Durum | Adet |", "|---|---|"]
    for k, v in d["summary"].items():
        L.append("| %s | %d |" % (k, v))
    L += ["", "## Calistirilan testler", "", "| Test | Durum |", "|---|---|"]
    for i in d["results"]:
        L.append("| `%s` | %s |" % (i["name"], i["status"]))
    L += ["", "## Calistirilmayan / engellenen kontroller", "",
          "| Kontrol | Durum | Neden |", "|---|---|---|"]
    for i in d["declared_controls"]:
        L.append("| `%s` | %s | %s |" % (i["name"], i["status"], i["reason"]))
    f = [i for i in d["results"] if i["status"] == FAIL]
    L += ["", "## FAIL ayrintilari", ""]
    if not f:
        L.append("Yok.")
    for i in f:
        L += ["### " + i["name"], "```", i["reason"], "```"]
    return chr(10).join(L) + chr(10)
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-report", action="store_true")
    a = ap.parse_args()
    suite = unittest.TestLoader().discover(os.path.join(ROOT, "tests"), top_level_dir=ROOT)
    res = Collect()
    suite.run(res)
    items = res.items + DECLARED
    doc = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "environment": {"python": platform.python_version(), "platform": platform.platform()},
           "executed_count": len(res.items),
           "summary": summarize(items), "results": res.items, "declared_controls": DECLARED}
    if not a.no_report:
        t = os.path.join(ROOT, "reports")
        os.makedirs(t, exist_ok=True)
        with open(os.path.join(t, "report.json"), "w", encoding="utf-8") as h:
            h.write(json.dumps(doc, ensure_ascii=False, indent=2) + chr(10))
        with open(os.path.join(t, "report.md"), "w", encoding="utf-8") as h:
            h.write(markdown(doc))
    print(json.dumps(doc["summary"], ensure_ascii=False))
    for i in res.items:
        if i["status"] == FAIL:
            print("FAIL " + i["name"] + chr(10) + i["reason"])
    return 1 if doc["summary"][FAIL] else 0
if __name__ == "__main__":
    sys.exit(main())
