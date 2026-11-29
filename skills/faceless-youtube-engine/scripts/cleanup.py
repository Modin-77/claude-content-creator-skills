"""Profile-driven disk cleanup for finished episodes (Audit & Cleanup gate).

  python cleanup.py --profile fortune-ruin --only 36 37 --spot-checked          # dry run unless --yes
  python cleanup.py --profile fortune-ruin --all --spot-checked --yes

Refuses to delete unless --spot-checked is passed (the profile's cleanup.require_spot_check): you or Claude must have
reopened a sample of scheduled uploads in Studio and confirmed date, title, tags and processing first.
Only the names listed in the profile's cleanup.delete / delete_in_out_except are ever removed; the final video is kept.
"""
import argparse, os, shutil
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))   # works with python -I too
from engine_profile import load_profile, add_profile_arg, episode_dirs


def size(p):
    if os.path.isfile(p):
        return os.path.getsize(p)
    return sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(p) for f in fs)


def main():
    ap = argparse.ArgumentParser()
    add_profile_arg(ap)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--spot-checked", action="store_true")
    ap.add_argument("--yes", action="store_true", help="actually delete (otherwise dry run)")
    a = ap.parse_args()
    P = load_profile(a.profile)
    C = P["cleanup"]
    if C.get("require_spot_check") and not a.spot_checked:
        raise SystemExit("REFUSING: spot-check scheduled uploads in Studio first, then re-run with --spot-checked.")
    if not (a.only or a.all):
        raise SystemExit("Pass --only <name parts> or --all.")
    total = 0
    for name, d in episode_dirs(P, a.root, None if a.all else a.only):
        if not os.path.exists(os.path.join(d, "script.md")):
            continue
        targets = [os.path.join(d, x) for x in C["delete"] if os.path.exists(os.path.join(d, x))]
        out = os.path.join(d, "out")
        if os.path.isdir(out):
            keep = {k.format(folder=name) for k in C["delete_in_out_except"]}
            targets += [os.path.join(out, f) for f in os.listdir(out) if f not in keep]
        sz = sum(size(t) for t in targets)
        total += sz
        if a.yes:
            for t in targets:
                shutil.rmtree(t) if os.path.isdir(t) else os.remove(t)
        print(f"{'deleted' if a.yes else 'would delete'} {sz/1e6:7.1f} MB  {name}")
    print(f"{'Freed' if a.yes else 'Would free'} {total/1e6:.1f} MB" + ("" if a.yes else "  (dry run, add --yes)"))


if __name__ == "__main__":
    main()
