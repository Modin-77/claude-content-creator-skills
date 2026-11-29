"""Compare the JSON printed by studio/audit_scheduled.js with the profile's per-day target.

  python audit_compare.py --profile fortune-ruin --counts '{"Jan 7, 2027":2,...}' [--from 2026-11-30 --to 2027-01-07]
Exit 1 if any day in the range has a different count than schedule.per_day (skip_days are ignored).
"""
import argparse, datetime, json, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))   # works with python -I too
from engine_profile import load_profile, add_profile_arg


def main():
    ap = argparse.ArgumentParser()
    add_profile_arg(ap)
    ap.add_argument("--counts", required=True, help="JSON object from audit_scheduled.js (or @file.json)")
    ap.add_argument("--from", dest="start", required=True)
    ap.add_argument("--to", required=True)
    a = ap.parse_args()
    P = load_profile(a.profile)
    raw = open(a.counts[1:], encoding="utf-8").read() if a.counts.startswith("@") else a.counts
    counts = {datetime.datetime.strptime(k, "%b %d, %Y").date().isoformat(): v for k, v in json.loads(raw).items() if k != "other"}
    want = P["schedule"]["per_day"]
    skip = set(P["schedule"].get("skip_days") or [])
    day, end, bad = datetime.date.fromisoformat(a.start), datetime.date.fromisoformat(a.to), 0
    while day <= end:
        iso = day.isoformat()
        got = counts.get(iso, 0)
        if iso not in skip and got != want:
            print(f"GAP {iso}: {got} scheduled, expected {want}")
            bad += 1
        day += datetime.timedelta(days=1)
    print("OK, every day matches" if not bad else f"{bad} days off target")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
