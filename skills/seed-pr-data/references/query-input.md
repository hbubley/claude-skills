# SQL query or script (Steps 1 and 2)

Use this when the user supplies SQL and there is no PR; it replaces the PR flow. Say "statement" wherever the steps say "function". Order: query step 1, Steps 3 and 4 (so the catalog comes from the right database), query steps 2 to 6, then Steps 5 to 9. The test file (query step 7) is written in Step 7 and shown with the seed files for approval. Nothing runs against a database before the Step 7 approval, except read-only catalog and `SELECT` checks and the Step 7 rolled-back dry-run.

1. **Find where the query runs.** Search sibling repos for each table and column it names (schemas, migrations, ORM models, `db/*.sql`) to find the owning service and database. If several match or none, ask. A query spanning databases is split per datastore.
2. **Do not trust the names.** Pasted queries are often written from memory. After Step 4 fixes the target, check every table, column, enum value and join against its live catalog and the repo's schema. For each missing name, find how the concept is really stored (a settings row, status enum, join table, JSON key). Keep a mismatch table: `name in query | what exists | evidence`.
3. **Rewrite on mismatch.** Show a corrected query next to the original. If intent is ambiguous (for example what "production" means), ask and record the answer. Audit and history writes should copy the shape the application writes (read the writer and an existing row). Say what the real history cannot record (who ran it, why).
4. **Enumerate paths.** For each statement:
   - every `WHERE` and `JOIN ... ON` predicate: a row passing all, and one row per predicate failing only that one
   - `NULL` handling (`IS DISTINCT FROM`, `COALESCE`, `NOT IN`, outer joins) and missing related rows
   - each target field's existing state: absent, already the target value, a different value, another type (including JSON `null`)
   - duplicate rows where the schema has no unique index, and unrelated rows that must survive
   - `UPSERT`, `ON CONFLICT`, `RETURNING` and CTE chains: the update, insert and neither branches
   - side-effect writes (history, audit): one expected row per changed record, none for unchanged
   - boundaries: inactive or soft-deleted records, another tenant, rows exactly at a date or count threshold
5. **Write expected results first.** Add an expectation table: `fixture | state before | should the query touch it? | state after`. The user runs the query and checks each fixture's after-state against it. Finalize fixture values after Step 5 confirms the data rules.
6. **Scope the test to the seed.** Give the test version a marker filter (for example `AND name LIKE '<prefix>%'`) and mark where to remove it for a real run. Count the existing rows the unscoped query would touch with a read-only `SELECT` and show the user. Never run the unscoped version without explicit approval.
7. **Seed only; do not run the user's query.** In Step 7, alongside the seed files, write a scoped test file: a before `SELECT` of the fixtures, the marker-scoped query, and an after `SELECT`, with no transaction control and no client-specific commands (such as `\echo`), so it runs in psql or a GUI client. Do not execute the query, even rolled back, unless the user asks. If they do, run it in the Engine notes wrapper (`BEGIN`, file, `ROLLBACK`), compare the preview `SELECT` with the rows actually changed (a difference is a bug in the query), and commit only if they say so.
