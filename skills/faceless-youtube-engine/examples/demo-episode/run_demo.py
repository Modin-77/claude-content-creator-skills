"""End-to-end smoke test with zero downloads: makes 4 placeholder images, runs the gates, renders a Short.
  python run_demo.py        (from anywhere; needs ffmpeg on PATH and pyyaml)
Output: examples/demo-episode/out/demo-episode.mp4
"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
skill = os.path.dirname(os.path.dirname(here))
img = os.path.join(here, "images")
os.makedirs(img, exist_ok=True)
for i, c in enumerate(["0B1A2E", "1B3A5E", "C9A227", "3A2E1B"]):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x{c}:s=1080x1920", "-frames:v", "1", os.path.join(img, f"p{i}.jpg")], check=True)
root = os.path.join(here, "_root")          # a tiny project root so the demo profile's relative paths resolve
os.makedirs(os.path.join(root, "episodes"), exist_ok=True)
link = os.path.join(root, "episodes", "short-demo-episode")
if not os.path.exists(link):
    import shutil
    shutil.copytree(here, link, ignore=shutil.ignore_patterns("_root", "out", "__pycache__", "run_demo.py"))
py = sys.executable
subprocess.run([py, os.path.join(skill, "scripts", "validate_batch.py"), "--profile", "demo-shorts", "--root", root, "--stage", "script"], check=False)
subprocess.run([py, os.path.join(skill, "examples", "ffmpeg-renderer", "render_short.py"), link], check=True)
print("done:", os.path.join(link, "out", "short-demo-episode.mp4"))
