#!/usr/bin/env bash
# Adapted from https://github.com/nyrahul/wisecow (Apache-2.0).
# Changes: configurable port and writable response FIFO under /tmp.
set -Eeuo pipefail

SRVPORT="${PORT:-4499}"
RSPFILE=/tmp/wisecow-response

rm -f "$RSPFILE"
mkfifo "$RSPFILE"

get_api() {
  read -r line || true
  printf '%s\n' "$line"
}

handleRequest() {
  get_api
  mod="$(fortune)"
  cat <<EOF > "$RSPFILE"
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Connection: close

<pre>$(cowsay "$mod")</pre>
EOF
}

prerequisites() {
  command -v cowsay >/dev/null 2>&1 &&
  command -v fortune >/dev/null 2>&1 &&
  command -v nc >/dev/null 2>&1 || {
    echo "Install prerequisites: fortune-mod, cowsay, netcat-openbsd." >&2
    exit 1
  }
}

main() {
  prerequisites
  echo "Wisecow listening on port=$SRVPORT..."
  while true; do
    cat "$RSPFILE" | nc -lN "$SRVPORT" | handleRequest || true
    sleep 0.01
  done
}
main
