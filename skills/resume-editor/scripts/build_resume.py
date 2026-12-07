"""Build an ATS-friendly resume (.pdf and/or .docx) from a JSON description.

Usage: python build_resume.py resume.json out.pdf [out.docx ...] [--max-pages N]

With --max-pages, the PDF build also prints a fit report: the page count, roughly
how many lines spill past page N, and every line of text whose last wrapped line
holds only one or two words. Shortening those is the cheapest way to win back
space, before cutting content.

The layout is deliberately plain: one column, no tables or text boxes, real
text (not images), standard fonts and section headings, contact details in
the body rather than a page header. That is what applicant tracking systems
parse most reliably.

JSON shape (every section key is optional; use whichever fit):
{
  "name": "Jane Doe",
  "headline": "Senior Software Engineer | Full-Stack",          (optional)
  "contact": ["Austin, TX", "(555) 555-5555", "jane@x.com", "linkedin.com/in/jane"],
             (or a list of lists, one centered line each, to control where it wraps)
  "sections": [
    {"title": "Professional Summary", "paragraphs": ["..."]},
    {"title": "Skills", "items": [{"label": "Languages", "text": "Python, Go"}]},
    {"title": "Experience", "entries": [
        {"heading": "Acme Corp | Senior Engineer",
         "subheading": "June 2022 – Present | Remote",
         "bullets": ["Did a thing", "..."]},
        {"heading": "Beta Inc | Denver, CO",                      (promotions: one company, several roles)
         "roles": [{"title": "Tech Lead", "dates": "May 2023 – May 2024", "bullets": ["..."]},
                   {"title": "Senior Engineer", "dates": "Sep 2022 – May 2023", "bullets": ["..."]}]}]},
    {"title": "Education", "entries": [{"heading": "...", "subheading": "..."}]},
    {"title": "Certifications", "bullets": ["..."]}
  ]
}
"""
import json
import sys
from pathlib import Path

FONT_PT = 10.5
MARGIN_IN = 0.6


def layout(data):
    """Optional "layout" key in the JSON, to fit a page: {"font_pt": 10, "margin_in": 0.5,
    "line_height": 1.2, "section_gap": 6}. Stay at font_pt >= 10 and margin_in >= 0.5 for readability."""
    lay = data.get("layout", {})
    return {"font_pt": lay.get("font_pt", FONT_PT), "margin_in": lay.get("margin_in", MARGIN_IN),
            "line_height": lay.get("line_height", 1.3), "gap": lay.get("section_gap", 8)}

# TrueType fonts to embed in the PDF, first match wins. An embedded TTF carries
# a Unicode map, so parsers (ATS, pypdf) read "•", "–", "é" correctly. The
# built-in Helvetica does not: its bullets come out as a DEL control character
# and can merge lines. Order: macOS, Linux, Windows.
FONT_CANDIDATES = [
    ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
     "/System/Library/Fonts/Supplemental/Arial Italic.ttf", "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf"),
    ("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
     "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf"),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"),
    ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/ariali.ttf", "C:/Windows/Fonts/arialbi.ttf"),
]


def contact_lines(data):
    """Contact as centered lines: a flat list is one line; a list of lists is one line per inner list."""
    c = data.get("contact") or []
    groups = c if c and isinstance(c[0], list) else [c] if c else []
    return [" | ".join(g) for g in groups]


def register_fonts():
    """Return (regular, bold, italic) font names, embedding a TTF family if one exists."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.fonts import addMapping
    for paths in FONT_CANDIDATES:
        if all(Path(p).exists() for p in paths):
            names = ("ResumeSans", "ResumeSans-Bold", "ResumeSans-Italic", "ResumeSans-BoldItalic")
            for n, p in zip(names, paths):
                pdfmetrics.registerFont(TTFont(n, p))
            for (bold, italic), n in zip([(0, 0), (1, 0), (0, 1), (1, 1)], names):
                addMapping("ResumeSans", bold, italic, n)
            return names[0], names[1], names[2]
    print("warning: no TrueType font found; using built-in Helvetica (bullets may not extract cleanly)", file=sys.stderr)
    return "Helvetica", "Helvetica-Bold", "Helvetica-Oblique"


def role_markup(r, esc):
    """One line per role under a company: bold title, then italic dates."""
    dates = f" | <i>{esc(r['dates'])}</i>" if r.get("dates") else ""
    return f"<b>{esc(r['title'])}</b>{dates}"


def build_pdf(data, out):
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
    from xml.sax.saxutils import escape as esc

    reg, bold, ital = register_fonts()
    L = layout(data)
    base = ParagraphStyle("base", fontName=reg, bulletFontName=reg, fontSize=L["font_pt"], leading=L["font_pt"] * L["line_height"])
    name = ParagraphStyle("name", parent=base, fontName=bold, fontSize=20, leading=24, alignment=1)
    center = ParagraphStyle("center", parent=base, alignment=1)
    h = ParagraphStyle("h", parent=base, fontName=bold, fontSize=12, leading=15, spaceBefore=L["gap"])
    eh = ParagraphStyle("eh", parent=base, fontName=bold, spaceBefore=5)
    sub = ParagraphStyle("sub", parent=base, fontName=ital, textColor=colors.HexColor("#333333"))
    bullet = ParagraphStyle("bullet", parent=base, leftIndent=14, bulletIndent=4, spaceBefore=1)
    role = ParagraphStyle("role", parent=base, spaceBefore=3)

    story = [Paragraph(esc(data["name"]), name)]
    if data.get("headline"):
        story.append(Paragraph(esc(data["headline"]), center))
    for line in contact_lines(data):
        story.append(Paragraph(esc(line), center))
    for s in data.get("sections", []):
        story.append(Paragraph(esc(s["title"].upper()), h))
        story.append(HRFlowable(width="100%", thickness=0.6, color=colors.black, spaceBefore=1, spaceAfter=3))
        for p in s.get("paragraphs", []):
            story.append(Paragraph(esc(p), base))
        for it in s.get("items", []):
            story.append(Paragraph(f"<b>{esc(it['label'])}:</b> {esc(it['text'])}", base))
        for e in s.get("entries", []):
            story.append(Paragraph(esc(e["heading"]), eh))
            if e.get("subheading"):
                story.append(Paragraph(esc(e["subheading"]), sub))
            for b in e.get("bullets", []):
                story.append(Paragraph(esc(b), bullet, bulletText="•"))
            for r in e.get("roles", []):
                story.append(Paragraph(role_markup(r, esc), role))
                for b in r.get("bullets", []):
                    story.append(Paragraph(esc(b), bullet, bulletText="•"))
        for b in s.get("bullets", []):
            story.append(Paragraph(esc(b), bullet, bulletText="•"))
    m = L["margin_in"] * inch
    doc = SimpleDocTemplate(str(out), pagesize=letter, leftMargin=m, rightMargin=m, topMargin=m, bottomMargin=m,
                            title=f"{data['name']} Resume", author=data["name"])
    doc.build(story)


def build_docx(data, out):
    L = layout(data)
    import docx
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, Inches

    d = docx.Document()
    for sec in d.sections:
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Inches(L["margin_in"])
    normal = d.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(L["font_pt"])
    normal.paragraph_format.space_after = Pt(0)

    def para(text="", bold=False, italic=False, size=None, align=None, space_before=0, style=None):
        p = d.add_paragraph(style=style)
        if text:
            r = p.add_run(text)
            r.bold, r.italic = bold, italic
            if size:
                r.font.size = Pt(size)
        if align is not None:
            p.alignment = align
        p.paragraph_format.space_before = Pt(space_before)
        return p

    def rule(p):  # bottom border under a section heading
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        b = OxmlElement("w:bottom")
        for k, v in {"w:val": "single", "w:sz": "6", "w:space": "1", "w:color": "000000"}.items():
            b.set(qn(k), v)
        bdr.append(b)
        pPr.append(bdr)

    C = WD_ALIGN_PARAGRAPH.CENTER
    para(data["name"], bold=True, size=20, align=C)
    if data.get("headline"):
        para(data["headline"], align=C)
    for line in contact_lines(data):
        para(line, align=C)
    for s in data.get("sections", []):
        hp = para(s["title"].upper(), bold=True, size=12, space_before=L["gap"])
        hp.paragraph_format.space_after = Pt(3)
        rule(hp)
        for t in s.get("paragraphs", []):
            para(t)
        for it in s.get("items", []):
            p = d.add_paragraph()
            p.add_run(it["label"] + ": ").bold = True
            p.add_run(it["text"])
        for e in s.get("entries", []):
            para(e["heading"], bold=True, space_before=5)
            if e.get("subheading"):
                para(e["subheading"], italic=True)
            for b in e.get("bullets", []):
                para(b, style="List Bullet")
            for r in e.get("roles", []):
                p = para(space_before=3)
                p.add_run(r["title"]).bold = True
                if r.get("dates"):
                    p.add_run(" | ")
                    p.add_run(r["dates"]).italic = True
                for b in r.get("bullets", []):
                    para(b, style="List Bullet")
        for b in s.get("bullets", []):
            para(b, style="List Bullet")
    d.core_properties.title = f"{data['name']} Resume"
    d.core_properties.author = data["name"]
    d.save(str(out))


def short_wraps(data):
    """Texts whose last wrapped line has at most two words, as (words_on_last_line, text)."""
    # Wrap with the same Paragraph styles build_pdf uses, so the result matches the PDF.
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph
    from xml.sax.saxutils import escape as esc
    reg, _, _ = register_fonts()
    L = layout(data)
    full = letter[0] - 2 * L["margin_in"] * inch
    base = ParagraphStyle("base", fontName=reg, bulletFontName=reg, fontSize=L["font_pt"], leading=L["font_pt"] * L["line_height"])
    bullet = ParagraphStyle("bullet", parent=base, leftIndent=14, bulletIndent=4)
    paras = []  # (plain text, Paragraph)
    for s in data.get("sections", []):
        paras += [(p, Paragraph(esc(p), base)) for p in s.get("paragraphs", [])]
        paras += [(f"{it['label']}: {it['text']}", Paragraph(f"<b>{esc(it['label'])}:</b> {esc(it['text'])}", base))
                  for it in s.get("items", [])]
        bullets = [b for e in s.get("entries", []) for b in e.get("bullets", [])] + s.get("bullets", [])
        bullets += [b for e in s.get("entries", []) for r in e.get("roles", []) for b in r.get("bullets", [])]
        paras += [(b, Paragraph(esc(b), bullet, bulletText="•")) for b in bullets]
    found = []
    for text, p in paras:
        p.wrap(full, 10_000)
        lines = p.blPara.lines
        if len(lines) < 2:
            continue
        last = lines[-1]
        words = last[1] if isinstance(last, tuple) else [w for f in last.words for w in getattr(f, "text", "").split()]
        if len(words) <= 2:
            found.append((len(words), text))
    return found


def fit_report(data, pdf, max_pages):
    from pypdf import PdfReader
    pages = PdfReader(str(pdf)).pages
    print(f"fit: {len(pages)} page(s), target {max_pages}")
    if len(pages) > max_pages:
        spill = sum(len([l for l in p.extract_text().splitlines() if l.strip()]) for p in pages[max_pages:])
        print(f"fit: about {spill} line(s) past page {max_pages}")
    wraps = short_wraps(data)
    if wraps:
        print("fit: lines whose last wrapped line has only 1-2 words (shorten these first):")
        for n, text in wraps:
            print(f"  - [{n} word(s)] {text[:90]}{'…' if len(text) > 90 else ''}")


def main():
    args = sys.argv[1:]
    max_pages = None
    if "--max-pages" in args:
        i = args.index("--max-pages")
        max_pages = int(args[i + 1])
        del args[i:i + 2]
    data = json.loads(Path(args[0]).read_text())
    for out in map(Path, args[1:]):
        out = out.expanduser()
        if out.suffix.lower() == ".pdf":
            build_pdf(data, out)
            if max_pages:
                fit_report(data, out, max_pages)
        elif out.suffix.lower() == ".docx":
            build_docx(data, out)
        else:
            sys.exit(f"unsupported output type: {out}")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
