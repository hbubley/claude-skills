"""Print the text of a resume (.pdf, .docx, .md, .txt) plus a page count.

Usage: python extract_text.py <file>

For .docx files every paragraph is printed with its index ([p12]) so that
apply_docx_edits.py can target it; table cell text is printed too, because a
resume laid out in tables is an ATS problem worth flagging.
"""
import sys
from pathlib import Path


def pdf(path):
    from pypdf import PdfReader
    r = PdfReader(path)
    print(f"# {path} — {len(r.pages)} page(s)")
    for i, p in enumerate(r.pages, 1):
        print(f"\n--- page {i} ---")
        print(p.extract_text() or "(no extractable text: possibly a scanned image — an ATS will not read it)")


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
