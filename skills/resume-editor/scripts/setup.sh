#!/usr/bin/env bash
# Creates (once) a private Python environment with the libraries the resume
# scripts need, then prints the path to its python. Usage:
#   PY=$(bash scripts/setup.sh)
set -eu
VENV="${RESUME_EDITOR_VENV:-$HOME/.cache/resume-editor-venv}"
if [ ! -x "$VENV/bin/python" ]; then
  python3 -m venv "$VENV" >&2
fi
if ! "$VENV/bin/python" -c "import pypdf, docx, reportlab" 2>/dev/null; then
  "$VENV/bin/pip" install -q --disable-pip-version-check pypdf python-docx reportlab >&2
fi
echo "$VENV/bin/python"
