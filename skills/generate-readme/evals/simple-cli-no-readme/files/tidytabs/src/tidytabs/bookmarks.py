"""Parse and rewrite Netscape-format bookmark files."""
import urllib.request
from bs4 import BeautifulSoup


class Tree:
    def __init__(self, soup):
        self.soup = soup

    def links(self):
        return self.soup.find_all("a")

    def count(self):
        return len(self.links())


def load(path):
    return Tree(BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser"))


def dedupe(tree):
    seen, removed = set(), 0
    for a in tree.links():
        url = a.get("href", "").rstrip("/")
        if url in seen:
            a.parent.decompose()
            removed += 1
        seen.add(url)
    return removed


def drop_dead(tree, timeout=5):
    removed = 0
    for a in tree.links():
        try:
            urllib.request.urlopen(urllib.request.Request(a["href"], method="HEAD"), timeout=timeout)
        except Exception:
            a.parent.decompose()
            removed += 1
    return removed


def sort_folders(tree, how):
    if how == "none":
        return
    key = (lambda a: a.text.lower()) if how == "name" else (lambda a: int(a.get("add_date", 0)))
    for dl in tree.soup.find_all("dl"):
        items = sorted([dt for dt in dl.find_all("dt", recursive=False) if dt.a], key=lambda dt: key(dt.a))
        for dt in items:
            dl.append(dt.extract())


def save(tree, path):
    path.write_text(str(tree.soup), encoding="utf-8")
