#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
cd tidytabs && git init -q && git remote add origin https://github.com/jreyes-dev/tidytabs.git
