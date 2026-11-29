# Claude Content Creator Skills

[![ci](https://github.com/Modin-77/claude-content-creator-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/Modin-77/claude-content-creator-skills/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Reusable [Claude Code](https://claude.com/claude-code) skills that turn Claude into a content production team.** Drop a skill into your project, tell Claude what you want, and it follows a tested workflow with hard quality gates instead of improvising.

## Skills

| Skill | What it does |
|---|---|
| [**faceless-youtube-engine**](skills/faceless-youtube-engine) | Run a faceless YouTube channel (Shorts + long videos) from one YAML profile: outlier research, visual sourcing, fact-check gate, word-count/duration gates, timezone-aware scheduling, YouTube Studio upload automation, audit and cleanup. |
| [**fact-check-gate**](skills/fact-check-gate) | Block any script until every number, date, name and quote is sourced and marked VERIFIED/CORRECTED/REMOVED. Batches of 15-20, independent checker for high-stakes claims, plus `check_facts.py` (no dependencies) that fails if the script says anything numeric or quoted that is not on the list. |

More coming (Studio scheduling, hooks and outlier research as standalone skills). Star the repo to follow along.

## Why this exists

It was extracted from a real run: a 47-Short batch researched, fact-checked, rendered and scheduled two a day in one overnight session. The mistakes of that run became five hard gates every video now has to pass:

1. **Profile first**: no research or writing until a channel profile is loaded.
2. **Small-batch fact gate**: verify 15-20 claims at a time.
3. **Visual-first gate**: verified images exist before the script is written.
4. **Hard duration gate**: word cap before narration, measured length after rendering.
5. **Audit gate**: every Studio page is checked before any cleanup.

## Try it in 60 seconds (no accounts, no API keys)

Needs Python 3.10+, `pyyaml`, and ffmpeg on PATH.

```bash
git clone https://github.com/Modin-77/claude-content-creator-skills.git
cd claude-content-creator-skills
python -m pip install pyyaml
python skills/faceless-youtube-engine/examples/demo-episode/run_demo.py
```

Real output of the gates plus a render, from a clean checkout:

```
1 episodes checked, 0 problems
wrote .../short-demo-episode/out/short-demo-episode.mp4  28.7s  (4 scenes, 4 images, silent)
```

The demo uses placeholder images and the bundled ffmpeg example renderer. It proves the pipeline wiring; real channels bring their own images, voice and renderer.

## Fact gate in one command

```bash
python skills/fact-check-gate/scripts/check_facts.py skills/fact-check-gate/examples/fail   # BLOCKED: unverified claim, 1-domain KEY claim, unlisted number, unlisted quote
python skills/fact-check-gate/scripts/check_facts.py skills/fact-check-gate/examples/pass   # PASS
```

## Use it with Claude Code

```bash
cp -r skills/faceless-youtube-engine  <your-project>/.claude/skills/
```

(`~/.claude/skills/` makes it available everywhere.) Then ask: *"Use faceless-youtube-engine to make 10 Shorts."* Claude asks which profile to load, or builds a new one from 5 questions.

## Add your niche in 2 minutes

Copy `skills/faceless-youtube-engine/profiles/_template.yaml` to `profiles/<niche>.yaml`, set your timezone, word counts, visual source and voice. Profiles included: `fortune-ruin` (history documentaries), `demo-shorts` (generic quick start). Contributions of niche profiles are welcome.

## Honest limits

- The skill does not ship a studio-grade renderer or voice engine; it ships an ffmpeg example and calls whatever renderer your profile names.
- YouTube Studio automation relies on page selectors that change; they are isolated in one file to fix quickly.
- It cannot promise views or subscribers. It makes production consistent and policy-safe; topics and storytelling still decide results.

## Roadmap
- [x] Standalone `fact-check-gate` skill
- [ ] Standalone `youtube-studio-scheduler` skill
- [ ] Captions + music in the example renderer
- [ ] More niche profiles (rankings, tech, science, 3D history)

Contributing: see [CONTRIBUTING.md](CONTRIBUTING.md). MIT licensed.
