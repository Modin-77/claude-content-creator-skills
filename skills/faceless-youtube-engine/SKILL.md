---
name: faceless-youtube-engine
description: Niche-agnostic production and publishing workflow for faceless YouTube channels (Shorts and long videos). Loads a channel profile from profiles/, then runs research, visual sourcing, scripting, fact checks, duration gates, rendering, YouTube Studio scheduling, audit and cleanup. Use when the user says "make a video / a batch of Shorts", "schedule uploads", "new channel profile", or asks to audit or relink scheduled uploads.
---

# faceless-youtube-engine

One engine, many channels. Everything that differs between channels (niche, formats, word counts, visual sources, voice, tags, timezones, disclaimers) lives in `profiles/<name>.yaml`. This file is the workflow; it never contains niche rules.

Skill folder: the directory containing this file. Run scripts from the PROJECT ROOT (the channel's working folder) as
`python <skill>/scripts/<script>.py --profile <name> ...`. Paths inside profiles are relative to that root (`--root` overrides).

## Step 0: Profile first (gate 1)
1. List `profiles/*.yaml` (ignore `_template.yaml`). Ask the user which profile to use, or whether to create a new one.
2. New profile = 5 questions, then copy `profiles/_template.yaml` to `profiles/<niche>.yaml` and fill it:
   1. What is the niche and who is the audience (country, age, interest)? Where do they live (timezone)?
   2. Which formats: Shorts, long videos, or both, and target length / word count?
   3. What visuals: archival public-domain photos, stock b-roll, AI/3D renders, screen captures, data charts, or the owner's own folder?
   4. What voice/narration and hook style (and any required disclaimer or policy limits, e.g. no advice)?
   5. Upload cadence, the owner's own timezone, and the preferred publish times for viewers?
3. Run `python scripts/engine_profile.py <name>` to confirm it loads. Read the profile back to the user in 6-8 lines and get a yes. NEVER research or write before the profile is loaded and confirmed.
4. Re-read the profile's `policy`, `visuals.forbidden` and `style.never` and obey them for the whole session. If the user's request conflicts, say so plainly and propose the compliant option.

## Pipeline (run per batch; Shorts and long videos use the same gates)

### 1. Topics (references/research-and-hooks.md)
Find outlier patterns for small channels, score topics, fill `templates/batch_topics.md`. Get the user's approval of the topic list unless they have told you to run autonomously.

### 2. Visual-first gate (gate 3) (references/visual-sourcing.md)
For each approved topic, collect and verify visuals per the profile's mode BEFORE any script exists. Contact sheets, reject mismatches, count what survives. `validate_batch.py --stage assets` must pass (>= `min_visuals`). Topics that fail are dropped or swapped; do not "script around" a thin asset set.

### 3. Small-batch fact gate (gate 2) (references/quality-and-duration-gates.md)
Research and verify in blocks of `facts.batch_size` (15-20) against reliable sources. Write `facts.md` in the profile's format. Use a separate subagent for high-stakes claims. AI-generated topic lists are leads, not facts.

### 4. Script
Write to the profile's word window, hook style and loop rules (numbers as digits). Do not write audio until `validate_batch.py --stage script` passes: word count, title length, loop ending, every number in a verified fact.

### 5. Narrate and render
Use `pipeline_commands` from the profile (narrate -> fetch -> contact -> render). Fix pronunciations in the profile's pronunciation file. Encode Shorts to `encode.max_mb`.

### 6. Hard duration gate (gate 4)
`validate_batch.py --profile <name> --stage render` must exit 0 BEFORE opening Studio: rendered length within the profile's seconds range, upload file under the size limit, payload title/tags/disclaimer valid. If anything overshoots, trim the narration (cut a clause, never a verified number), re-narrate, re-render. Run `--calibrate` after the first 5-10 renders and update `wps_estimate` so the next batch lands inside the window.

### 7. Schedule and upload (references/studio-publishing.md)
1. Create `items.json` (folder, title, description, tags), then `scripts/schedule.py --profile <name> --items items.json --start <audience-local date> [--existing existing.json] --write-payloads`. Give the user the first/last publish dates in THEIR timezone.
2. Upload with `scripts/studio/studio_helper.js` through Claude in Chrome, one video per cycle. Tick every row immediately with `up_next.py mark`. Mind the user's usage limit: progress must survive a cutoff.
3. Do not answer paid-promotion or altered-content questions differently from the payload without the profile's rule.

### 8. Audit and cleanup gate (gate 5)
1. Paginated Studio audit: `studio/audit_scheduled.js`, then `audit_compare.py` over the whole date range. Fix gaps before anything else.
2. Spot-check 2-3 scheduled items (date, title, tags, paid/AI answers, disclaimer, processing).
3. Update `relink_schedule.md` (`templates/relink_schedule.md`): list every long video's Shorts, and log Shorts that have no long video yet.
4. Only then: `cleanup.py --profile <name> --all --spot-checked` (dry run first, then `--yes`).
5. Write a memory/notes entry (what was scheduled, weak items, when the queue runs out), and tell the user.

## Universal rules (apply to every profile)
- Honest reporting: say plainly what is weak (thin images, over-length items, dropped topics) and what is not done. Never claim a check passed that was not run.
- Titles and thumbnails must match the video. No fake quotes, no invented facts.
- Never print or commit API keys, cookies or tokens (`.env` only, git-ignored). Never hardcode absolute local paths in the skill.
- Ask before installing software; prefer free tools.
- Never push to a git remote without asking.
- Confirm before deleting anything the user cannot regenerate (cleanup only removes the profile's named generated files).

## Engine boundary
This skill owns the workflow, gates, scheduling, validation, Studio automation and cleanup. The renderer (Remotion/Kokoro/Blender/ffmpeg scripts that actually draw frames and synthesise voice) is channel-specific code that lives in the project and is called through the profile's `pipeline_commands`. For Fortune & Ruin that is the project's `tools/` folder. A new channel either reuses a compatible renderer or fills `pipeline_commands` with its own.

## Files
- `profiles/_template.yaml`, `profiles/fortune-ruin.yaml`
- `references/research-and-hooks.md`, `visual-sourcing.md`, `quality-and-duration-gates.md`, `studio-publishing.md`
- `scripts/`: `engine_profile.py` (loader), `validate_batch.py`, `schedule.py`, `up_next.py`, `audit_compare.py`, `cleanup.py`, `studio/studio_helper.js`, `studio/audit_scheduled.js`
- `templates/`: `batch_topics.md`, `schedule.md`, `relink_schedule.md`
