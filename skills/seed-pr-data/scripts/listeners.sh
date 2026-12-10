#!/usr/bin/env bash
# Step 4: what answers on a TCP port, and which containers publish it.
# Prints process names only, never command lines, which can carry a DSN or password.
# Usage: listeners.sh <port>
set -uo pipefail

port="${1:-}"
case "$port" in
  ''|*[!0-9]*) echo "usage: listeners.sh <port>" >&2; exit 2 ;;
esac

echo "== listeners on port $port (process, pid, address)"
found=0
if command -v lsof >/dev/null 2>&1; then
  while IFS=' ' read -r pid addr; do
    [ -n "$pid" ] || continue
    name="$(ps -o comm= -p "$pid" 2>/dev/null)"
    echo "${name:-?}  pid=$pid  $addr"
    found=1
  done < <(lsof -nP -iTCP:"$port" -sTCP:LISTEN -Fpn 2>/dev/null |
           awk '/^p/{pid=substr($0,2)} /^n/{print pid, substr($0,2)}' | sort -u)
elif command -v ss >/dev/null 2>&1; then
  # ss prints users:(("name",pid=N,fd=N)), which holds the name only.
  while read -r line; do
    echo "$line"
    found=1
  done < <(ss -ltnpH "sport = :$port" 2>/dev/null | awk '{print $4, $6}')
else
  echo "neither lsof nor ss is available"
fi
if [ "$found" = 0 ]; then
  echo "(none visible; a server run by another user, such as a system service, may need sudo to list)"
fi

echo "== containers publishing port $port"
if command -v docker >/dev/null 2>&1; then
  out="$(docker ps --filter "publish=$port" --format '{{.Names}}  {{.Image}}  {{.Ports}}' 2>&1)" ||
    { echo "docker is installed but not answering: $out"; exit 0; }
  echo "${out:-(none)}"
else
  echo "(docker not installed)"
fi
