#!/usr/bin/env python3
"""Static checks for seed-pr-data's PostgreSQL seed and cleanup files. Never connects to a database.

  seed_check.py lint <file> [--cleanup]
      Every top-level statement must be one a seed file may hold (INSERT, DO, WITH, SELECT) or,
      with --cleanup, one a cleanup file may hold (DELETE, UPDATE, DO, WITH, SELECT).
      Refuses transaction control, DDL, CALL, COPY, SET and psql meta-commands (\\i, \\copy, ...),
      and COMMIT / ROLLBACK / SAVEPOINT / DDL inside DO blocks. Warns on seed inserts that are not
      insert-if-absent and on ON CONFLICT DO UPDATE, which overwrites the user's existing rows.

  seed_check.py counts <file> <psql-output-file>
      Pairs each top-level INSERT in the file, in order, with the "INSERT 0 n" lines psql printed,
      and compares n with the number of VALUES rows the statement defines. A shortfall means
      insert-if-absent skipped rows that collided on a unique key. Inserts inside DO blocks print
      no count; report those with RAISE NOTICE instead.

Exit status: 0 clean, 1 problems found, 2 usage or parse error.
"""
import re
import sys

SEED_VERBS = {"INSERT", "DO", "WITH", "SELECT"}
CLEANUP_VERBS = {"DELETE", "UPDATE", "DO", "WITH", "SELECT"}
TXN_VERBS = {"BEGIN", "START", "COMMIT", "END", "ROLLBACK", "ABORT", "SAVEPOINT", "RELEASE", "PREPARE"}
DOLLAR_TAG = re.compile(r"\$([A-Za-z_][A-Za-z0-9_]*)?\$")


class Statement:
    def __init__(self, line):
        self.line = line      # 1-based line where the statement starts
        self.text = []        # SQL with comments removed, strings as '' and dollar bodies as $$
        self.bodies = []      # contents of dollar-quoted bodies (DO blocks, function bodies)

    @property
    def clean(self):
        return "".join(self.text).strip()

    @property
    def verb(self):
        m = re.match(r"[A-Za-z]+", self.clean)
        return m.group(0).upper() if m else ""


def split_sql(src):
    """Split SQL into top-level statements, tracking strings, comments and dollar quotes.
    Returns (statements, meta_commands) where meta_commands are (line, text) psql backslash commands."""
    stmts, metas = [], []
    cur = None
    i, n, line = 0, len(src), 1

    def start():
        nonlocal cur
        if cur is None:
            cur = Statement(line)
        return cur

    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if ch == "\n":
            line += 1
            if cur is not None:
                cur.text.append(ch)
            i += 1
        elif ch == "-" and nxt == "-":
            j = src.find("\n", i)
            i = n if j < 0 else j
        elif ch == "/" and nxt == "*":
            depth, i = 1, i + 2
            while i < n and depth:
                if src.startswith("/*", i):
                    depth, i = depth + 1, i + 2
                elif src.startswith("*/", i):
                    depth, i = depth - 1, i + 2
                else:
                    line += src[i] == "\n"
                    i += 1
            if depth:
                raise ValueError(f"unterminated block comment (line {line})")
        elif ch == "'":
            # E'...' strings allow backslash escapes; standard strings only double the quote.
            backslash = i > 0 and src[i - 1] in "eE" and (i < 2 or not (src[i - 2].isalnum() or src[i - 2] == "_"))
            j = i + 1
            while True:
                if j >= n:
                    raise ValueError(f"unterminated string starting on line {line}")
                if backslash and src[j] == "\\":
                    j += 2
                    continue
                if src[j] == "'":
                    if j + 1 < n and src[j + 1] == "'":
                        j += 2
                        continue
                    break
                j += 1
            line += src.count("\n", i, j + 1)
            start().text.append("''")
            i = j + 1
        elif ch == '"':
            j = src.find('"', i + 1)
            while j >= 0 and src.startswith('""', j):
                j = src.find('"', j + 2)
            if j < 0:
                raise ValueError(f"unterminated quoted identifier on line {line}")
            line += src.count("\n", i, j + 1)
            start().text.append(src[i:j + 1])
            i = j + 1
        elif ch == "$" and DOLLAR_TAG.match(src, i) and not (i > 0 and (src[i - 1].isalnum() or src[i - 1] == "_")):
            tag = DOLLAR_TAG.match(src, i).group(0)
            j = src.find(tag, i + len(tag))
            if j < 0:
                raise ValueError(f"unterminated {tag} body starting on line {line}")
            body = src[i + len(tag):j]
            stmt = start()
            stmt.bodies.append((line, body))
            stmt.text.append("$$")
            line += body.count("\n")
            i = j + len(tag)
        elif ch == "\\":
            j = src.find("\n", i)
            j = n if j < 0 else j
            metas.append((line, src[i:j].strip()))
            i = j
        elif ch == ";":
            if cur is not None and cur.clean:
                stmts.append(cur)
            cur = None
            i += 1
        else:
            if cur is None and ch.isspace():
                i += 1
                continue
            start().text.append(ch)
            i += 1
    if cur is not None and cur.clean:
        stmts.append(cur)
    return stmts, metas


def body_words(body):
    """Upper-cased text of a PL/pgSQL body with its own strings and comments removed."""
    try:
        inner, _ = split_sql(body)
    except ValueError:
        return body.upper()
    return " ; ".join(s.clean for s in inner).upper()


def lint(path, cleanup):
    src = open(path, encoding="utf-8").read()
    stmts, metas = split_sql(src)
    errors, warnings = [], []
    allowed = CLEANUP_VERBS if cleanup else SEED_VERBS
    kind = "cleanup" if cleanup else "seed"

    for ln, text in metas:
        errors.append(f"line {ln}: psql meta-command '{text.split()[0]}' is not allowed in a {kind} file; stop and ask")

    for s in stmts:
        up = re.sub(r"\s+", " ", s.clean.upper())
        verb = s.verb
        if verb in TXN_VERBS:
            errors.append(f"line {s.line}: transaction control ({verb}); the wrapper adds BEGIN/ROLLBACK or COMMIT, "
                          "so running this file would commit. Stop and ask the user before editing it")
            continue
        if verb not in allowed:
            errors.append(f"line {s.line}: {verb or '?'} is not allowed in a {kind} file "
                          f"(allowed: {', '.join(sorted(allowed))}); stop and ask")
            continue
        if re.search(r"\bDBLINK", up):
            errors.append(f"line {s.line}: dblink can write to another database outside this transaction")
        if re.search(r"\b(SETVAL|PG_TERMINATE_BACKEND|PG_CANCEL_BACKEND|LO_\w+)\s*\(", up):
            warnings.append(f"line {s.line}: calls a function whose effect a ROLLBACK does not undo")
        if not cleanup:
            if verb == "WITH" and re.search(r"\b(DELETE|TRUNCATE)\b|(?<!DO )\bUPDATE\b", up):
                errors.append(f"line {s.line}: WITH statement in a seed file modifies existing rows")
            if "INSERT" in up and "ON CONFLICT" not in up and verb in ("INSERT", "WITH"):
                warnings.append(f"line {s.line}: INSERT without ON CONFLICT DO NOTHING is not idempotent")
            if re.search(r"ON CONFLICT\b.*\bDO UPDATE\b", up):
                warnings.append(f"line {s.line}: ON CONFLICT DO UPDATE overwrites existing rows; seeds use DO NOTHING")
        if verb == "DO" or s.bodies:
            for bline, body in s.bodies:
                words = body_words(body)
                for bad in ("COMMIT", "ROLLBACK", "SAVEPOINT", "RELEASE"):
                    if re.search(rf"\b{bad}\b", words):
                        errors.append(f"line {bline}: {bad} inside a $$ body ends or splits the wrapper's transaction")
                if re.search(r"\b(CREATE|ALTER|DROP|TRUNCATE|GRANT|REVOKE|VACUUM|CALL)\b", words):
                    errors.append(f"line {bline}: DDL or CALL inside a $$ body; stop and ask")
                if re.search(r"\bEXECUTE\b", words):
                    warnings.append(f"line {bline}: dynamic SQL (EXECUTE) inside a $$ body; read what it runs")
                if not cleanup and re.search(r"\bDELETE\b", words):
                    errors.append(f"line {bline}: DELETE inside a seed DO block")
                if not cleanup and re.search(r"(?<!DO )\bUPDATE\b", words):
                    warnings.append(f"line {bline}: UPDATE inside a seed DO block changes existing rows")

    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("error:", e)
    print(f"{path}: {len(stmts)} statement(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


def top_level_verb(clean):
    """The verb that sets the command tag: the first INSERT/UPDATE/DELETE/SELECT outside parentheses."""
    depth = 0
    for m in re.finditer(r"[()]|\b(INSERT|UPDATE|DELETE|SELECT|MERGE)\b", clean, re.I):
        tok = m.group(0)
        if tok == "(":
            depth += 1
        elif tok == ")":
            depth -= 1
        elif depth == 0:
            return tok.upper()
    return ""


def values_rows(clean):
    """Rows an INSERT defines: count of top-level VALUES tuples, 1 for DEFAULT VALUES, None for INSERT ... SELECT."""
    if re.search(r"\bDEFAULT\s+VALUES\b", clean, re.I):
        return 1
    depth, rows, in_values = 0, 0, False
    for m in re.finditer(r"[()]|\bVALUES\b|\bON\s+CONFLICT\b|\bRETURNING\b|\bSELECT\b", clean, re.I):
        tok = m.group(0).upper()
        if tok == "(":
            if depth == 0 and in_values:
                rows += 1
            depth += 1
        elif tok == ")":
            depth -= 1
        elif depth == 0:
            if tok == "VALUES":
                in_values = True
            elif tok == "SELECT" and not in_values:
                return None
            elif in_values:
                break
    return rows if in_values else None


def counts(path, out_path):
    stmts, _ = split_sql(open(path, encoding="utf-8").read())
    out = open(out_path, encoding="utf-8").read()
    if re.search(r"^(psql:.*)?ERROR:", out, re.M):
        print("error: the psql output contains an ERROR; fix that before comparing counts")
        return 1
    reported = [int(m.group(1)) for m in re.finditer(r"^INSERT \d+ (\d+)\s*$", out, re.M)]
    inserts = [s for s in stmts if top_level_verb(s.clean) == "INSERT"]
    if len(reported) != len(inserts):
        print(f"error: the file has {len(inserts)} top-level INSERT(s) but psql printed {len(reported)} "
              "INSERT line(s); pass the output of this file's run only")
        return 2
    problems = 0
    for s, got in zip(inserts, reported):
        target = re.search(r"\bINSERT\s+INTO\s+([^\s(]+)", s.clean, re.I)
        target = target.group(1) if target else "?"
        want = values_rows(s.clean)
        if want is None:
            print(f"check  line {s.line}: {target}: inserted {got} (INSERT ... SELECT; compare by hand)")
        elif got < want:
            problems += 1
            print(f"SHORT  line {s.line}: {target}: inserted {got} of {want}; "
                  f"{want - got} row(s) collided on a unique key or already existed. Find which with a query on the seeded keys")
        else:
            print(f"ok     line {s.line}: {target}: inserted {got} of {want}")
    do_blocks = sum(1 for s in stmts if s.verb == "DO")
    if do_blocks:
        print(f"note: {do_blocks} DO block(s) print no counts; check their RAISE NOTICE output")
    return 1 if problems else 0


def main(argv):
    try:
        if len(argv) >= 2 and argv[0] == "lint" and set(argv[2:]) <= {"--cleanup"}:
            return lint(argv[1], "--cleanup" in argv[2:])
        if len(argv) == 3 and argv[0] == "counts":
            return counts(argv[1], argv[2])
    except (OSError, ValueError) as e:
        print("error:", e)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
