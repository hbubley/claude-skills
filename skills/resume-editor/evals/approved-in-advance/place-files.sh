#!/usr/bin/env bash
# Copy the inputs, and pre-build the skill's Python environment in this run's HOME
# so the PDF can be built even if the run itself can't reach the package index.
set -eu
cp -R "$(dirname "$0")/files/." .
VENV="$HOME/.cache/resume-editor-venv"
python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --disable-pip-version-check pypdf python-docx reportlab
echo "scaffold HOME=$HOME" > .scaffold-home.txt
