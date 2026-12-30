#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8050}"
WORKERS="${WORKERS:-2}"

exec gunicorn "src.app.main:server" \
  --bind "${HOST}:${PORT}" \
  --workers "${WORKERS}" \
  --timeout 120
