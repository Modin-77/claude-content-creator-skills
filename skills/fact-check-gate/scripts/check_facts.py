"""Fact gate: refuse a script whose claims are not backed by a verified facts file. Standalone, Python 3.9+, no dependencies.

  python check_facts.py <folder>                      # folder holds script.md and facts.md
  python check_facts.py --script s.md --facts f.md [--min-sources 2] [--key-min-sources 2] [--json]

facts.md line format (one claim per line):
  - [STATUS] claim text | scene N | https://source1 ; https://source2
STATUS: VERIFIED, CORRECTED (claim text states the corrected value; the script already uses it), REMOVED (claim cut from the script),
UNVERIFIED (blocks). Add the word KEY after the status, e.g. "- [VERIFIED][KEY] ...", for high-stakes claims that need 2+ sources.

Checks (exit code 1 if any fails):
  1. every line has a known STATUS and a pipe-separated tail with at least one http(s) URL (REMOVED lines excepted)
  2. no UNVERIFIED lines
  3. KEY lines have at least --key-min-sources distinct source domains
  4. every number in the narration appears in a VERIFIED/CORRECTED line (digits compared without commas; "$1.8 billion" -> 1.8)
  5. every "quoted text" of 5+ words in the narration appears verbatim in a VERIFIED/CORRECTED line
  6. every VERIFIED/CORRECTED claim names a scene that exists in the script
It cannot prove a claim is TRUE. It proves each claim was written down, sourced and marked, and that the script says nothing numeric
or quoted that is not on the list. Truth still depends on the verification playbook (references/verification-playbook.md).
"""
import argparse, json, os, re, sys
from urllib.parse import urlparse

STATUSES = {"VERIFIED", "CORRECTED", "REMOVED", "UNVERIFIED"}
LINE = re.compile(r"^-\s*\[(?P<status>[A-Z]+)\](?P<key>\[KEY\])?\s*(?P<claim>.*?)\s*\|\s*scene\s*(?P<scene>[\d,\s\-]+?)\s*\|\s*(?P<urls>.*)$", re.I)
HEAD = re.compile(r"^##\s*Scene\s+(\d+)\s*$", re.I)
TAG = re.compile(r"^\[[A-Z]+:.*\]\s*$")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def narration(path):
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    scenes, cur, ids = {}, None, []
    for raw in text.splitlines():
        line = raw.strip()
        m = HEAD.match(line)
        if m:
            cur = int(m.group(1))
            scenes[cur] = []
            continue
        if cur is not None and line and not TAG.match(line) and not line.startswith(("<!--", "MUSIC:", "=====")):
            scenes[cur].append(line)
    return {k: " ".join(v) for k, v in scenes.items()}


def norm_nums(s):
    return {n.replace(",", "").rstrip(".") for n in NUM.findall(s)}


def parse_scene_list(s):
    out = set()
    for part in re.split(r"[,\s]+", s.strip()):
        if re.fullmatch(r"\d+-\d+", part):
            a, b = part.split("-")
            out.update(range(int(a), int(b) + 1))
        elif part.isdigit():
            out.add(int(part))
    return out


def check(script_path, facts_path, key_min_sources=2):
    problems = []
    scenes = narration(script_path)
    claims, ok_text = [], []
    for n, raw in enumerate(open(facts_path, encoding="utf-8").read().replace("\r\n", "\n").splitlines(), 1):
        if not raw.startswith("- ["):
            continue
        m = LINE.match(raw)
        if not m:
            problems.append(f"facts line {n}: cannot parse (expected '- [STATUS] claim | scene N | url ; url')")
            continue
        st = m["status"].upper()
        if st not in STATUSES:
            problems.append(f"facts line {n}: unknown status [{m['status']}]")
            continue
        urls = [u.strip() for u in m["urls"].split(";") if u.strip().startswith(("http://", "https://"))]
        claims.append(dict(line=n, status=st, key=bool(m["key"]), claim=m["claim"], scenes=parse_scene_list(m["scene"]), urls=urls))
    for c in claims:
        where = f"facts line {c['line']}"
        if c["status"] == "UNVERIFIED":
            problems.append(f"{where}: UNVERIFIED claim blocks the script: {c['claim'][:70]}")
        if c["status"] != "REMOVED" and not c["urls"]:
            problems.append(f"{where}: no source URL")
        if c["status"] in ("VERIFIED", "CORRECTED"):
            ok_text.append(c["claim"])
            missing = [s for s in c["scenes"] if s not in scenes]
            if missing:
                problems.append(f"{where}: references scene(s) {missing} that do not exist in the script")
            if c["key"]:
                domains = {urlparse(u).netloc.lower().removeprefix("www.") for u in c["urls"]}
                if len(domains) < key_min_sources:
                    problems.append(f"{where}: KEY claim has {len(domains)} source domain(s), needs {key_min_sources}: {c['claim'][:60]}")
    allowed_nums = set().union(*[norm_nums(t) for t in ok_text]) if ok_text else set()
    allowed_text = " ".join(ok_text)
    for sid, text in scenes.items():
        for n in sorted(norm_nums(text)):
            if n not in allowed_nums:
                problems.append(f"scene {sid}: number '{n}' is not in any VERIFIED/CORRECTED claim")
        for q in re.findall(r"[\"“]([^\"”]{12,})[\"”]", text):
            if len(q.split()) >= 5 and q.strip() not in allowed_text:
                problems.append(f"scene {sid}: quote not found verbatim in a verified claim: \"{q[:60]}\"")
    return problems, claims


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--script")
    ap.add_argument("--facts")
    ap.add_argument("--key-min-sources", type=int, default=2)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    script = a.script or os.path.join(a.folder or ".", "script.md")
    facts = a.facts or os.path.join(a.folder or ".", "facts.md")
    for p in (script, facts):
        if not os.path.exists(p):
            sys.exit(f"missing file: {p}")
    problems, claims = check(script, facts, a.key_min_sources)
    if a.json:
        print(json.dumps({"ok": not problems, "claims": len(claims), "problems": problems}, indent=1))
    else:
        for p in problems:
            print("FAIL", p)
        print(f"{len(claims)} claims, {len(problems)} problems -> {'BLOCKED' if problems else 'PASS'}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
