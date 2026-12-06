#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
f=code-interviews/2026-12-05-1500-course-order
sed "s/START_EPOCH/$(( $(date +%s) - 900 ))/" "$f/session.json.template" > "$f/session.json"
rm "$f/session.json.template"
