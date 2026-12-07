---
name: generate-readme
description: Write or restructure a project's README.md in a consistent house format — TL;DR at the very top, then overview, screenshots, install, usage, configuration and tech stack, plus a Mermaid data-flow diagram when the app is complex enough to need one. Reads the codebase so every command and feature is real, keeps what a current README already says, shows an outline and asks before writing, and captures screenshots of the running app when it can. Use this whenever the user asks to write, generate, create, improve, update, clean up or redo a README, document a repo or project for GitHub, make a project "presentable" or portfolio-ready, or says a README is missing, outdated or messy, even if they don't say "skill".
---

# Generate README

Write a README that lets a stranger understand the project in five seconds and run it in five minutes, using the same structure for every repo so the user's projects read as one portfolio.

## Plain language first

This matters more than anything else in the format. Write in the simplest terms you can, so anyone can read it quickly.

- Pick the word that says it in the fewest words. A precise word like "leverage" or "orchestrates" is fine when it saves a sentence of explanation. The goal is less reading, not the simplest vocabulary.
- Keep sentences short: one idea each. If a sentence needs a comma or two to hold together, split it.
- Cut filler. Every sentence should tell the reader something they need. Drop intros like "This project aims to...", "It's worth noting that...", "In order to...", and closing summaries that repeat what was already said.
- No jargon. Don't use specialist terms a general reader wouldn't know (e.g. "idempotent", "hydration", "fan-out"). Say what it does in plain words instead. Names of real tools, commands and files are fine.
- Prefer a short list or a code block over a paragraph.
- When in doubt, make it shorter.

Before finishing, reread the README as a newcomer would and simplify any line that takes effort to understand.

## The format

Sections in this order. Leave a section out when it truly doesn't apply (no screenshots for a library with no UI, no configuration for a zero-config CLI), rather than padding it.

1. **`# <Project name>`**
2. **TL;DR**: right under the title, before anything else. One sentence, ideally under 25 words: what it is, what it does, for whom. Written as `**TL;DR:** ...`. This is the line people read before deciding to read anything else, so make it concrete ("Runs custom apps — news alerts, live scores, weather — on a Ulanzi pixel clock") rather than abstract ("A flexible, extensible platform").
3. **Overview**: a short paragraph on the problem it solves and how, then the main features as a bullet list. Only features that exist in the code.
4. **Screenshots**: images of the real app (see "Screenshots" below). A GIF is great for anything animated.
5. **Install**: prerequisites with versions (from `engines`, `.nvmrc`, `python_requires`, Dockerfile...), then numbered, copy-pasteable steps from clone to installed. Use the real clone URL from `git remote` when there is one.
6. **Usage**: how to run it and do the main thing, with at least one real example: the command and what you'll see. List the useful scripts (`npm run dev`, `make test`...) in a short table or list with one line each.
7. **Configuration**: every environment variable and config file the code reads, with a short example (point at an existing `.env.example` / `*.example.json` if there is one), and what each important setting does. Never print real secret values; read config from example files, not from the user's real `.env`.
8. **Tech stack**: a short list (language, framework, key libraries, external APIs/services). Name external services honestly, e.g. "ESPN's public (unofficial) scoreboard API".
9. **Data flow** *(only when warranted, and only after asking; see below)*: a Mermaid flowchart.
10. **Optional sections when they apply**, short: Project structure (repos with many top-level folders, or where you add new modules, e.g. "apps live in `src/apps/`"), Known issues / Roadmap, Credits (outside APIs, assets, inspiration), and License (one line, only when a LICENSE file or `license` field exists; don't add one on your own).

Style: plain words and short sentences (see "Plain language first"), scannable headings, code blocks for anything the reader types. Use the project's real names for commands, files and settings. No badge walls, no emoji headings (unless the existing README uses them and the user likes them), no marketing filler ("blazing fast", "seamless", "powerful").

## Workflow

### 1. Survey the repo

Read enough to describe the project accurately:
- the existing README and any docs/ folder
- manifests: `package.json`, `pyproject.toml`, `requirements.txt`, `go.mod`, `Cargo.toml`, `Gemfile`... (name, description, scripts, engines, dependencies, license)
- entry points and top-level structure (`src/index.*`, `main.*`, `app/`, routes, CLI definitions)
- config: `.env.example`, `*.example.*`, config loaders (grep for `process.env`, `os.environ`, `getenv`, config file reads)
- `Dockerfile`, `docker-compose.yml`, Makefile, CI workflows (they often show the real setup steps)
- `git remote -v` for the clone URL; existing images in `docs/`, `screenshots/`, `assets/`
- signs of a UI: a web frontend, a local server with pages, a mobile app, a TUI

Every command you put in the README should come from what you read (a script in the manifest, a Makefile target, a documented CLI flag). If you can't confirm a step, ask instead of guessing.

### 2. Decide on a diagram

A data-flow diagram is worth it when the data passes through several distinct parts that a reader can't see from a file list: multiple services, external APIs feeding a pipeline, queues or workers, a database plus cache, a device or hardware link, scheduled jobs. A single-page app with one API, a CLI or a library usually doesn't need one. If the project looks complex enough, ask in the outline (step 3) whether to include one. If it doesn't, don't mention it.

When included, use a Mermaid `flowchart LR` (GitHub renders it), 5–12 nodes, labeled edges saying what data moves, and node names that match the code (module or service names).

### 3. Show the outline and ask

Before writing anything, send one message with:
- the TL;DR line you plan to use (it's the most important sentence, so let the user react to it)
- each section heading with a one-line summary of what goes in it
- if a README exists: what you're keeping, what you're moving, and what's new or removed (and why, e.g. "dropping the setup section's `yarn` steps; the repo uses npm")
- the screenshot plan: what you'll capture and how (e.g. "start `npm run dev` and capture the dashboard at localhost:3000"), or what you need from the user
- the diagram question, only if step 2 says it's warranted
- anything you couldn't work out (live demo URL, who it's for, a step you couldn't confirm)

Then stop and wait for the reply. The user may change sections, the TL;DR or the screenshot plan.

### 4. Screenshots

Try to capture them yourself; fall back to asking.
- **Can capture**: the app has a UI you can start locally without secrets or accounts (a web app, a local dashboard, a dev server). Start it with the project's own script, open it with whatever browser tool this session has (load its skill first: claude-in-chrome, the built-in browser, or headless Playwright/Chromium via `npx playwright screenshot <url> <file>`), and save PNGs to `docs/screenshots/<descriptive-name>.png`. Capture the 1–3 views that best show what the app does. Stop any server you started.
- **Can't capture**: it needs hardware (a device, a display), real credentials, a login, paid APIs, or a mobile build; or there's no browser tool. Ask the user for images (they can drop files into `docs/screenshots/`), or, if they'd rather finish later, leave a clearly marked placeholder: `<!-- TODO: screenshot of <what> → docs/screenshots/<name>.png -->`. A CLI's terminal output in a code block is a fine substitute for a screenshot.
- Never enter credentials, sign up for anything, or hit paid APIs to get a screenshot.

Reference images with relative paths and alt text: `![Dashboard showing live scores](docs/screenshots/dashboard.png)`.

### 5. Write and check

Write `README.md` at the repo root (a project folder inside a monorepo gets its own README in that folder). Then check:
- the TL;DR is the first thing after the title
- the wording is plain and easy to read, with no filler (see "Plain language first")
- every command, script, file path and env var mentioned exists in the repo
- relative links and image paths resolve
- nothing from the old README that the user wanted kept went missing
- no secrets, personal paths (`/Users/<name>/...`) or local IPs from a real config made it in

Tell the user what you wrote, what screenshots were captured or still need adding, and anything left as a TODO. Don't commit or push unless they ask.

For a filled-in example of the format, see `references/example.md`.
