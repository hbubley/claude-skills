# Resume review guidelines

Read this before drafting the edit list. It covers what to look for; SKILL.md covers the workflow.

**Last reviewed: December 2026.** These are the slow-changing basics: parsers struggle with columns, tables and text boxes, and recruiters search by keyword. How specific systems parse files or rank candidates (including AI ranking) changes faster and differs by vendor, so it isn't stored here; SKILL.md step 1 checks it per posting. If this date is more than a year old, tell the user these rules may be stale, and offer to review them.

Don't repeat popular ATS myths as fact, such as "75% of resumes are auto-rejected" or "ATS can't read PDFs". Many systems store and search applications without rejecting anyone automatically, and most modern ones parse a text-based PDF fine.

## Contents
1. ATS tailoring for a target role
2. Writing quality
3. Typos and consistency
4. Structure and layout

---

## 1. ATS tailoring for a target role

Applicant tracking systems parse the resume into fields and score it against the posting, mostly by keyword and title matching. Recruiters then search the ATS by those same terms. So the goal is: a human reading it still finds it natural, and a parser finds the posting's words.

**Build a keyword list first.** From the job description (or, given only a role title, from what postings for that role typically ask for), pull:
- the exact job title
- hard skills, tools, languages, frameworks, platforms
- domain terms (e.g. "payments", "HIPAA", "observability")
- responsibilities phrased as nouns ("system design", "code review", "mentoring", "on-call")
- required credentials (degrees, certifications, years of experience)

Then mark each one as **present** (already worded the same way), **present under another name** (e.g. resume says "K8s", posting says "Kubernetes"; resume says "CI pipelines", posting says "CI/CD"), or **missing**.

**Fix in this order:**
1. *Same thing, different words* → use the posting's wording. Spell out acronyms once with the abbreviation: "Amazon Web Services (AWS)". This is the highest-value, zero-risk change.
2. *Evidence exists but is buried* → surface it: add the keyword to the skills section and/or to the bullet that proves it.
3. *Truly missing* → do **not** add it. List it for the user as a gap ("The posting asks for GraphQL; I didn't see it. If you've used it, tell me where and I'll add it"). Adding skills the person doesn't have gets them filtered in and then rejected in the interview, or worse.

**Title alignment.** If the target title is "Senior Frontend Engineer" and the headline says "Software Engineer | Full-Stack", propose a headline that includes the target title, as long as it's a fair description. Never change job titles in the experience section; those must match what the employer would confirm.

**Summary.** Rewrite the summary to lead with the target title and the 3–5 most important keywords the person genuinely has.

**Don't keyword-stuff.** Each keyword should appear where it's true. Usually that's once in skills and once in a bullet. Hidden or white text, and keyword dumps, get flagged by modern ATS and look bad to humans.

**Formatting that breaks parsers** (flag any of these; rebuilding with `build_resume.py` fixes all of them):
- multi-column layouts, tables, text boxes, sidebars → text comes out in the wrong order
- contact info inside the page header/footer → often skipped
- name or headings as images, icons for phone/email, decorative characters like `<Name/>`
- non-standard section names ("Where I've Been", "My Toolbox") → use Experience / Professional Experience, Skills / Technical Skills, Education, Certifications, Projects, Summary
- dates in inconsistent or ambiguous formats; use "Month YYYY – Month YYYY" or "Month YYYY – Present"
- scanned PDFs with no text layer

**Report a match summary** in the proposal: roughly how many of the top keywords are covered before and after the proposed edits, and the remaining gaps. Keep it brief and honest. It's an estimate, not a score from a real ATS.

## 2. Writing quality

- **Lead each bullet with a strong, specific verb** (Built, Led, Reduced, Migrated, Designed). Replace "Responsible for", "Helped with", "Worked on", "Utilized".
- **Show impact, not just activity**: what changed because of the work? Scale (users, venues, requests/sec), speed, money, quality, time saved.
- **Never invent numbers.** If a bullet would be stronger with a metric you don't have, propose it with a bracketed placeholder, e.g. "cutting deploy time by [X]%", and say you need the number. Never put a placeholder into the final file; if the user approves the edit without supplying the number, ask for it or fall back to the unquantified wording.
- **Cut filler**: "successfully", "various", "in order to", "passionate", "results-driven", "team player". Cut soft-skill claims that aren't backed by a bullet.
- **One idea per bullet**, ideally 1–2 lines. Merge near-duplicate bullets.
- **Order bullets by relevance/impact** within each role (relevance to the target role when one is given).
- **Tense**: past tense for past roles, present tense for the current role. No first-person pronouns.
- **Keep the person's voice and facts.** Tighten wording; don't change what they did, their titles, employers or dates.

## 3. Typos and consistency

Check and fix:
- spelling, grammar, capitalization of product names (TypeScript, JavaScript, PostgreSQL, GitHub, CircleCI, iOS, Node.js)
- date format consistent across all entries; en dash (–) vs hyphen used consistently; current role says "Present" (a past end date on a role that's still current, or a future end date, is worth asking about)
- punctuation: either every bullet ends with a period or none does
- consistent separators in headings (Company | Title | Dates), consistent location format (City, ST / Remote)
- the same skill spelled the same way everywhere
- contact info: valid-looking email, phone format, LinkedIn as a plain URL
- text-extraction artifacts that are really layout bugs (a stray line break mid-word in extracted text is usually just the PDF, but a word split across lines in the source is a real issue)

## 4. Structure and layout

- **Length**: one page for under ~8–10 years of experience, two pages max otherwise. If it spills a few lines onto page two, propose specific cuts.
- **Order**: Contact → (Headline) → Summary → Skills → Experience → Projects → Education/Certifications. Education goes before experience only for new grads.
- **Show promotions as growth.** Several titles at one company go under one company heading as separate roles (the `roles` list in `build_resume.py`), each with its own dates and bullets, newest first. Recruiters spot the progression at a glance; two separate entries for the same company hide it. Ask for each role's start date rather than guessing.
- **Experience is reverse-chronological.** Recent roles get the most bullets (4–6), older ones fewer (2–3).
- **Remove**: "References available upon request", objective statements (replace with summary), photos, full street address, outdated or irrelevant early roles (fold into a single "Earlier experience" line if useful).
- **Skills section** should be grouped (Languages / Frameworks / Cloud & Infrastructure / Tools) and contain only things the person would be comfortable being interviewed on.
