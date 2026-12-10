---
name: seed-pr-data
description: 'Seed local databases with the data needed to test a PR, branch, ticket, uncommitted changes or a pasted SQL query or script. Reads the change, works out which records reach every code path, discovers the data rules the schema and code enforce, and writes idempotent seed and cleanup files, dry-running them in a rolled-back transaction and applying them only after the user approves. For a pasted query it also checks the query against the real schema and writes the expected before and after state. It only seeds: it never runs the PR''s code or the user''s query unless asked, and never touches a remote database. Also resets seeded data between test runs. Use this whenever the user wants test data, fixtures or seed data for a PR, branch or local changes, wants to "seed my local db", set up data to test a query or migration, or reset or clean up test data, even if they don''t say "seed".'
argument-hint: "[PR-number | branch | ticket | SQL query or script]"
---

# Seed PR Data

## Core Task

Puts the right data in the user's local databases so they can test a change themselves. The skill reads the diff, maps it to the functions it touches, works out the smallest set of records that reaches every code path, learns the rules that data must obey, writes idempotent seed and cleanup files, and applies them only after the user reviews them. It does not start the app, call endpoints, enqueue messages or run the change under test, and it does not change the user's config or environment (Key Principle 5). The input can also be a SQL query or script, whose statements play the role of the touched functions.

The skill works on any repo and stack and discovers how data is stored instead of assuming. A value valid in the database can still be rejected or never found: an input normalized before lookup (hyphens stripped, uppercased, trimmed), a validator rule, or a filter applied to every read. Find these rules up front (Step 5).

## Usage

`/seed-pr-data` asks what to seed (Step 0). It also accepts a PR number, branch, ticket, a pasted SQL query or `.sql` path, or "reset my test data" (Step 8). Never check out another branch; diff remotely.

## Tool Priority

Databases: the engine's own client with explicit host, port, user and database, or `docker exec`. Tools for reading a PR are in `references/pr-input.md`.

## Scripts

Use these instead of writing the same commands by hand each run. `<dir>` is this skill's directory. The `.sql` files are read-only (they set the session read-only first) and take a comma-separated table list; with Docker, pipe them in: `docker exec -i <container> psql -U <user> -d <db> -X -v tables=... -f - < <dir>/scripts/pg_rules.sql`.

| Script | Step | What it gives you |
|---|---|---|
| `bash <dir>/scripts/listeners.sh <port>` | 4 | Each process listening on the port (name and pid only, never its command line) and the containers publishing it |
| `psql <conn> -X -v ON_ERROR_STOP=1 -v tables=a,b -f <dir>/scripts/pg_rules.sql` | 5 | Columns, defaults, NOT NULL, constraints (including domain ones), unique and partial indexes, enum values, triggers, partitions and row-level security policies |
| `psql <conn> -X -v ON_ERROR_STOP=1 -v tables=a,b -f <dir>/scripts/pg_dependents.sql` | 7, 8 | Every table that depends on the given ones through foreign keys (any depth), each link's ON DELETE action, and the tables each trigger appears to write to |
| `psql <conn> -X -At -v ON_ERROR_STOP=1 -v tables=a,b -f <dir>/scripts/pg_rowcounts.sql` | 7 | Exact `table\|rows` lines to save before a dry-run and diff afterward |
| `python3 -I <dir>/scripts/seed_check.py lint <file> [--cleanup]` | 7 | Rejects transaction control, DDL, psql meta-commands and COMMIT inside DO blocks; warns on inserts that are not insert-if-absent |
| `python3 -I <dir>/scripts/seed_check.py counts <file> <psql-output>` | 7 | Each INSERT's reported row count against the rows the file defines, flagging any shortfall |

A script's output is evidence, not the whole answer: `pg_dependents.sql` finds trigger writes by matching text, so still read each trigger function it lists.

## Scale to the change

Fit the depth of Steps 5 and 6 to the change, not to the full checklist. One table and one branch needs a short rules table covering only the columns the seed sets and the reads that must find the rows, plus a few fixtures. A change across several services or many paths gets the full treatment. The safety steps never shrink: confirming the server (Step 4), the rolled-back dry-run, approval before applying, and showing the delete set before a reset.

## Instructions

### Workflow Checklist

- Step 0: Ask what to seed
- Steps 1 and 2: Read the input and find what it touches (one flow per input type, in `references/`)
- Step 3: Find the datastores involved
- Step 4: Pin down which server each datastore really is
- Step 5: Discover the data rules
- Step 6: Derive the data needed for every path
- Step 7: Generate, dry-run, get approval, apply
- Step 8: Reset and cleanup
- Step 9: Report

### Step 0: Ask what to seed

Ask what the user wants test data for (single-choice question if the host offers one, otherwise in chat):

1. **A PR or branch name**: a PR number, branch, ticket id, or "the current branch". Continue with Steps 1 and 2 (PR flow).
2. **A SQL query or script**: pasted or a file path. Continue with Steps 1 and 2 (query flow).
3. **Other**: a change with no PR, uncommitted changes, a migration, a bug report. Ask one follow-up to learn what is under test. Code changes, including uncommitted ones, follow the PR flow. Statements follow the query flow. For only a data scenario, name the datastores and entities and continue from Step 3.

Skip the question when the invocation already says what to seed. State the input you understood in one line and continue.

### Steps 1 and 2: Read the input and find what it touches

Follow the flow for the input type. Each one ends with the touched functions (or statements); then continue with Step 3.

| Input | Flow |
|---|---|
| A PR, branch or ticket, or uncommitted changes | `references/pr-input.md` |
| A SQL query or script | `references/query-input.md` |

To support a new kind of input, add a file under `references/` and a row here.

### Step 3: Find the datastores involved

Trace from the code, not memory, which datastores the touched paths read or write, directly or through another service: read the touched classes and the services they call (one or two levels), then the config module and `.env.example` for each connection. Show the user a table of those datastores and ask which are local.

For each other service whose data the code depends on, look for its repo as a sibling directory and read its schema, migrations and local-dev setup. If it is missing, or it is unclear whether its local database runs, ask. Note the identifiers that join datastores (serials, external ids, org ids): seeds must use matching ids across databases, or cross-service paths silently take the "not found" branch. Data held by something with no seedable local database (a third-party API, a service not run locally) is listed as "needs stub or mock", not skipped.

### Step 4: Pin down which server each datastore really is

A machine often has several servers for one engine (a native Postgres plus a Docker container on the default port). A server bound to `127.0.0.1` wins over Docker's wildcard publish, so `localhost:5432` may reach the native server while the compose file describes the container.

For every datastore, before any migration or seed:

1. Run `scripts/listeners.sh <port>` to list the listeners on its port and the containers publishing it. It names each process only (as `ps -o comm=` would), because a full command line can carry a DSN, password or `--requirepass` value, and it would already be in the transcript before anything could be redacted. If the arguments are truly needed, redact inside the same command, for example `ps -o args= -p <pid> | sed -E 's/(password|requirepass)[= ]+[^ ]+/\1=***/Ig; s#(://[^:/]+:)[^@]+@#\1***@#g'`. Commands assume a POSIX shell and avoid in-place `sed -i`.
2. List the databases on each candidate, and whether the expected one exists and has tables.
3. If there are several candidates, or the compose DB differs from what answers on the port, ask which to target. Describe each (for example "native Postgres 18 on 127.0.0.1:5432, app DB with 65 tables" versus "Docker container, empty DB") and recommend the one the app connects to.
4. Connect with explicit host, port, user and database (full URL or `docker exec`), never relying on `localhost` or a `.env`. Never read the password from a file: ask the user, or use the `PGPASSWORD` or connection URL already in their environment. The agent's shell does not inherit variables the user exported elsewhere, so offer the `! <command>` prefix if a prompt is needed.

Compare the repo's migration folder with the target's migration table. If migrations are missing, report how many and ask before applying; report exactly what was applied. Never run a migration or seed through the repo's task wrapper (`npm run`, `make`) without confirming the resolved host is local, since `.env` files can hold duplicate or remote entries.

### Step 5: Discover the data rules

Every seeded value must satisfy each rule the system enforces and survive each transform between a user's input and the stored value. Before choosing any value, read these layers for every entity the touched paths read or write:

1. **Database.** From the live catalog of the chosen target (the repo's migrations can differ), using `scripts/pg_rules.sql` on Postgres: types and lengths, NOT NULL, defaults (including ones referencing records that may not exist), CHECK constraints, unique and partial-unique indexes, enums, foreign keys, triggers, generated columns, collations, partitioning (a value may need to fall in an existing partition), and row-level security policies.
2. **Code that writes the entity.** DTOs and validators, regexes and length limits, normalizers (`trim`, case, stripping hyphens, slugging, unit or timezone conversion), uniqueness checks, allowed state transitions, tenant scoping.
3. **Code that reads the entity.** How an identifier is looked up (exact, case-insensitive, normalized) and every read filter: tenant, soft-delete flags, status, active or expiry windows, paging that could hide a record.
4. **Layers in front of the API.** UI input handlers, masks, `maxLength` and `pattern` attributes, SDKs that rewrite values. Search the UI repo, if available.
5. **Known-good examples.** Test factories, seed scripts, migration data, example payloads. Prefer them over invented values.

Write a data-rules table and show it with the coverage table: `entity.field | rule | source (file:line or catalog query) | consequence for the seed`.

Two checks turn it into guarantees:

- **Round trip.** For each identifier or lookup key an entry point accepts, write the chain of transforms from user input to the queried value (for example: UI strips hyphens, API trims and uppercases, query matches exactly). Seed the stored value so the chain leaves it unchanged, apply the chain to it, and confirm it equals the stored value.
- **Visible to the caller.** Record each fixture's expected visibility in the coverage table: `visible` for fixtures that must pass every read filter the entry point applies, `excluded` for fixtures that exist to fail one. Confirm both directions with the real read query inside the Step 7 dry-run stream, after the inserts and before `ROLLBACK`: visible fixtures must come back and excluded ones must not. Run only queries that read; list touched queries that write as unverified. Nothing persists, because the stream is rolled back.

Run seeded values through plain-function validators or schemas (a throwaway script or the repo's test runner) instead of reasoning about them. If a rule cannot be determined, record it as an assumption and ask.

### Step 6: Derive the data needed for every path

- For each touched function, list its paths: each branch, early return, thrown error, loop with empty and non-empty input, and each external-call result that changes behavior. For each, write the minimal state that reaches it, per datastore. Aim for coverage, not realistic volume.
- Insert parents before children. Use real column names, not ORM property names, and read table names from the catalog.
- Produce a coverage table: `function | path | datastore | needs (table.column = value) | fixture id | visible or excluded`. Every path maps to a fixture or is marked "needs external stub" or "not reachable locally" with a reason, and every value agrees with the Step 5 data-rules table.

### Step 7: Generate, dry-run, get approval, apply

1. Write one seed file and one cleanup file per datastore to a temp directory outside the repo, named so the target database is obvious.
2. Make each seed idempotent, so it is safe to re-run:
   - Use fixed, recognizable ids with a PR-specific prefix (if the data rules allow one; otherwise another reliable marker) and the engine's insert-if-absent form (see Engine notes).
   - The transaction comes from the wrapper at run time, not the file.
   - Idempotent is not self-restoring: an existing row that testing mutated stays as it is. Say so in a comment atop the seed file and point to the Step 8 reset.
   - Run `scripts/seed_check.py lint` on each seed file and `lint --cleanup` on each cleanup file, and fix every error before the dry-run. If the user supplied the file, stop and ask instead of editing it.
3. Before running anything against a target, verify it is local (`localhost`, `127.0.0.1` or a local container) and is the server chosen in Step 4. Never run seed or cleanup SQL, even a dry-run, against a remote database.
4. Dry-run the seed and then the cleanup in one rolled-back stream per datastore: seed, the visibility read queries from Step 5, cleanup, then a check that no seeded rows remain, including in the tables that triggers on the seeded tables write to (history and audit rows), using the trigger list from the persistence check below. Running the cleanup against real rows matters, because on an empty database it deletes 0 rows and proves only that it parses.
   - A dry-run does execute the writes; the rollback discards them, so nothing persists. It does not undo consumed sequence values (expect gaps in serial ids), brief locks or table bloat. It catches foreign keys, enum values and defaults that reference missing records.
   - Repeat until it passes, then confirm nothing persisted: save `scripts/pg_rowcounts.sql` output before the dry-run and diff it with a run from a fresh session afterward, for every table the seed touches and every table a trigger on them writes to (`scripts/pg_dependents.sql` lists the triggers and their likely targets; read each function). To count a targeted set, use keys taken from the seed file, not a prefix: `LIKE` fails on uuid and integer keys.
   - Engines with no rollback (Redis, DynamoDB, standalone Mongo, non-InnoDB MySQL tables) cannot be dry-run. Print what would be written and get approval, skip the rolled-back stream and the persistence check above, and still run the insert-count check in item 5 after the apply.
5. Check the insert counts. An insert-if-absent form skips a row that collides on any unique key, such as a serial or name, without an error. Save the psql output and run `scripts/seed_check.py counts <seed file> <output>`, which compares each statement's reported row count with the rows the file defines. Investigate any shortfall before treating the coverage table as true.
6. Show the user the data-rules table, coverage table, record counts per table per datastore and the file paths (including the test file for a query), and wait for approval. Seeded data can collide with data they already have.
7. If a datastore is down, give the user the repo's command to start it instead of guessing. A missing runtime (no Docker) is the user's to install.
8. Apply in dependency order (the datastore whose data others reference first), without printing passwords, then verify with count queries on the seeded ids, and repeat the per-table row-count check (item 4) and the insert-count check (item 5).

### Step 8: Reset and cleanup

A reset is cleanup plus reseed, because testing mutates seeded records: dry-run cleanup then seed in one stream (the Engine notes stream), apply, and verify the main scenario's starting state.

- Find dependents through the engine's relationship metadata (on Postgres, `scripts/pg_dependents.sql` with the seeded tables), not a hand-written table list, because tests create records in tables the seed never touched (requests, histories, audit rows). Start the walk only from seeded ids or the marker. Also include rows written by triggers on the seeded tables: reuse the trigger list from Step 7 and follow where those functions write, because a history or audit table keyed by id has no foreign key back and the walk cannot see it.
- Where only a non-key identifier changed (a serial, a name), `UPDATE` it back instead of deleting; never update a primary key. For shared inventory (pooled ports or numbers), clear the assignment instead of deleting the row.
- Before deleting, show the delete set. Where the engine supports it, run the cleanup inside the Engine notes dry-run wrapper (so deferred foreign keys are checked too) and report the rows each statement deleted; otherwise use the engine's dry-run from the Engine notes. Plain `SELECT count(*)` per table is not enough when `ON DELETE CASCADE` or triggers exist.
- Flag every table the seed never touched and every row not reachable from a seeded id or marker (the user's own testing, or a shared parent a cascade would reach).
- Run the cleanup only after the user approves that delete set. The Step 7 approval covers the generated files; this one covers what would be deleted from the current data.

### Step 9: Report

- PR number and title (for a query: the original query, mismatch table, rewritten query, and the expectation table for the user to compare against)
- Touched functions grouped by file (or the statements and their paths)
- Datastores involved and how each was reached
- Data-rules table (with unverified assumptions) and coverage table (with paths that need stubs or cannot be reached locally)
- Seed and cleanup file paths and what was applied, and the seeded ids for each path so the user can pick them up in their tests
- Fixtures that sit near a time threshold (for example a 29-day-old order against a 30-day window): they go stale on their own, so state each one's shelf life. Re-running the seed does not refresh them, because insert-if-absent keeps the old timestamp; the Step 8 reset (cleanup plus reseed) does.
- Anything the seed cannot cover that the user may trip over (for example a handler that looks up the signed-in user, which needs an account row the seed does not add). State it and stop: do not ask for the user's id and do not offer to add the row unless they ask.

## Engine notes

The workflow is engine-neutral. For an unlisted engine, apply the same ideas (tag every seeded record, preview before writing, remove by tag) and say which guarantee you could not provide.

**PostgreSQL** (the detailed case):
- Files have no top-level transaction control (`BEGIN`, `START TRANSACTION`, `COMMIT`, `END`, `ROLLBACK`, `SAVEPOINT`, `COMMIT PREPARED`); if one does, stop and ask rather than strip it. A `DO $$ ... $$` block's own `BEGIN ... END` is fine, but it must not contain `COMMIT`, `ROLLBACK` or `SAVEPOINT`. Seed files contain only inserts (and `DO` blocks you write): no `CALL`, `\i`, DDL, `CREATE EXTENSION` or `\copy`, or anything else that can commit; stop and ask.
- Dry-run as one stdin stream: `BEGIN;`, `SET CONSTRAINTS ALL IMMEDIATE;`, seed, visibility reads, cleanup, leftover check, `ROLLBACK;`. On a reset, run the cleanup before the seed.
- `SET CONSTRAINTS` goes first so a deferred foreign key fails on the statement that breaks it. `ROLLBACK` skips the commit-time check, and a later delete could hide a bad seed row.
- Apply with `BEGIN;`, the seed alone, `COMMIT;`; only a reset also applies the cleanup. Always use `-v ON_ERROR_STOP=1`.
- Insert if absent: `INSERT ... ON CONFLICT DO NOTHING`. It skips a collision on any unique index, so check the row counts.
- A `DO` block prints no per-statement counts: `RAISE NOTICE` the `ROW_COUNT` (from `GET DIAGNOSTICS`) after each `DELETE`, or use `DELETE ... RETURNING`.
- Dependents for cleanup: `scripts/pg_dependents.sql` gives the tables and ON DELETE actions; the cleanup then deletes rows reachable from the seeded ids, children first, in a `DO` block or plain statements. Data rules come from `scripts/pg_rules.sql`.

**Other engines:** follow the same ideas above, say which guarantee you could not provide, and for an engine without rollback print what would be written and get approval.

## Key Principles

1. **Learn the data rules before inventing values**, show them with their sources, and prove the round trip: a seeded identifier survives every transform from user input to lookup and is visible to the caller when it should be and excluded when it should not be.
2. **Never persist anything without approval of the files**, and never touch a remote database. A rolled-back dry-run is the only write allowed before approval.
3. **Ask which server** when more than one local server could answer; do not trust `localhost`.
4. **Never read or print credentials**, or switch the user's branch.
5. **Seed only.** Do not start the app, call its endpoints, enqueue messages, edit env or config files, or run the PR's or the user's writing code or queries. Read-only checks of the seed itself are fine (validators, the "visible to the caller" read query, catalog queries). Run the change only if the user asks, in a rolled-back transaction where the engine supports it.
6. **Report faithfully**: say what was verified, inferred, and untestable locally.
