# faceless-youtube-engine

A Claude Code skill that runs a repeatable production and publishing workflow for faceless YouTube channels (Shorts and long videos). The workflow is universal; each channel is one YAML file in `profiles/`.

Born from a 47-Short batch for an American business-history channel (research, fact gate, image sourcing, render, Studio scheduling two a day, audit, cleanup). The lessons became five hard gates:

1. **Profile first**: nothing starts until a profile is loaded and confirmed.
2. **Small-batch fact gate**: verify 15-20 claims/topics at a time before audio.
3. **Visual-first gate**: collect and verify the minimum assets before writing the script.
4. **Hard duration gate**: word cap before narration, measured length after rendering, before Studio.
5. **Audit and cleanup gate**: paginated Studio audit and spot-check before deleting anything.

## Install
Copy this folder to `<your project>/.claude/skills/faceless-youtube-engine/` (or `~/.claude/skills/` for all projects). Requirements: Python 3.10+, `pyyaml` (`python -m pip install pyyaml`), ffmpeg/ffprobe on PATH, and, for Studio automation, Claude in Chrome signed in to YouTube Studio.

Then in Claude Code: "Use faceless-youtube-engine to make 10 Shorts" and pick a profile when asked.

## Add a new niche in 2 minutes
1. `cp profiles/_template.yaml profiles/my-niche.yaml` (set `name:` to `my-niche`).
2. Fill the sections you care about: `schedule` (your timezone, viewers' timezone, publish times), `formats` (word window, seconds cap, minimum visuals), `visuals.mode` and sources, `voice`, `policy.disclaimer`, `metadata.base_tags`, `pipeline_commands` (how YOUR renderer is called).
3. Check it: `python scripts/engine_profile.py my-niche`
4. Start: ask Claude to use the skill with the `my-niche` profile. (No profile yet? Claude asks 5 questions and builds it for you.)

Examples of what changes between niches: rankings ("Top 10") use `visuals.mode: stock_broll`, 45 s Shorts, no facts file; tech explainers use `screen_capture` and a product-name disclaimer; 3D animated history uses `local_3d` and an AI-disclosure rule; science uses `facts.md` with study citations.

## Scripts (all take `--profile <name>`, run from the project root)
| Script | Purpose |
|---|---|
| `scripts/validate_batch.py` | Gates: `--stage assets|script|render|all`; `--calibrate` measures words/second |
| `scripts/schedule.py` | DST-aware slots from the profile, writes schedule table and upload payloads |
| `scripts/up_next.py` | Next Studio payloads; `mark <folder>` ticks a row |
| `scripts/audit_compare.py` | Compares Studio per-day counts against the profile |
| `scripts/cleanup.py` | Profile-driven cleanup; dry run unless `--yes`; refuses without `--spot-checked` |
| `scripts/studio/studio_helper.js` | In-page Studio upload/schedule helper (inject with the browser tool) |
| `scripts/studio/audit_scheduled.js` | Walks every Studio list page and counts scheduled dates |

## Try the demo (no accounts or keys)
`python examples/demo-episode/run_demo.py` makes placeholder images, runs the gates with the `demo-shorts` profile and renders a Short with `examples/ffmpeg-renderer/render_short.py` (ffmpeg only: Ken Burns on images, optional narration audio, no captions or music).

## Engine boundary (read this)
The skill does NOT ship a studio-grade video renderer (only the small ffmpeg example above). Drawing frames and synthesising voice (Remotion, Kokoro, Blender, ffmpeg) is channel-specific code, called through the profile's `pipeline_commands`. The `fortune-ruin` profile points at that channel's own `tools/` folder, which is not part of this repo. For a new channel, either point `pipeline_commands` at your own renderer or have Claude build one that satisfies: input `script.md` + assets, output an encoded video at the profile's aspect/length.

## Known limits
- Studio selectors in `studio_helper.js` and `audit_scheduled.js` are brittle and reflect Studio as of Nov 2026. If a step reports a missing element, fix the selector.
- `wps_estimate` is an estimate until you run `--calibrate` on your own voice.
- YouTube policy notes in profiles (inauthentic content, AI disclosure) reflect the channel owner's reading and were not independently verified; re-check the current YouTube Help pages.

## Security
No keys, cookies or tokens belong in this folder. Keep them in a git-ignored `.env` in the project root. `.gitignore` excludes media, audio, cookies and key files.
