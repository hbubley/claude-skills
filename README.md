# claude-skills

**TL;DR:** My Claude Code skills (mock coding interviews, resume editing, README writing), installed with one command and kept in sync through symlinks.

## Overview

[Claude Code](https://claude.com/claude-code) skills are folders of instructions (and sometimes scripts) that Claude loads when a task matches them. This repo holds the ones I use, so they live in version control and work the same on every machine.

- **[code-interview](skills/code-interview/SKILL.md)**: timed mock coding interviews. Pick a question type, difficulty and language, solve against a real countdown, then get your code tested, answer follow-up questions and receive a scored scorecard. Progress is logged to `~/code-interviews/history.md`.
  *Try:* "give me a medium graph problem in Python"
- **[resume-editor](skills/resume-editor/SKILL.md)**: reviews a resume (PDF, Word or text) and proposes numbered before→after edits for writing, typos and structure. Give it a role or job posting to make it ATS-friendly for that job. It applies only the edits you approve, suggests a file name (using the posting's naming rule if it has one) and saves a new copy without touching the original.
  *Try:* "tailor my resume to this job posting"
- **[generate-readme](skills/generate-readme/SKILL.md)**: writes or restructures a repo's README in one format: TL;DR, overview, screenshots, install, usage, configuration and tech stack, plus a Mermaid data-flow diagram for complex apps. It reads the code so commands are real, shows an outline before writing, and captures screenshots of the running app when it can.
  *Try:* "write a README for this repo"

## Screenshots

Skills run inside Claude Code, so here is the installer instead:

```text
$ ./install.sh
link  code-interview -> ~/.claude/skills/code-interview
link  generate-readme -> ~/.claude/skills/generate-readme
link  resume-editor -> ~/.claude/skills/resume-editor
```

## Install

Requirements:
- [Claude Code](https://claude.com/claude-code)
- Python 3 (for resume-editor, which sets up its own libraries on first use)
- Optional: the VS Code `code` command, which code-interview uses to open each session

```bash
git clone https://github.com/hbubley/claude-skills.git
cd claude-skills
./install.sh
```

`install.sh` symlinks each folder in `skills/` into `~/.claude/skills/`, so edits in this repo take effect immediately. It's safe to re-run, and it skips any real (non-symlink) folder that already has the same name.

## Usage

Start a skill by name in Claude Code:

```text
/code-interview
/resume-editor
/generate-readme
```

Or just describe the task ("review my resume", "this README is a mess"), and Claude picks the matching skill.

Where things are saved:

| Skill | Output |
|---|---|
| code-interview | Session files and history in `~/code-interviews/` |
| resume-editor | A new resume file next to the original; Python libraries in `~/.cache/resume-editor-venv` |
| generate-readme | `README.md` (and `docs/screenshots/`) in the repo you're working on |

## Configuration

| Variable | Default | What it does |
|---|---|---|
| `CLAUDE_SKILLS_DIR` | `~/.claude/skills` | Where `install.sh` creates the symlinks |
| `RESUME_EDITOR_VENV` | `~/.cache/resume-editor-venv` | Where resume-editor keeps its Python environment |

```bash
CLAUDE_SKILLS_DIR=~/other/skills ./install.sh
```

## Tech stack

- Skills: Markdown (`SKILL.md` with YAML frontmatter)
- Installer: Bash
- resume-editor scripts: Python 3 with pypdf, python-docx and reportlab

## Project structure

```text
skills/
  <skill-name>/
    SKILL.md       # frontmatter (name, description) + instructions
    references/    # longer docs the skill reads when needed
    scripts/       # helper scripts the skill runs
    evals/         # test cases (resume-editor)
install.sh         # symlinks skills/ into ~/.claude/skills/
```

## Adding a skill

1. Create `skills/<skill-name>/SKILL.md` (YAML frontmatter with `name` and `description`, then instructions).
2. Put supporting docs in `skills/<skill-name>/references/` and scripts in `skills/<skill-name>/scripts/`.
3. Run `./install.sh` and add the skill to the Overview list above.
