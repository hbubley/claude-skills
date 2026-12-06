#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
cd meal-planner && mv env.local-secret .env && git init -q && git remote add origin https://github.com/jreyes-dev/meal-planner.git
