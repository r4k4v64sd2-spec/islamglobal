#!/usr/bin/env python3
"""Q1 clock-only notification policy tests (review/qwen-q1).

Scope: user-opt-in clock notifications only (HH:MM daily). No prayer-time
calculation, no religious ruling (that is Q3, not this package).
Tests a REFERENCE policy model with stdlib zoneinfo; it does not certify the
app. Physical-device behaviour (OEM battery policy, exact alarms, iOS
permission, reboot persistence) is NOT RUN here: a simulator is not a
physical device. Statuses: PASS / FAIL / NOT RUN / BLOCKED. License: MIT.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

KIT_VERSION = "1.0.0"
PASS, FAIL, NOT_RUN, BLOCKED = "PASS", "FAIL", "NOT RUN", "BLOCKED"
UTC = timezone.utc


class ConsentError(RuntimeError):
    pass


class ClockNotificationModel:
    """Reference consent + scheduling state machine (synthetic, local)."""

    def __init__(self):
        self.opted_in = False
        self.pending = {}

    def opt_in(self):
        self.opted_in = True

    def opt_out(self):
        self.opted_in = False
        self.pending.clear()  # policy: withdrawing consent cancels pending

    def schedule(self, nid, zone_key, hh, mm):
        if not self.opted_in:
            raise ConsentError("schedule without opt-in must be rejected")
        self.pending[nid] = {"zone": zone_key, "hh": hh, "mm": mm}

    def cancel(self, nid):
        self.pending.pop(nid, None)


def next_daily_utc(zone_key, hh, mm, after_utc,
                   gap_policy="shift_forward", overlap_policy="earliest"):
    """Next daily HH:MM occurrence strictly after after_utc, as UTC instant.

    gap_policy: 'shift_forward' fires at the wall time shifted by the DST gap
    (deterministic); 'skip' omits the nonexistent local day.
    overlap_policy: 'earliest' fires once, at the first (fold=0) occurrence.
    """
    from zoneinfo import ZoneInfo
    zone = ZoneInfo(zone_key)
    if after_utc.tzinfo is None:
        raise ValueError("after_utc must be timezone-aware")
    day = after_utc.astimezone(zone).date()
    fold = 0 if overlap_policy == "earliest" else 1
    for _ in range(400):
        naive = datetime(day.year, day.month, day.day, hh, mm)
        ut = naive.replace(tzinfo=zone, fold=fold).astimezone(UTC)
        back = ut.astimezone(zone).replace(tzinfo=None, fold=0)
        kind = "normal"
        if back != naive:
            kind = "gap_shifted"
            if gap_policy == "skip":
                day += timedelta(days=1)
                continue
        else:
            alt = naive.replace(tzinfo=zone, fold=1).astimezone(UTC)
            if alt != ut:
                kind = "overlap_first" if fold == 0 else "overlap_second"
        if ut > after_utc:
            return {"utc": ut, "kind": kind,
                    "local_wall": back.strftime("%Y-%m-%d %H:%M"),
                    "local_date": day.isoformat()}
        day += timedelta(days=1)
    raise RuntimeError("no occurrence found within 400 days")


def run():
    checks = []

    def add(cid, status, details=""):
        checks.append({"id": cid, "status": status, "details": details})

    m = ClockNotificationModel()
    try:
        m.schedule("n1", "Europe/Istanbul", 5, 0)
        add("time.consent.optin_required", FAIL, "schedule succeeded without opt-in")
    except ConsentError:
        add("time.consent.optin_required", PASS, "rejected without opt-in")
    m.opt_in()
    m.schedule("n1", "Europe/Istanbul", 5, 0)
    m.schedule("n2", "Europe/Berlin", 2, 30)
    add("time.consent.schedule_after_optin", PASS if len(m.pending) == 2 else FAIL,
        "pending=%d" % len(m.pending))
    m.cancel("n1")
    add("time.consent.cancel_removes", PASS if "n1" not in m.pending else FAIL,
        "cancel removes only the targeted notification")
    m.opt_out()
    add("time.consent.optout_cancels_all",
        PASS if not m.pending and not m.opted_in else FAIL,
        "opt-out clears pending and consent")

    try:
        from zoneinfo import ZoneInfo
        tz_ok = True
        try:
            ZoneInfo("Europe/Berlin")
        except Exception:
            tz_ok = False
    except Exception:
        tz_ok = False
    if not tz_ok:
        for cid in ("time.utc.daily", "time.fixed.istanbul_no_dst",
                    "time.dst.berlin_spring_gap", "time.dst.berlin_fall_overlap",
                    "time.dst.newyork_spring_gap", "time.dst.sydney_fall_overlap",
                    "time.repeat.monotonic_365", "time.repeat.one_per_local_day"):
            add(cid, BLOCKED, "system tzdata unavailable (zoneinfo); install OS "
                "tzdata or the optional 'tzdata' package, then re-run")
    else:
        r = next_daily_utc("UTC", 5, 0, datetime(2026, 6, 1, 6, 0, tzinfo=UTC))
        add("time.utc.daily",
            PASS if r["utc"] == datetime(2026, 6, 2, 5, 0, tzinfo=UTC) else FAIL,
            "next=%s kind=%s" % (r["utc"].isoformat(), r["kind"]))
        w = next_daily_utc("Europe/Istanbul", 5, 0, datetime(2026, 1, 15, 3, 0, tzinfo=UTC))
        s = next_daily_utc("Europe/Istanbul", 5, 0, datetime(2026, 7, 15, 3, 0, tzinfo=UTC))
        ok = (w["utc"] == datetime(2026, 1, 16, 2, 0, tzinfo=UTC)
              and s["utc"] == datetime(2026, 7, 16, 2, 0, tzinfo=UTC))
        add("time.fixed.istanbul_no_dst", PASS if ok else FAIL,
            "winter=%s summer=%s (constant +03 since 2016)"
            % (w["utc"].isoformat(), s["utc"].isoformat()))
        g = next_daily_utc("Europe/Berlin", 2, 30, datetime(2026, 3, 28, 12, 0, tzinfo=UTC))
        ok = (g["utc"] == datetime(2026, 3, 29, 1, 30, tzinfo=UTC)
              and g["kind"] == "gap_shifted" and g["local_wall"].endswith("03:30"))
        add("time.dst.berlin_spring_gap", PASS if ok else FAIL,
            "2026-03-29 02:30 does not exist; shift_forward fires 03:30 local "
            "= %s (kind=%s)" % (g["utc"].isoformat(), g["kind"]))
        o = next_daily_utc("Europe/Berlin", 2, 30, datetime(2026, 10, 24, 12, 0, tzinfo=UTC))
        ok = (o["utc"] == datetime(2026, 10, 25, 0, 30, tzinfo=UTC)
              and o["kind"] == "overlap_first")
        add("time.dst.berlin_fall_overlap", PASS if ok else FAIL,
            "2026-10-25 02:30 occurs twice; earliest fires once at %s (kind=%s)"
            % (o["utc"].isoformat(), o["kind"]))
        n = next_daily_utc("America/New_York", 2, 30, datetime(2026, 3, 7, 12, 0, tzinfo=UTC))
        ok = (n["utc"] == datetime(2026, 3, 8, 7, 30, tzinfo=UTC)
              and n["kind"] == "gap_shifted")
        add("time.dst.newyork_spring_gap", PASS if ok else FAIL,
            "2026-03-08 gap -> %s (kind=%s)" % (n["utc"].isoformat(), n["kind"]))
        y = next_daily_utc("Australia/Sydney", 2, 30, datetime(2026, 4, 4, 12, 0, tzinfo=UTC))
        ok = (y["utc"] == datetime(2026, 4, 4, 15, 30, tzinfo=UTC)
              and y["kind"] == "overlap_first")
        add("time.dst.sydney_fall_overlap", PASS if ok else FAIL,
            "2026-04-05 southern-hemisphere fall-back -> %s (kind=%s)"
            % (y["utc"].isoformat(), y["kind"]))
        seq, cur = [], datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
        for _ in range(365):
            r = next_daily_utc("Europe/Berlin", 2, 30, cur)
            seq.append(r)
            cur = r["utc"]
        mono = all(b["utc"] > a["utc"] for a, b in zip(seq, seq[1:]))
        add("time.repeat.monotonic_365", PASS if mono else FAIL,
            "365 daily repeats strictly increasing across both DST transitions")
        days = [r["local_date"] for r in seq]
        gaps = sum(1 for r in seq if r["kind"] == "gap_shifted")
        overs = sum(1 for r in seq if r["kind"] == "overlap_first")
        ok = len(set(days)) == 365 and gaps == 1 and overs == 1
        add("time.repeat.one_per_local_day", PASS if ok else FAIL,
            "unique local days=%d gap_days=%d overlap_days=%d (no double fire)"
            % (len(set(days)), gaps, overs))

    for cid, note in (
        ("time.device.android_exact_alarm",
         "Android 12+ exact-alarm permission and OEM battery policy on a real phone"),
        ("time.device.ios_permission",
         "iOS notification permission prompt, delivery and cancel on a real device"),
        ("time.device.reboot_persistence",
         "pending notifications survive reboot on real hardware"),
        ("time.device.timezone_change",
         "user changes timezone/DST while a notification is pending, real device"),
        ("time.device.watch_mirror",
         "watch mirroring (E4): phone schedules, watch reflects; real watch needed"),
    ):
        add(cid, NOT_RUN, "HUMAN+PHYSICAL DEVICE required; simulator is not a "
            "physical device; " + note)
    return checks


def main():
    ap = argparse.ArgumentParser(description="Q1 clock-only notification policy tests")
    ap.add_argument("--out", default="out/report.time.json")
    args = ap.parse_args()
    checks = run()
    summary = {s: 0 for s in (PASS, FAIL, NOT_RUN, BLOCKED)}
    for c in checks:
        summary[c["status"]] += 1
    report = {"kit": "qwen-q1-time", "version": KIT_VERSION,
              "generated_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
              "scope": "clock-only notification reference policy; not app certification",
              "summary": summary, "checks": checks}
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("qwen-q1-time v%s (reference policy, clock-only)" % KIT_VERSION)
    for c in checks:
        print("%-8s %-38s %s" % (c["status"], c["id"], c["details"]))
    print("SUMMARY " + "  ".join("%s=%d" % (s, n) for s, n in summary.items()))
    print("report: %s" % out)
    return 1 if summary[FAIL] else 0


if __name__ == "__main__":
    sys.exit(main())
