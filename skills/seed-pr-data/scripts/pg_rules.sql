-- Step 5, layer 1: the data rules PostgreSQL enforces on the given tables, read from the
-- live catalog. Read-only: the session is set read-only before any query runs.
--
-- Usage (explicit connection, never a bare localhost):
--   psql "host=127.0.0.1 port=5432 dbname=app user=me" -X -v ON_ERROR_STOP=1 \
--        -v tables='public.orders,customers' -f pg_rules.sql
\if :{?tables}
\else
  \echo 'usage: psql <conn> -X -v tables=schema.table,other_table -f pg_rules.sql'
  \quit
\endif
\set QUIET on
\pset footer off
SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY;

\echo '== columns: type, NOT NULL, default, identity, generated, non-default collation'
WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT a.attrelid::regclass AS "table", a.attname AS "column",
       format_type(a.atttypid, a.atttypmod) AS type,
       a.attnotnull AS not_null,
       pg_get_expr(d.adbin, d.adrelid) AS "default",
       NULLIF(a.attidentity, '') AS identity,
       NULLIF(a.attgenerated, '') AS generated,
       CASE WHEN a.attcollation <> ty.typcollation THEN co.collname END AS collation
FROM t
JOIN pg_attribute a ON a.attrelid = t.rel AND a.attnum > 0 AND NOT a.attisdropped
JOIN pg_type ty ON ty.oid = a.atttypid
LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum
LEFT JOIN pg_collation co ON co.oid = a.attcollation
ORDER BY 1, a.attnum;

\echo '== constraints (table and domain): primary key, foreign key, unique, check, exclusion'
WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT c.conrelid::regclass AS "table", c.conname AS name,
       CASE c.contype WHEN 'p' THEN 'primary key' WHEN 'f' THEN 'foreign key' WHEN 'u' THEN 'unique'
                      WHEN 'c' THEN 'check' WHEN 'x' THEN 'exclusion' ELSE c.contype::text END AS kind,
       pg_get_constraintdef(c.oid) AS definition,
       CASE WHEN c.condeferred THEN 'deferred' WHEN c.condeferrable THEN 'deferrable' END AS deferral
FROM t JOIN pg_constraint c ON c.conrelid = t.rel
UNION ALL
SELECT a.attrelid::regclass, ty.typname || ' on ' || a.attname, 'domain', d.def, NULL
FROM t
JOIN pg_attribute a ON a.attrelid = t.rel AND a.attnum > 0 AND NOT a.attisdropped
JOIN pg_type ty ON ty.oid = a.atttypid AND ty.typtype = 'd'
CROSS JOIN LATERAL (
  -- PostgreSQL 17+ also stores a domain's NOT NULL as a constraint row; older versions only set typnotnull.
  SELECT pg_get_constraintdef(c.oid) AS def FROM pg_constraint c WHERE c.contypid = ty.oid
  UNION
  SELECT 'NOT NULL' WHERE ty.typnotnull
) d
ORDER BY 1, 3, 2;

\echo '== indexes (unique and partial-unique indexes make insert-if-absent skip rows)'
WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT i.indrelid::regclass AS "table", i.indexrelid::regclass AS index,
       i.indisunique AS "unique", pg_get_indexdef(i.indexrelid) AS definition
FROM t JOIN pg_index i ON i.indrelid = t.rel
ORDER BY 1, 3 DESC, 2;

\echo '== enum values (in sort order) for enum, enum-array and enum-domain columns'
WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT a.attrelid::regclass AS "table", a.attname AS "column", et.typname AS enum,
       string_agg(e.enumlabel, ', ' ORDER BY e.enumsortorder) AS "values"
FROM t
JOIN pg_attribute a ON a.attrelid = t.rel AND a.attnum > 0 AND NOT a.attisdropped
JOIN pg_type ty ON ty.oid = a.atttypid
JOIN pg_type et ON et.oid = CASE WHEN ty.typcategory = 'A' THEN ty.typelem
                                 WHEN ty.typtype = 'd' THEN ty.typbasetype ELSE ty.oid END
JOIN pg_enum e ON e.enumtypid = et.oid
GROUP BY 1, 2, 3, a.attnum
ORDER BY 1, a.attnum;

\echo '== triggers (read each function: it may validate, rewrite or write other tables)'
WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT tg.tgrelid::regclass AS "table", tg.tgname AS name,
       CASE tg.tgenabled WHEN 'D' THEN 'disabled' ELSE 'enabled' END AS state,
       pg_get_triggerdef(tg.oid) AS definition
FROM t JOIN pg_trigger tg ON tg.tgrelid = t.rel AND NOT tg.tgisinternal
ORDER BY 1, 2;

\echo '== partitioning (a seeded row must fall in an existing partition)'
WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT p.oid::regclass AS "table", 'partition key' AS item, pg_get_partkeydef(p.oid) AS definition
FROM t JOIN pg_class p ON p.oid = t.rel AND p.relkind = 'p'
UNION ALL
SELECT inh.inhparent::regclass, 'partition ' || c.oid::regclass, pg_get_expr(c.relpartbound, c.oid)
FROM t JOIN pg_inherits inh ON t.rel IN (inh.inhparent, inh.inhrelid)
JOIN pg_class c ON c.oid = inh.inhrelid AND c.relispartition
ORDER BY 1, 2;

\echo '== row-level security policies (read filters that can hide seeded rows)'
WITH t AS (SELECT DISTINCT trim(x)::regclass AS rel FROM unnest(string_to_array(:'tables', ',')) x)
SELECT c.oid::regclass AS "table", c.relrowsecurity AS rls_on, c.relforcerowsecurity AS forced,
       pol.polname AS policy,
       CASE pol.polcmd WHEN 'r' THEN 'SELECT' WHEN 'a' THEN 'INSERT' WHEN 'w' THEN 'UPDATE'
                       WHEN 'd' THEN 'DELETE' ELSE 'ALL' END AS command,
       pg_get_expr(pol.polqual, pol.polrelid) AS using_expr,
       pg_get_expr(pol.polwithcheck, pol.polrelid) AS with_check
FROM t JOIN pg_class c ON c.oid = t.rel
LEFT JOIN pg_policy pol ON pol.polrelid = c.oid
WHERE c.relrowsecurity OR pol.oid IS NOT NULL
ORDER BY 1, 4;
