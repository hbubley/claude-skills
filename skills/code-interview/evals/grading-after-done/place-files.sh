#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
f=code-interviews/2026-12-05-1400-login-streak
sed "s/START_EPOCH/$(( $(date +%s) - 1680 ))/" "$f/session.json.template" > "$f/session.json"
rm "$f/session.json.template"
