# Claude Content Creator Skills

Reusable [Claude Code](https://claude.com/claude-code) skills for creating and publishing content with Claude. Each skill is a self-contained folder in `skills/`: drop it into a project and ask Claude to use it.

## Skills

| Skill | What it does |
|---|---|
| [faceless-youtube-engine](skills/faceless-youtube-engine) | Niche-agnostic workflow for faceless YouTube channels (Shorts + long videos): outlier research, visual sourcing, fact gate, word-count and duration gates, timezone-aware scheduling, YouTube Studio upload automation, audit and cleanup. One YAML profile per channel. |

More skills coming. Ideas and pull requests welcome.

## Install a skill

Copy the skill folder into your project:

```bash
git clone https://github.com/Modin-77/claude-content-creator-skills.git
cp -r claude-content-creator-skills/skills/faceless-youtube-engine  <your-project>/.claude/skills/
```

(Use `~/.claude/skills/` instead to make it available in every project.) Then in Claude Code: "Use faceless-youtube-engine to make 10 Shorts."

## Adding a skill to this repo

Create `skills/<skill-name>/SKILL.md` (with `name` and `description` frontmatter), keep secrets out (`.env` only), and add a row to the table above.

## License

MIT
