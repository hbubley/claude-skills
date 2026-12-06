"""Apply approved text edits to a .docx in place, keeping its formatting.

Usage: python apply_docx_edits.py in.docx edits.json out.docx

edits.json is a list of operations, each targeting a paragraph by the index
extract_text.py printed ([p12]) and guarded by the paragraph's current text so
a wrong index fails loudly instead of editing the wrong line:

  [{"op": "replace", "p": 12, "old": "current full text", "new": "new text"},
   {"op": "delete",  "p": 14, "old": "current full text"},
   {"op": "insert_after", "p": 15, "old": "current full text", "new": "new bullet text"}]

Paragraph indexes refer to the ORIGINAL document; the script applies edits
bottom-up so earlier inserts/deletes don't shift later targets.
Replacement keeps the paragraph's style and the first run's font (bold,
size...). Inserted paragraphs copy the style of the paragraph they follow.
If a change needs more than this (moving sections, reformatting for ATS),
rebuild with build_resume.py instead.
"""
import copy
import json
import sys


def set_text(p, text):
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def main():
    import docx
    src, edits_path, out = sys.argv[1:4]
    d = docx.Document(src)
    paras = list(d.paragraphs)
    edits = json.load(open(edits_path))
    errors = []
    for e in edits:
        cur = paras[e["p"]].text if e["p"] < len(paras) else None
        if cur is None or cur.strip() != e["old"].strip():
            errors.append(f"p{e['p']}: expected {e['old']!r}, found {cur!r}")
    if errors:
        sys.exit("No changes written; these targets don't match:\n" + "\n".join(errors))
    for e in sorted(edits, key=lambda e: e["p"], reverse=True):
        p = paras[e["p"]]
        if e["op"] == "replace":
            set_text(p, e["new"])
        elif e["op"] == "delete":
            p._p.getparent().remove(p._p)
        elif e["op"] == "insert_after":
            new_p = copy.deepcopy(p._p)
            p._p.addnext(new_p)
            from docx.text.paragraph import Paragraph
            set_text(Paragraph(new_p, p._parent), e["new"])
        else:
            sys.exit(f"unknown op {e['op']}")
    d.save(out)
    print(f"wrote {out} ({len(edits)} edits)")


if __name__ == "__main__":
    main()
