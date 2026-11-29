"""Hard gates for a batch, driven by the profile. Exit code 1 if anything fails. Run BEFORE opening YouTube Studio.

Checks per episode folder (Shorts by default; --kind long for long videos):
  script    narration words within words_min..words_max, title length, last line echoes first (if profile says so)
  facts     facts file exists, no blocking status, every number in the narration appears in a VERIFIED/CORRECTED line
  assets    images/ holds at least min_visuals files (the visual-first gate), all with credit entries if credits.json exists
  duration  rendered file (paths.upload_file, else rendered_name in out/) is within seconds_min..seconds_max (ffprobe)
  payload   description has the required disclaimer, title fits, tags count within limits, upload file size <= encode.max_mb

Usage:
  python validate_batch.py --profile fortune-ruin [--kind short|long] [--only 36 37 ...] [--stage script|assets|render|all]
  python validate_batch.py --profile fortune-ruin --calibrate     # measure spoken words/second from rendered files, suggest wps_estimate
Stages let you run the cheap gates early: 'assets' before writing scripts, 'script' before narrating, 'render' before Studio.
"""
import argparse, glob, json, os, re, subprocess, sys
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))   # works with python -I too
from engine_profile import load_profile, add_profile_arg, fmt, episode_dirs

HEAD = re.compile(r"^##\s*Scene\s+\d+\s*$", re.I)
TAG = re.compile(r"^\[[A-Z]+:.*\]\s*$")


def narration(script_path):
    text = open(script_path, encoding="utf-8").read().replace("\r\n", "\n")
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    scenes, cur = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if HEAD.match(line):
            cur = []
            scenes.append(cur)
        elif cur is not None and line and not TAG.match(line) and not line.startswith(("<!--", "MUSIC:", "=====")):
            cur.append(line)
    return [" ".join(s) for s in scenes]


def header(script_path):
    text = open(script_path, encoding="utf-8").read().replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
    return meta


def duration(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True, check=True).stdout.strip()
        return float(out)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def numbers(s):
    return {n.replace(",", "").rstrip(".") for n in re.findall(r"\d[\d,]*\.?\d*", s)}


def check_episode(P, kind, name, d, stage, issues):
    F = fmt(P, kind)
    script = os.path.join(d, "script.md")
    stages = {"script": ("script", "facts"), "assets": ("assets",), "render": ("duration", "payload"), "all": ("script", "facts", "assets", "duration", "payload")}[stage]

    def fail(msg):
        issues.append(f"{name}: {msg}")

    if "assets" in stages:
        imgs = [f for f in glob.glob(os.path.join(d, "images", "*")) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".mp4"))]
        if len(imgs) < F["min_visuals"]:
            fail(f"only {len(imgs)} verified visuals in images/, profile requires {F['min_visuals']} BEFORE scripting")
        cj = os.path.join(d, P["visuals"]["record_credit"]["file"])
        if os.path.exists(cj) and imgs:
            credited = open(cj, encoding="utf-8").read()
            missing = [os.path.basename(i) for i in imgs if os.path.basename(i) not in credited]
            if missing:
                fail(f"{len(missing)} images without a credit entry (e.g. {missing[0]})")
    if not os.path.exists(script):
        if stages != ("assets",):
            fail("script.md missing")
        return
    scenes = narration(script)
    words = sum(len(s.split()) for s in scenes)
    if "script" in stages:
        if not F["words_min"] <= words <= F["words_max"]:
            fail(f"{words} words, profile window is {F['words_min']}-{F['words_max']}")
        est = words / P["formats"][kind].get("wps_estimate", 2.5) if kind == "short" else None
        if est and est > F["seconds_max"]:
            fail(f"{words} words ~= {est:.0f}s at {F['wps_estimate']} w/s, over the {F['seconds_max']}s cap")
        title = header(script).get("title", "")
        if len(title) > F["title_max_chars"]:
            fail(f"title is {len(title)} chars (max {F['title_max_chars']}): {title}")
        if F.get("last_line_echoes_first") and scenes:
            keys = lambda t: set(re.findall(r"[a-z]{5,}", t.lower()))
            last = re.split(r"(?<=[.!?])\s+", scenes[-1].strip())[-1]
            if not keys(last) & keys(scenes[0]):
                fail("last line does not echo the opening (no loop)")
    if "facts" in stages and P["facts"].get("file"):
        fp = os.path.join(d, P["facts"]["file"])
        if not os.path.exists(fp):
            fail("facts file missing")
        else:
            lines = [l for l in open(fp, encoding="utf-8") if l.startswith("- [")]
            block = P["facts"]["blocking_status"]
            if any(f"[{block}]" in l for l in lines):
                fail(f"facts contain {block} lines")
            ok = " ".join(l for l in lines if "[VERIFIED]" in l or "[CORRECTED]" in l)
            if P["facts"]["every_number_in_narration_must_appear_in_a_verified_line"]:
                bad = sorted(n for n in numbers(" ".join(scenes)) if n not in numbers(ok))
                if bad:
                    fail(f"numbers in narration not found in a verified fact: {', '.join(bad[:6])}")
    if "duration" in stages:
        up = os.path.join(d, P["paths"]["upload_file"])
        rendered = os.path.join(d, "out", P["paths"]["rendered_name"].format(folder=name))
        target = up if os.path.exists(up) else rendered
        if not os.path.exists(target):
            fail("no rendered/encoded file to measure")
        else:
            dur = duration(target)
            if dur is None:
                fail("ffprobe failed (is ffmpeg installed and on PATH?)")
            elif not F["seconds_min"] <= dur <= F["seconds_max"] + (P["formats"][kind].get("end_card_seconds", 3 if kind == "short" else 15)):
                fail(f"rendered length {dur:.1f}s outside {F['seconds_min']}-{F['seconds_max']}s (end card allowance included)")
            if kind == "short" and os.path.exists(up) and os.path.getsize(up) > P["encode"]["max_mb"] * 1e6:
                fail(f"upload file {os.path.getsize(up)/1e6:.1f} MB > {P['encode']['max_mb']} MB")
    if "payload" in stages:
        pj = os.path.join(d, P["paths"]["payload_file"])
        if not os.path.exists(pj):
            fail("payload file missing (run schedule.py --write-payloads)")
        else:
            data = json.load(open(pj, encoding="utf-8"))
            if len(data["title"]) > F["title_max_chars"]:
                fail(f"payload title {len(data['title'])} chars > {F['title_max_chars']}")
            disc = P["policy"].get("disclaimer", "")
            if P["policy"].get("disclaimer_required_in_description") and disc and disc not in data["description"]:
                fail("description lacks the required disclaimer")
            if len(data["description"]) > P["metadata"]["description_limit"]:
                fail("description over the limit")
            tags = data.get("tags") or []
            if tags and not P["metadata"]["tags_min"] <= len(tags) <= P["metadata"]["tags_max"]:
                fail(f"{len(tags)} tags, want {P['metadata']['tags_min']}-{P['metadata']['tags_max']}")


def calibrate(P, root, kind):
    rates = []
    for name, d in episode_dirs(P, root):
        up = os.path.join(d, P["paths"]["upload_file"])
        sp = os.path.join(d, "script.md")
        if os.path.exists(up) and os.path.exists(sp):
            dur = duration(up)
            w = sum(len(s.split()) for s in narration(sp))
            if dur and w:
                rates.append((w / max(dur - 3, 1), name))
    if not rates:
        raise SystemExit("No rendered files with scripts found to calibrate from.")
    avg = sum(r for r, _ in rates) / len(rates)
    print(f"{len(rates)} episodes, mean {avg:.2f} words/second (minus a 3 s end card). Set formats.{kind}.wps_estimate to ~{avg:.1f}.")
    fastest = max(rates)
    print(f"fastest: {fastest[1]} at {fastest[0]:.2f} w/s")


def main():
    ap = argparse.ArgumentParser()
    add_profile_arg(ap)
    ap.add_argument("--kind", default="short", choices=["short", "long"])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--stage", default="all", choices=["script", "assets", "render", "all"])
    ap.add_argument("--calibrate", action="store_true")
    a = ap.parse_args()
    P = load_profile(a.profile)
    if a.calibrate:
        return calibrate(P, a.root, a.kind)
    prefix = "short-" if a.kind == "short" else ""
    issues, n = [], 0
    for name, d in episode_dirs(P, a.root, a.only):
        if prefix and not name.startswith(prefix):
            continue
        n += 1
        check_episode(P, a.kind, name, d, a.stage, issues)
    for i in issues:
        print("FAIL", i)
    print(f"{n} episodes checked, {len(issues)} problems")
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
