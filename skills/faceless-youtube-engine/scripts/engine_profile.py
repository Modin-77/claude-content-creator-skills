"""Shared profile loader. Every skill script imports this.

    from engine_profile import load_profile, add_profile_arg
    ap = argparse.ArgumentParser(); add_profile_arg(ap); a = ap.parse_args()
    P = load_profile(a.profile)

Profiles live in ../profiles/<name>.yaml. Paths inside a profile are relative to the project root
(the current working directory, or --root).
"""
import os
import sys

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILES = os.path.join(SKILL_DIR, "profiles")


def add_profile_arg(ap):
    ap.add_argument("--profile", required=True, help="profile name in profiles/ (file name without .yaml)")
    ap.add_argument("--root", default=".", help="project root that the profile's relative paths refer to (default: current folder)")


def load_profile(name):
    try:
        import yaml
    except ImportError:
        raise SystemExit("PyYAML is required: python -m pip install pyyaml")
    path = os.path.join(PROFILES, name + ".yaml")
    if not os.path.exists(path):
        have = sorted(f[:-5] for f in os.listdir(PROFILES) if f.endswith(".yaml") and not f.startswith("_"))
        raise SystemExit(f"No profile '{name}'. Available: {', '.join(have) or 'none'}")
    with open(path, encoding="utf-8") as f:
        p = yaml.safe_load(f)
    if p.get("name") != name:
        raise SystemExit(f"{path}: 'name' must equal the file name ({name})")
    return p


def fmt(p, kind):
    """Return the format block ('short' or 'long'); exits with a clear message if the profile lacks it."""
    block = p.get("formats", {}).get(kind)
    if not block:
        raise SystemExit(f"Profile '{p['name']}' has no formats.{kind} block")
    return block


def episode_dirs(p, root, only=None):
    base = os.path.join(root, p["paths"]["episodes_dir"])
    names = sorted(n for n in os.listdir(base) if os.path.isdir(os.path.join(base, n)))
    if only:
        names = [n for n in names if any(o in n for o in only)]
    return [(n, os.path.join(base, n)) for n in names]


if __name__ == "__main__":
    pr = load_profile(sys.argv[1])
    print("OK", pr["name"], "-", pr["channel"]["niche"])
