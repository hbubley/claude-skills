# claude-skills

My personal collection of [Claude Code](https://claude.com/claude-code) agent skills.

## Skills

| Skill | What it does |
|-------|--------------|
| [code-interview](skills/code-interview/SKILL.md) | Timed mock coding interviews: pick a question type, solve against the clock, then get tested, asked follow-up questions, and scored on a hiring rubric. Progress is logged to `~/code-interviews/history.md`. |
| [generate-readme](skills/generate-readme/SKILL.md) | Writes or restructures a repo's README in one consistent format: TL;DR at the top, then overview, screenshots, install, usage, configuration and tech stack, plus a Mermaid data-flow diagram for complex apps (after asking). Reads the code so commands are real, shows an outline before writing, and captures screenshots of the running app when it can. |
| [resume-editor](skills/resume-editor/SKILL.md) | Reviews a resume (PDF, Word or text) and proposes numbered before→after edits for writing, typos and structure. Give it a role or job posting to make it ATS-friendly for that job. Applies only the edits you approve, suggests a file name (using the posting's naming rule if it has one), and saves a new copy without touching the original. |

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
