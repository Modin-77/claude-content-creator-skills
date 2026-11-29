"""Build the publish schedule for a batch from a profile (replaces the hardcoded shorts_meta.py slot logic).

Usage:
  python schedule.py --profile fortune-ruin --items items.json --start 2026-11-30 [--existing existing.json] [--write-payloads]

items.json   list of {"folder","title","description","tags":[...]}  (order = priority; first item gets the first slot)
existing.json  optional {"2026-12-01": 1, ...}  Shorts already scheduled per OWNER-local date (days with >= per_day are skipped)
Slots come from schedule.slots_audience_local (audience timezone, DST-aware) and are shown in the owner timezone.
Writes <paths.schedule_file> in the format of templates/schedule.md, and with --write-payloads also
<episodes_dir>/<folder>/<payload_file> for the Studio upload helper.
"""
import argparse, datetime, json, os
from zoneinfo import ZoneInfo
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))   # works with python -I too
from engine_profile import load_profile, add_profile_arg


def slots(P, start, existing):
    s = P["schedule"]
    owner, aud = ZoneInfo(s["owner_timezone"]), ZoneInfo(s["audience_timezone"])
    times = [datetime.time.fromisoformat(t) for t in s["slots_audience_local"]]
    skip = set(s.get("skip_days") or [])
    per_day = s["per_day"]
    day = start
    used = {}
    while True:
        # generate this audience-local day's slots, group by owner-local date so "per day" matches what Studio shows
        for t in times:
            when = datetime.datetime.combine(day, t, tzinfo=aud)
            local = when.astimezone(owner)
            iso = local.date().isoformat()
            if iso in skip:
                continue
            if existing.get(iso, 0) + used.get(iso, 0) >= per_day:
                continue
            used[iso] = used.get(iso, 0) + 1
            yield local, when
        day += datetime.timedelta(days=1)


def main():
    ap = argparse.ArgumentParser()
    add_profile_arg(ap)
    ap.add_argument("--items", required=True)
    ap.add_argument("--start", required=True, help="first AUDIENCE-local date, YYYY-MM-DD")
    ap.add_argument("--existing")
    ap.add_argument("--write-payloads", action="store_true")
    a = ap.parse_args()
    P = load_profile(a.profile)
    items = json.load(open(a.items, encoding="utf-8"))
    existing = json.load(open(a.existing, encoding="utf-8")) if a.existing else {}
    gen = slots(P, datetime.date.fromisoformat(a.start), existing)
    rows = []
    for it in items:
        local, aud = next(gen)
        rows.append((local, aud, it))
        if a.write_payloads:
            d = os.path.join(a.root, P["paths"]["episodes_dir"], it["folder"])
            os.makedirs(d, exist_ok=True)
            payload = dict(it, publish_owner=local.strftime("%Y-%m-%d %H:%M"), publish_audience=aud.strftime("%Y-%m-%d %H:%M"))
            json.dump(payload, open(os.path.join(d, P["paths"]["payload_file"]), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    out = os.path.join(a.root, P["paths"]["schedule_file"])
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"| Publish ({P['schedule']['owner_timezone']}) | Publish ({P['schedule']['audience_timezone']}) | Folder | Title | Uploaded |\n|---|---|---|---|---|\n")
        for local, aud, it in rows:
            f.write(f"| {local:%Y-%m-%d %H:%M} | {aud:%Y-%m-%d %H:%M} | {it['folder']} | {it['title']} | [ ] |\n")
    print(f"{len(rows)} items scheduled {rows[0][0]:%Y-%m-%d %H:%M} -> {rows[-1][0]:%Y-%m-%d %H:%M} ({P['schedule']['owner_timezone']}); wrote {out}")


if __name__ == "__main__":
    main()
