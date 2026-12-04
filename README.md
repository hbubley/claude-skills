# claude-skills

My personal collection of [Claude Code](https://claude.com/claude-code) agent skills.

## Skills

| Skill | What it does |
|-------|--------------|
| [code-interview](skills/code-interview/SKILL.md) | Timed mock coding interviews: pick a question type, solve against the clock, then get tested, asked follow-up questions, and scored on a hiring rubric. Progress is logged to `~/code-interviews/history.md`. |

## Install

```bash
git clone <this-repo-url> claude-skills
cd claude-skills
./install.sh
```

`install.sh` symlinks each folder in `skills/` into `~/.claude/skills/`, so edits in this repo take effect immediately.

## Adding a skill

1. Create `skills/<skill-name>/SKILL.md` (YAML frontmatter with `name` and `description`, then instructions).
2. Put supporting docs in `skills/<skill-name>/references/` and scripts in `skills/<skill-name>/scripts/`.
3. Run `./install.sh` and add a row to the table above.
