# claude-skills

**TL;DR:** My Claude Code skills (mock coding interviews, resume editing, README writing), installed with one command and kept in sync through symlinks.

## Overview

[Claude Code](https://claude.com/claude-code) skills are folders of instructions (and sometimes scripts) that Claude loads when a task matches them. This repo holds the ones I use, so they live in version control and work the same on every machine.

- **[code-interview](skills/code-interview/SKILL.md)**: timed mock coding interviews. Pick a question type, difficulty and language, solve against a real countdown, then get your code tested, answer follow-up questions and receive a scored scorecard. Progress is logged to `~/code-interviews/history.md`.
  *Try:* "give me a medium graph problem in Python"
- **[resume-editor](skills/resume-editor/SKILL.md)**: keeps a master resume with every fact about your career (no page limit), and tailors one-page, ATS-friendly resumes from it for each job posting. It also reviews any resume (PDF, Word or text) for writing, typos and structure. It proposes numbered before→after edits and applies only the ones you approve. It saves a new copy without touching the original, and offers to add anything new you mention to the master.
  *Try:* "tailor my resume to this job posting" or "build my master resume"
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
| resume-editor | Master resume (`master.json`, `master.pdf`) and tailored resumes in `~/Documents/resumes/`; edited copies of other resumes next to the original; Python libraries in `~/.cache/resume-editor-venv` |
| generate-readme | `README.md` (and `docs/screenshots/`) in the repo you're working on |

## Configuration

| Variable | Default | What it does |
|---|---|---|
| `CLAUDE_SKILLS_DIR` | `~/.claude/skills` | Where `install.sh` creates the symlinks |
| `RESUME_EDITOR_VENV` | `~/.cache/resume-editor-venv` | Where resume-editor keeps its Python environment |
| `RESUME_DIR` | `~/Documents/resumes` | Where resume-editor keeps the master resume and tailored resumes |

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
