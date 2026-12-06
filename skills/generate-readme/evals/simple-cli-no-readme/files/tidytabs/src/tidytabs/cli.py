"""tidytabs: dedupe, sort and prune a browser bookmarks HTML export."""
import argparse
from pathlib import Path

from .bookmarks import load, dedupe, drop_dead, sort_folders, save


def main(argv=None):
    p = argparse.ArgumentParser(prog="tidytabs", description="Clean up a bookmarks.html export from Chrome, Firefox or Safari.")
    p.add_argument("input", type=Path, help="bookmarks HTML export")
    p.add_argument("-o", "--output", type=Path, help="where to write the cleaned file (default: <input>.tidy.html)")
    p.add_argument("--check-links", action="store_true", help="drop bookmarks whose URL returns 404 or no longer resolves")
    p.add_argument("--sort", choices=["name", "date", "none"], default="name", help="how to order bookmarks inside each folder")
    p.add_argument("--dry-run", action="store_true", help="print a summary without writing a file")
    args = p.parse_args(argv)

    tree = load(args.input)
    before = tree.count()
    removed_dupes = dedupe(tree)
    removed_dead = drop_dead(tree) if args.check_links else 0
    sort_folders(tree, args.sort)
    print(f"{before} bookmarks -> {tree.count()} ({removed_dupes} duplicates, {removed_dead} dead links removed)")
    if not args.dry_run:
        out = args.output or args.input.with_suffix(".tidy.html")
        save(tree, out)
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
