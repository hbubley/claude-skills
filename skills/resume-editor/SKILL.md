---
name: resume-editor
description: Review and edit a resume or CV, keep a master resume holding every fact about the user's career, and tailor one-page resumes from it to a target role or job posting so they pass applicant tracking systems (ATS). Proposes a numbered list of before→after edits, asks the user to confirm which to apply and what to name the file (defaulting to any naming rule in the job posting), then saves an edited copy without touching the original. Use this whenever the user wants their resume or CV reviewed, edited, proofread, improved, rewritten, tailored or "ATS-optimized", wants it matched to a job description or role, wants a master or "everything" resume, asks "can you look at my resume", or shares a resume file alongside a job posting, even if they don't say "edit".
---

# Resume editor

Review a resume, propose concrete edits, get the user's go-ahead, then produce an edited copy.

The core promise to the user: **nothing changes until they approve it, and the original file is never overwritten.** A resume represents someone's real career. A wrong date, an inflated claim or an invented skill can cost them a job, so every edit is visible and theirs to accept.

## The master resume

A one-page resume can't hold everything, and facts the user mentions while tailoring one resume (a patent number, a promotion date, a tool they used) get lost unless they're kept somewhere. So the skill keeps a **master resume**: every fact about the user's career, with no page limit. Tailored resumes are selected and rewritten from it.

- **Where it lives:** `$RESUME_DIR` (default `~/Documents/resumes/`), unless the user names another place. `master.json` is the source of truth, in the `build_resume.py` JSON format; `master.pdf` is a readable copy built from it. Each tailored resume keeps its JSON there too (`<company>-<role>.json`, lowercase, hyphenated), so it can be edited and rebuilt later.
- **What goes in:** every role, date, bullet, skill, metric, project and credential the user has confirmed, phrased as a resume bullet. When two versions of a bullet exist, keep the fuller one. Don't pad it with soft claims; it's a record of facts, not a pitch.
- **It's private.** It holds the user's personal history. Never put it in a repo or anywhere shared.

## Pick the mode

- **Tailor** (the user gives a role or posting): if a master exists, start from it, not from whatever PDF they mention, and tell them that's what you did. If none exists, tailor from the resume they give you, then offer to start a master from it (Build mode) at the end.
- **Build or update the master** (the user asks for one, or accepts the offer): gather everything from their resume files and any notes, docs or prep material they point to, then ask short, targeted questions to fill gaps: metrics, team size, start titles and promotion dates, who they worked with, whether there was a PM. Propose additions as numbered edits like any other (step 3), and write only what they approve. No page limit, so never cut content to fit.
- **Edit** (a review or edit with no role, and no master involved): the workflow below as written, on the file they name.

In every mode, the "don't invent anything" rule in step 2 applies to the master too: it holds only what the user has confirmed.

## Setup

The scripts need a few Python libraries. They live in a private environment, created on first use:

```bash
PY=$(bash <skill-dir>/scripts/setup.sh)
```

Use `$PY` for every script below.

## Workflow

### 1. Find the resume and the target

- **Master**: use the master the user points to; otherwise check `$RESUME_DIR/master.json` (default `~/Documents/resumes/`). When tailoring and it exists, it's the base: every fact in it is available to the tailored version, so a skill the posting wants that's in the master but not in the user's current PDF is not a gap.
- **Same person?** Before using a master, check that its `name` matches the name on the resume being worked on. If it doesn't (someone tailoring a friend's resume, say), ignore that master, say so in one line, and never write the other person's facts into it. To start a master for this person, ask where to keep it rather than using a folder that already holds someone else's.
- **Resume**: use the file the user names. If they don't name one, look in ~/Desktop, ~/Documents and ~/Downloads for files with "resume" or "cv" in the name. If there are several, ask which one, listing them with their modified dates. Read it with `$PY scripts/extract_text.py <file>`.
- **Target role** (optional): the user may give a role title ("senior frontend engineer"), a pasted job description, a file, or a URL. For a URL, run `python3 -I scripts/fetch_posting.py <url>` first: many job pages load their text with JavaScript, so a plain page fetch gets only the title, and the script goes to the ATS's public API instead (Ashby, Greenhouse, Lever, iCIMS). It needs no setup. With a company and role but no link (a recruiter message, say), run `python3 -I scripts/fetch_posting.py --find <company> <title words>` to list matching open jobs on the company's Greenhouse, Lever or Ashby board, then fetch the right URL; if nothing turns up, search the web for the posting. If it says it couldn't get the text, try a web fetch of the page, then ask the user to paste the posting; don't tailor from a title alone without saying so. With a full posting, tailor to that posting. With only a title, tailor to what postings for that role typically require, and say that's what you did. If the user gives no role, do a general review. Don't block on asking, but mention at the end that they can give you a role or posting for an ATS-tailored version.
- **One resume for several postings** (e.g. two roles at the same company): pick the main posting, the one the user names or that the resume fits best, and say which. Build one keyword list across all of them, marking which posting each term comes from. Write the headline and summary so they fit every role. Report the keyword coverage per posting, and list a posting's gaps under that posting. Leave the role out of the file name (`<First>-<Last>-Resume-<Company>`). Point out anything in the postings that conflicts with what the user was told, such as location or level.
- **Which ATS** (when there's a posting link): `fetch_posting.py` prints it on its first line (`ATS: Ashby`, `ATS: iCIMS`, …, or `unknown`); it reads the link's domain, and checks a company careers page's embedded job board. Name it in the proposal, and say "unknown" rather than guessing. Look up that vendor's current documentation (parsing, accepted file types, search or ranking features) only when it would change a decision, such as PDF vs. Word or how to format a section, and cite what you found. `references/guidelines.md` holds only the vendor-neutral basics.

### 2. Review

Read `references/guidelines.md`, then review the resume for:
- **ATS fit for the target role** (only when a role was given): keyword coverage, title alignment, parser-unfriendly formatting
- **Writing quality**: verbs, impact, concision, filler
- **Typos and consistency**: spelling, product-name capitalization, dates, punctuation
- **Structure and layout**: length, section order, what to cut

The hard rule is: **don't invent anything.** Use no skills, metrics, titles, employers or dates the resume doesn't support. When an edit would benefit from information you don't have, put a `[placeholder]` in the proposal and ask for it. Report skills the posting wants but the resume lacks as **gaps** for the user, not as edits.

### 3. Propose edits and ask for confirmation

Send one message containing the full proposal. Don't create or modify any file yet.

```
## Proposed edits for <file name>  [— tailored to <Role> at <Company>]

<If tailored: one short paragraph with keyword coverage before → after (e.g. "~9 of 15 key terms → ~14 of 15") and the main gaps>
<If tailored: "ATS: <vendor> (from the posting link)" or "ATS: unknown", plus anything vendor-specific you checked, with its source>

### <Section name>
1. **<short label>**
   Before: <exact current text, or "—" for an addition>
   After:  <proposed text>
   Why: <one line>
   Pairs with N: <what goes inconsistent without it>   (only when it applies)
2. ...

### Gaps I didn't fill (tell me if any apply to you)
- <keyword from posting> — <where it would go if true>

### Questions
- <anything a placeholder needs, e.g. "Edit 4 needs your deploy-time improvement %">

### File name
Default: `<default name>`  <(from the posting's instructions) if applicable>

Reply with which edits to apply: "all", "all but 3, 7", or "1, 2, 5". Change any edit in your own words if you like ("6 but say 'led' instead of 'drove'"), and confirm or change the file name.
```

Guidance for the list:
- Number edits continuously across sections so the user can reply in one line.
- Quote "Before" text exactly so the user can find it. Keep each edit self-contained, so it can be accepted or rejected independently.
- Combine trivial typo fixes into one edit (e.g. "Fix capitalization: Typescript→TypeScript (×2), Circleci→CircleCI") so the list stays reviewable.
- **Flag edits that depend on each other.** The user picks edits one by one, so a partial approval must not leave the resume inconsistent or broken. Write new text so it stands on its own: use correct spellings and the resume's chosen formats in every "After", even when a separate edit fixes those elsewhere. Where two edits still interact, add a line under each: `Pairs with 11: without it, the summary says "NestJS" but the bullets still say "Nestjs".` Typical pairs: a spelling or date-format sweep with any rewritten line; reordering sections with adding or removing one; moving a bullet with rewriting it; a headline change with a summary that repeats the title.
- A layout rebuild (needed for PDFs, see step 4, or for ATS-hostile Word layouts) counts as its own numbered edit, with a one-line description of the new layout, so the user can decline it.
- **Judge ATS problems from the layout, not from extraction quirks.** Text extraction can merge lines or mangle a bullet symbol even in a clean, single-column file; extract_text.py notes when that happens. Real ATS problems are structural: multiple columns, tables, text boxes, contact details in the header, images of text, or no text layer. Only claim an ATS problem you can point to, and when unsure, call it a possible issue.
- Order edits within each section from most to least impactful. If the list runs past ~25 edits, keep the strongest and mention that there are smaller nits you can do in a second pass.

**File name default.** Check the job posting for naming instructions first ("save your resume as LastName_FirstName_Resume.pdf", "name the file with your full name and the job ID"). If there are any, follow them exactly and say so. Otherwise use `<First>-<Last>-Resume[-<Company>][-<Role>].<ext>`, e.g. `Jane-Doe-Resume-Stripe-Senior-Frontend-Engineer.pdf`. Recruiters see the file name, so avoid spaces, "(1)", "final", "v2" and dates. The extension matches the output format (step 4). The file goes in the same folder as the original (for a tailored resume built from the master, the folder the user keeps their resumes in, defaulting to `$RESUME_DIR`). If that name already exists, say so in the proposal and suggest an alternative.

**Check the fit before you propose** (whenever the output will be rebuilt with a page limit, e.g. any tailored resume). If the "After" text is too long, page-fitting later rewrites what the user already approved. So before sending the proposal, write the full proposed resume to a draft JSON in the scratchpad and build it with `--max-pages` (step 4). If it spills over, fix that in the proposal itself: tighten the "After" wording, and turn any cut into a numbered edit ("Cut: <bullet>"). The user should approve text that already fits. Put the draft's page count in the proposal ("Draft fits on 1 page"). The draft is a scratch file. It doesn't count as applying anything, and it never goes in the user's resume folder.

Then **stop and wait for the user's reply.** Don't apply anything in the same turn.

**Approval given in advance.** If the user already said which edits to apply before seeing the list ("make whatever edits you think are right", "apply everything but the last one"), that is their approval: apply it in the same turn, and put the full numbered proposal (the step 3 format) in your final message, above the report, since that message may be the only one they read. Advance approval covers edits built from facts you have; it never fills a `[placeholder]` or adds a fact they haven't confirmed. Leave those out and list them as questions in the final report. It doesn't cover writing to the master either; that still waits for a yes (step 6).

### 4. Apply only the approved edits

Parse the reply carefully. Apply exactly the approved edits, with any wording changes the user made. If the reply is ambiguous ("looks good mostly"), ask one short clarifying question instead of guessing. If an approved edit still has an unfilled `[placeholder]`, ask for the value, or use the edit without the metric and say so. Never let a placeholder reach the file.

If the user approved one edit of a flagged pair but not the other, apply exactly what they approved (never slip in the declined edit), and say in the final message what is now inconsistent and which edit number would fix it. If approving one edit without the other would leave the file actually broken (e.g. a rewritten bullet that refers to a section they kept removed), ask before applying.

How to produce the file depends on the input format, matching the input:

- **.docx**: edit in place with `$PY scripts/apply_docx_edits.py <in.docx> edits.json <out.docx>` so the user's fonts and styling survive (see the script docstring for the edits format; target paragraphs by the `[pN]` indexes from extract_text.py). If the user approved a layout rebuild, or the edits are structural (reordering sections), rebuild with `build_resume.py` instead.
- **.pdf**: a PDF can't be edited reliably in place, so rebuild it. Write the full edited content to a JSON file and run `$PY scripts/build_resume.py resume.json <out.pdf> --max-pages N` (N is the target page count: 1 for a tailored resume under ~10 years of experience; leave the flag off for the master). That produces a clean, single-column, ATS-friendly layout. Add a `.docx` path to the same command if the user wants an editable copy too. For a tailored resume, keep the JSON in `$RESUME_DIR`; otherwise a scratchpad is fine.

**Fitting to the page.** `--max-pages` prints the page count, how many lines spill over, and every line whose last wrapped line holds only one or two words. Because you checked the fit before proposing (step 3), all you should need here is small trims, needed when the user declined a cut or changed some wording. If the page runs over by more than a few lines, the user's approval no longer matches what fits: tell them, and propose the extra cuts as numbered edits instead of making them yourself. For small overruns, win space back in this order, rebuilding after each round:
1. Tighten the layout: add `"layout": {"font_pt": 10, "margin_in": 0.5, "line_height": 1.2, "section_gap": 5}` to the JSON (don't go below 10pt or 0.5in).
2. Reword the lines the report lists so each fits on one line fewer. This changes wording only, so say so in the final report but don't re-ask.
3. Cut the least relevant bullets for this role. Cuts are content changes: list them in the final report. For a tailored resume they're safe, because the master still has them.

Also fix any line the report lists once the page count is right, since a lone word on its own line looks careless.
- **.md / .txt / Google Doc / other**: edit the text directly (a copy for files; for a Google Doc, make a copy unless the user says to edit the original).

In a rebuild, carry over **every** part of the original that wasn't changed by an approved edit: every bullet, date, contact detail and section. A rebuild that quietly drops content is the worst outcome here.

### 5. Verify and report

Run `extract_text.py` on the new file and check:
- each approved edit is present, and no unapproved change slipped in
- nothing from the original went missing (compare section by section). For a resume tailored from the master, cuts are expected; check instead that each one was an approved edit or a page-fit cut you'll report
- every fact in a tailored resume traces back to the master or to something the user confirmed in this session
- page count is what you expect (flag it if the resume grew a page)
- no `[placeholder]` text remains

Then tell the user briefly: where the file is (full path), which edits were applied (by number), anything you couldn't do and why, and remaining gaps worth addressing. If they gave no target role, offer: "Give me a role or paste a job posting and I'll tailor an ATS version."

### 6. Keep the master current

Users reveal new facts mid-task: an answer to a placeholder question, a tool they used, a promotion date, a correction. Anything new or corrected that would belong in the master:
- **Master exists:** at the end of the task, list those facts as numbered additions to the master and ask which to save. Write only the approved ones to `master.json` and rebuild `master.pdf` (no `--max-pages`). Don't hold up the tailored resume for this.
- **No master yet:** offer once to start one, seeded from their resume plus everything learned in this session.

The same applies when the user later edits a tailored resume ("remove that line", "say X instead"): ask whether the change is a correction the master needs too, unless it's plainly about space or emphasis for that one role.
