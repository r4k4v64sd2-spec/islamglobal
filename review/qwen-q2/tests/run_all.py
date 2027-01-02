#!/usr/bin/env python3
"""Q2 runner: executes the offline suite, reports EXECUTED vs NOT RUN. MIT."""
import argparse, json, platform, sys, unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

NOT_RUN = [
    ("sql.rls.integration", "No PostgreSQL/Supabase in this environment"),
    ("sql.migrations.apply", "Migrations were never applied to any database"),
    ("ui.playwright", "No Node.js / Playwright available"),
    ("ui.screen_reader", "Human + real device required"),
    ("translation.human_review", "No qualified reviewer participated"),
    ("age.verification", "Age band is self-declared"),
    ("load.performance", "No load or network measurement performed"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=str(ROOT / "out" / "report.json"))
    args = ap.parse_args()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    report = {"kit": "qwen-q2",
              "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "python": platform.python_version(),
              "executed": {"tests": result.testsRun, "failures": len(result.failures),
                           "errors": len(result.errors)},
              "not_run": [{"id": i, "reason": r} for i, r in NOT_RUN],
              "disclaimer": "Synthetic reference-model tests. No production access, "
                            "no publication, no scholarly approval, no 100% claim."}
    out = Path(args.json); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("EXECUTED: %d tests, %d failures" % (result.testsRun, len(result.failures)))
    for i, r in NOT_RUN:
        print("NOT RUN  %-24s %s" % (i, r))
    return 0 if result.testsRun > 0 and result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
