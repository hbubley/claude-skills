"""Print the text of a resume (.pdf, .docx, .md, .txt) plus a page count.

Usage: python extract_text.py <file>

For .docx files every paragraph is printed with its index ([p12]) so that
apply_docx_edits.py can target it; table cell text is printed too, because a
resume laid out in tables is an ATS problem worth flagging.
"""
import sys
from pathlib import Path


def tidy(text):
    """Layout mode pads text with spaces to mimic positions; keep line breaks, drop the padding."""
    import re
    lines = [re.sub(r" {2,}", "   ", ln).strip() for ln in text.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def pdf(path):
    from pypdf import PdfReader
    r = PdfReader(path)
    print(f"# {path} — {len(r.pages)} page(s)")
    print("# Note: odd characters or merged lines here can be extraction quirks, not ATS problems in the file.")
    for i, p in enumerate(r.pages, 1):
        print(f"\n--- page {i} ---")
        # Layout mode keeps visual lines apart (plain mode merges e.g. a large centered
        # name with the line below it, which looks like a parsing bug but isn't).
        try:
            text = tidy(p.extract_text(extraction_mode="layout"))
        except Exception:
            text = p.extract_text()
        print(text or "(no extractable text: possibly a scanned image — an ATS will not read it)")
        bad = text.count("\x7f") + text.count("�")
        if bad:
            print(f"# NOTE: {bad} unreadable character(s) on this page, usually bullet symbols in a font "
                  "without a Unicode map. Minor for most ATS; mention it, don't overstate it.")


def docx_(path):
    import docx
    d = docx.Document(path)
    print(f"# {path}")
    for i, p in enumerate(d.paragraphs):
        if p.text.strip():
            print(f"[p{i}] ({p.style.name}) {p.text}")
    if d.tables:
        print(f"\n# NOTE: {len(d.tables)} table(s) found — many ATS parsers read tables poorly")
        for t_i, t in enumerate(d.tables):
            for row in t.rows:
                cells = [c.text.strip() for c in row.cells if c.text.strip()]
                if cells:
                    print(f"[table{t_i}] " + " | ".join(cells))
    sec = d.sections[0]
    hdr = " ".join(p.text for p in sec.header.paragraphs if p.text.strip())
    if hdr:
        print(f"\n# NOTE: text in page header (some ATS skip headers): {hdr}")


def main():
    path = Path(sys.argv[1]).expanduser()
    ext = path.suffix.lower()
    if ext == ".pdf":
        pdf(path)
    elif ext == ".docx":
        docx_(path)
    else:
        print(path.read_text())


if __name__ == "__main__":
    main()
