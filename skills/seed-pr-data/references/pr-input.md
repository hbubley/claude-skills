# PR, branch, ticket or uncommitted changes (Steps 1 and 2)

Use this when the user names a PR, branch or ticket, or has uncommitted changes. Never check out another branch; diff remotely.

## Step 1: Find the diff

Reading the PR, in this order: GitHub MCP, then `gh pr view` and `gh pr diff` (if SAML/SSO blocks it, tell the user how to authorize and fall back), then git: fetch the base and the head into named refs (`git fetch origin <base> <branch>`, or `git fetch origin <base> +pull/<n>/head:refs/remotes/origin/pr-<n>` for a PR number with no branch name), call the head ref `<head>` (`origin/<branch>` or `origin/pr-<n>`), and use it in `git diff origin/<base>...<head>` and `git show <head>:<path>`.

- Resolve the target the user named (PR number, branch or ticket) and use its head and base, whatever is checked out. Only when nothing was named, use the current branch's PR. Get its number, title, URL, base and state. With no open PR, say so and offer to diff against the default branch.
- Get the full diff and file list. Skip generated output, lockfiles, vendored code and docs.
- If PR tooling fails, use the git fallback. Do not `git checkout` another branch. If the current branch equals the base, the diff is empty because the wrong branch is checked out, not because the PR is empty.

## Uncommitted changes (no PR yet)

Treat the working-tree diff like a PR diff: `git diff $(git merge-base HEAD <base>)` covers uncommitted changes to tracked files without picking up the base's newer commits (`<base>` is the default branch from `git symbolic-ref --short refs/remotes/origin/HEAD`, or ask if that fails), and `git status --short` lists untracked files, which you must also read since the diff skips them. Skip the remote-ref diff above, which would miss them, and continue with Step 2 below.

## Step 2: Determine every touched function

- Map each hunk to its enclosing function or method. Hunk headers are only a start; read the file.
- Record per function: file, name, change kind, and callers one level up to find the entry point (route, queue consumer, job, CLI), since its filters decide which seeded rows are visible.
- Also include changed query files and ORM models (they touch their callers), schema or migration changes (new tables, columns, constraints, defaults the seed must satisfy), and helpers whose arguments or semantics changed.

Then continue with Step 3.
