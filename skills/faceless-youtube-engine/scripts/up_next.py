"""Print the next unuploaded schedule rows as Studio-helper payloads, or tick a row.

  python up_next.py --profile fortune-ruin 3            # next 3 rows whose upload file exists
  python up_next.py --profile fortune-ruin mark short-70-boesky

Payload keys (consumed by scripts/studio/studio_helper.js): f, title, desc, tags, date ("Jan 3, 2027"), time ("6:00 AM").
Date and time are in the OWNER timezone, because that is what Studio's scheduler shows.
"""
import argparse, datetime, json, os, re
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))   # works with python -I too
from engine_profile import load_profile, add_profile_arg


def main():
    ap = argparse.ArgumentParser()
    add_profile_arg(ap)
    ap.add_argument("what", help="a number N, or 'mark'")
    ap.add_argument("folder", nargs="?")
    a = ap.parse_args()
    P = load_profile(a.profile)
    sch = os.path.join(a.root, P["paths"]["schedule_file"])
    if a.what == "mark":
        t = open(sch, encoding="utf-8").read()
        t2 = re.sub(r"(\| %s \|[^\n]*\|) \[ \] \|" % re.escape(a.folder), r"\1 [x] |", t)
        if t2 == t:
            raise SystemExit(f"{a.folder}: no unticked row found")
        open(sch, "w", encoding="utf-8").write(t2)
        print("marked", a.folder)
        return
    n = int(a.what)
    ep_dir = os.path.join(a.root, P["paths"]["episodes_dir"])
    rows = []
    for line in open(sch, encoding="utf-8"):
        c = [x.strip() for x in line.split("|")]
        if len(c) > 5 and re.match(r"\d{4}-\d\d-\d\d", c[1]) and c[5] == "[ ]":
            if os.path.exists(os.path.join(ep_dir, c[3], P["paths"]["upload_file"])):
                rows.append(c)
        if len(rows) >= n:
            break
    for c in rows:
        folder = c[3]
        d = json.load(open(os.path.join(ep_dir, folder, P["paths"]["payload_file"]), encoding="utf-8"))
        when = datetime.datetime.strptime(d["publish_owner"], "%Y-%m-%d %H:%M")
        tags = list(P["metadata"]["base_tags"]) + [w for w in re.split(r"[-_]", folder)[2:] if len(w) > 3][:3]
        tags = d.get("tags") or tags
        print(json.dumps({"f": folder, "title": d["title"], "desc": d["description"],
                          "tags": ",".join(tags) + ",", "date": f"{when:%b} {when.day}, {when:%Y}",
                          "time": when.strftime("%I:%M %p").lstrip("0")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
