-- Step 7: exact row counts for the given tables, one "table|rows" line each, so counts taken
-- before a dry-run can be diffed against counts from a fresh session afterward. Read-only.
--
-- Usage (run once before, once after, then diff the two files):
--   psql "host=127.0.0.1 port=5432 dbname=app user=me" -X -At -v ON_ERROR_STOP=1 \
--        -v tables='public.accounts,devices,device_history' -f pg_rowcounts.sql > before.txt
\if :{?tables}
\else
  \echo 'usage: psql <conn> -X -At -v tables=schema.table,other_table -f pg_rowcounts.sql'
  \quit
\endif
\set QUIET on
SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;

WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT t.rel AS "table",
       (xpath('/row/n/text()',
              query_to_xml(format('SELECT count(*) AS n FROM %s', t.rel), false, true, '')))[1]::text::bigint AS "rows"
FROM t
ORDER BY 1::text;
