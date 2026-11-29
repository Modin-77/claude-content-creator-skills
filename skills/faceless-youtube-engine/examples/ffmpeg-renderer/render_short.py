"""Zero-dependency example renderer: script.md + images/ (+ optional audio) -> a vertical Short with ffmpeg only.

  python render_short.py <episode_folder> [--wps 2.4] [--size 1080x1920] [--out out/<folder>.mp4]

Inputs in <episode_folder>:
  script.md          the skill's format: '## Scene N', a first line like [PHOTO: ...], then narration lines
  images/            any .jpg/.png files; assigned to scenes in sorted order, cycling if there are fewer images than scenes
  audio/narration.* (optional) any audio file from your own TTS or voice; if absent the video is silent
Scene length = words / wps, or, when narration audio exists, scenes are scaled so the total matches the audio length.
Each image gets a slow Ken Burns zoom. Needs only Python 3.10+ and ffmpeg on PATH. It is a starting point, not a studio renderer:
no captions, music or motion graphics (extend it, or point your profile's pipeline_commands at a richer renderer).
"""
import argparse, glob, os, re, subprocess, sys, tempfile

HEAD = re.compile(r"^##\s*Scene\s+\d+\s*$", re.I)
TAG = re.compile(r"^\[[A-Z]+:.*\]\s*$")


def scenes_words(path):
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    out, cur = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if HEAD.match(line):
            cur = []
            out.append(cur)
        elif cur is not None and line and not TAG.match(line) and not line.startswith(("<!--", "MUSIC:", "=====")):
            cur.append(line)
    return [len(" ".join(s).split()) for s in out]


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--wps", type=float, default=2.4)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--out")
    a = ap.parse_args()
    ep = os.path.abspath(a.episode)
    w, h = (int(x) for x in a.size.split("x"))
    words = scenes_words(os.path.join(ep, "script.md"))
    imgs = sorted(f for f in glob.glob(os.path.join(ep, "images", "*")) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
    if not words:
        raise SystemExit("script.md has no scenes")
    if not imgs:
        raise SystemExit("images/ is empty: collect and verify visuals first (the visual-first gate)")
    audio = next(iter(glob.glob(os.path.join(ep, "audio", "narration.*"))), None)
    durs = [max(1.5, n / a.wps) for n in words]
    if audio:
        scale = probe(audio) / sum(durs)
        durs = [d * scale for d in durs]
    out = a.out or os.path.join(ep, "out", os.path.basename(ep) + ".mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        clips = []
        for i, d in enumerate(durs):
            img = imgs[i % len(imgs)]
            frames = max(2, int(d * a.fps))
            clip = os.path.join(tmp, f"c{i:03d}.mp4")
            zoom = ("zoompan=z='min(zoom+0.0008,1.15)':d=%d:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=%dx%d:fps=%d" % (frames, w, h, a.fps))
            vf = f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase,crop={w*2}:{h*2},{zoom},format=yuv420p"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", img, "-vf", vf, "-frames:v", str(frames), "-an", clip], check=True)
            clips.append(clip)
        lst = os.path.join(tmp, "list.txt")
        open(lst, "w").write("".join(f"file '{c.replace(os.sep, '/')}'\n" for c in clips))
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst]
        if audio:
            cmd += ["-i", audio, "-c:a", "aac", "-b:a", "128k", "-shortest"]
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
    print(f"wrote {out}  {probe(out):.1f}s  ({len(durs)} scenes, {len(imgs)} images{', with audio' if audio else ', silent'})")


if __name__ == "__main__":
    main()
