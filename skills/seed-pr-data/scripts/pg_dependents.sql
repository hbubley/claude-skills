-- Steps 7 and 8: every table that can hold rows depending on the seeded tables, found by
-- walking foreign keys from them (any depth), with the ON DELETE action of each link and
-- the tables each trigger's function appears to write to. Read-only.
--
-- Trigger writes are a text match on the function source (INSERT INTO / UPDATE / DELETE FROM):
-- dynamic SQL and calls to other functions are missed, so read every listed function.
-- Tables reached only through a trigger are not walked further; pass them in again if needed.
--
-- Usage:
--   psql "host=127.0.0.1 port=5432 dbname=app user=me" -X -v ON_ERROR_STOP=1 \
--        -v tables='public.accounts,devices' -f pg_dependents.sql
\if :{?tables}
\else
  \echo 'usage: psql <conn> -X -v tables=schema.table,other_table -f pg_dependents.sql'
  \quit
\endif
\set QUIET on
\pset footer off
SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;

WITH RECURSIVE
roots AS (SELECT DISTINCT trim(x)::regclass::oid AS rel FROM unnest(string_to_array(:'tables', ',')) x),
fk AS (
  SELECT c.conrelid AS child, c.confrelid AS parent, c.conname, c.oid AS conoid,
         c.confdeltype, c.condeferrable
  FROM pg_constraint c WHERE c.contype = 'f'
),
walk AS (
  SELECT f.child AS rel, f.parent, f.conname, f.conoid, f.confdeltype, f.condeferrable,
         1 AS depth, ARRAY[f.parent, f.child] AS path
  FROM fk f JOIN roots r ON f.parent = r.rel
  UNION ALL
  SELECT f.child, f.parent, f.conname, f.conoid, f.confdeltype, f.condeferrable,
         w.depth + 1, w.path || f.child
  FROM fk f JOIN walk w ON f.parent = w.rel
  WHERE f.child <> ALL (w.path)
),
links AS (
  SELECT r.rel, 0 AS depth, NULL::oid AS parent, NULL::name AS conname, NULL::oid AS conoid,
         NULL::"char" AS confdeltype, NULL::bool AS condeferrable
  FROM roots r
  UNION ALL
  -- Parenthesized so the ORDER BY picks each link's shortest path, not the order of the union.
  (SELECT DISTINCT ON (rel, conoid) rel, depth, parent, conname, conoid, confdeltype, condeferrable
   FROM walk ORDER BY rel, conoid, depth)
)
SELECT l.depth,
       l.rel::regclass AS "table",
       l.parent::regclass AS references,
       pg_get_constraintdef(l.conoid) AS foreign_key,
       CASE l.confdeltype WHEN 'a' THEN 'no action' WHEN 'r' THEN 'restrict' WHEN 'c' THEN 'CASCADE'
                          WHEN 'n' THEN 'set null' WHEN 'd' THEN 'set default' END AS on_delete,
       l.condeferrable AS deferrable,
       (SELECT string_agg(tg.tgname || ' -> ' || tg.tgfoid::regproc, '; ' ORDER BY tg.tgname)
          FROM pg_trigger tg WHERE tg.tgrelid = l.rel AND NOT tg.tgisinternal) AS triggers,
       (SELECT string_agg(DISTINCT lower(regexp_replace(m[1], '\s+', ' ', 'g')) || ' ' || m[2], '; ')
          FROM pg_trigger tg
          JOIN pg_proc p ON p.oid = tg.tgfoid
          CROSS JOIN LATERAL regexp_matches(p.prosrc,
                       '(insert\s+into|delete\s+from|update)\s+([A-Za-z_][A-Za-z0-9_$."]*)', 'gi') m
          WHERE tg.tgrelid = l.rel AND NOT tg.tgisinternal
            AND lower(m[2]) NOT IN ('set', 'of', 'on', 'only')) AS trigger_writes_heuristic
FROM links l
ORDER BY l.depth, 2, 3;
