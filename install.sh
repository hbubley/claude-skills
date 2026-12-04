#!/usr/bin/env bash
# Symlinks every skill in ./skills into ~/.claude/skills so Claude Code can use it.
# Safe to re-run: existing links are refreshed; real folders with the same name are skipped.
set -euo pipefail
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
mkdir -p "$TARGET"
for skill in "$REPO_DIR"/skills/*/; do
  name="$(basename "$skill")"
  dest="$TARGET/$name"
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    echo "skip  $name (a real folder already exists at $dest)"
    continue
  fi
  ln -sfn "${skill%/}" "$dest"
  echo "link  $name -> $dest"
done
