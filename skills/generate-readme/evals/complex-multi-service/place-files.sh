#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
cd fleet-telemetry && git init -q
