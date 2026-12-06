from pathlib import Path
from tidytabs.bookmarks import load, dedupe

def test_dedupe(tmp_path: Path):
    f = tmp_path / "b.html"
    f.write_text('<DL><DT><A HREF="https://a.com/">A</A><DT><A HREF="https://a.com">A2</A></DL>')
    t = load(f)
    assert dedupe(t) == 1
