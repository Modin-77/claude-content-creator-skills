# Contributing

Skills live in `skills/<name>/` with a `SKILL.md` (frontmatter `name`, `description`).
- Keep niche rules in config/profile files, never in the workflow text.
- No secrets, cookies, API keys or absolute local paths. CI runs a smoke test; run `python skills/faceless-youtube-engine/examples/demo-episode/run_demo.py` locally first.
- Prefer free tools. Say plainly in the README what a skill does NOT do.
- Add a row to the skills table in the root README.

New niche profile for the faceless engine? Copy `profiles/_template.yaml`, fill it, and open a PR (no real API keys or private channel data).
