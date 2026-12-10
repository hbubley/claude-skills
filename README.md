# claude-skills

**TL;DR:** My Claude Code skills (mock coding interviews, a master resume that tailors to each job, README writing, and seeding local databases to test a PR), installed with one command and kept in sync through symlinks.

## Overview

[Claude Code](https://claude.com/claude-code) skills are folders of instructions (and sometimes scripts) that Claude loads when a task matches them. This repo holds the ones I use, so they live in version control and work the same on every machine.

- **[code-interview](skills/code-interview/SKILL.md)**: timed mock coding interviews. Pick a question type, difficulty and language, solve against a real countdown, then get your code tested, answer follow-up questions and receive a scored scorecard. Progress is logged to `~/code-interviews/history.md`.
  *Try:* "give me a medium graph problem in Python"
- **[resume-editor](skills/resume-editor/SKILL.md)**: keeps a master resume with everything you've done, then tailors one-page, ATS-friendly resumes from it for each job. It shows numbered before→after edits, applies only the ones you approve, and never overwrites the original. It also reviews any single resume (PDF, Word or text).
  *Try:* "build my master resume", then "tailor my resume to this job posting"
- **[generate-readme](skills/generate-readme/SKILL.md)**: writes or restructures a repo's README in one format: TL;DR, overview, screenshots, install, usage, configuration and tech stack, plus a Mermaid data-flow diagram for complex apps. It reads the code so commands are real, shows an outline before writing, and captures screenshots of the running app when it can.
  *Try:* "write a README for this repo"
- **[seed-pr-data](skills/seed-pr-data/SKILL.md)**: puts the right test data in your local databases for a PR, branch, uncommitted changes or a pasted SQL query. It maps the diff to every code path, learns the rules the schema and code enforce, writes idempotent seed and cleanup files, dry-runs them in a rolled-back transaction, and applies them only after you approve. It never runs your code or query, never reads credentials, and refuses remote databases. Detailed support is for PostgreSQL.
  *Try:* "seed my local db for PR 482", then "reset my test data"

## Screenshots

Skills run inside Claude Code, so here is the installer instead:

```text
$ ./install.sh
link  code-interview -> ~/.claude/skills/code-interview
link  generate-readme -> ~/.claude/skills/generate-readme
link  resume-editor -> ~/.claude/skills/resume-editor
link  seed-pr-data -> ~/.claude/skills/seed-pr-data
```

## Install

Requirements:
- [Claude Code](https://claude.com/claude-code)
- Python 3 (for resume-editor, which sets up its own libraries on first use)
- Optional: the VS Code `code` command, which code-interview uses to open each session
- For seed-pr-data: a local database and its client (`psql` for Postgres) or Docker; `gh` helps read PRs but git works as a fallback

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
/seed-pr-data [PR-number | branch | ticket | SQL query]
```

Or just describe the task ("review my resume", "this README is a mess"), and Claude picks the matching skill.

### Resume workflow

1. **Build your master once:** "build my master resume from resume.pdf". Point it at notes or old resumes too. It asks about gaps (metrics, dates, team size) and saves `master.json` and `master.pdf`. There's no page limit.
2. **Tailor per job:** "tailor my resume to <posting link>". It starts from the master, proposes edits, and fits the result to one page.
3. **New facts go back to the master:** anything you mention while tailoring is offered as an addition to the master, so the next resume has it.

To rebuild a resume yourself and check it fits on one page:

```bash
PY=$(bash skills/resume-editor/scripts/setup.sh)
$PY skills/resume-editor/scripts/build_resume.py ~/Documents/resumes/master.json out.pdf --max-pages 1
```

```text
fit: 2 page(s), target 1
fit: about 4 line(s) past page 1
fit: lines whose last wrapped line has only 1-2 words (shorten these first):
  - [1 word(s)] Cut shipment lookup times from about 2 seconds to under 200 ms with PostgreSQL indexing and…
wrote out.pdf
```

Where things are saved:

| Skill | Output |
|---|---|
| code-interview | Session files and history in `~/code-interviews/` |
| resume-editor | Master resume (`master.json`, `master.pdf`) and tailored resumes in `~/Documents/resumes/`; edited copies of other resumes next to the original; Python libraries in `~/.cache/resume-editor-venv` |
| generate-readme | `README.md` (and `docs/screenshots/`) in the repo you're working on |
| seed-pr-data | Seed and cleanup `.sql` files in a temp directory outside the repo (paths are shown before anything is applied); approved rows in your local database |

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
- seed-pr-data scripts: Bash, PostgreSQL catalog queries run with `psql`, and Python 3 (standard library only)

## Project structure

```text
skills/
  <skill-name>/
    SKILL.md       # frontmatter (name, description) + instructions
    references/    # longer docs the skill reads when needed
    scripts/       # helper scripts the skill runs
    evals/         # test cases: a prompt, input files and grading criteria
install.sh         # symlinks skills/ into ~/.claude/skills/
```

## Adding a skill

1. Create `skills/<skill-name>/SKILL.md` (YAML frontmatter with `name` and `description`, then instructions).
2. Put supporting docs in `skills/<skill-name>/references/` and scripts in `skills/<skill-name>/scripts/`.
3. Add test cases in `skills/<skill-name>/evals/<case>/` (`prompt.md`, `case.yaml`, `files/`, `graders/`), following the existing ones.
4. Run `./install.sh` and add the skill to the Overview list above.
