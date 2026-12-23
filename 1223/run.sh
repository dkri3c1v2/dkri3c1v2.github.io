#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
mkdir -p work data

if [[ ! -x work/venv/bin/python ]]; then
  python3 -m venv work/venv
fi

export PIP_CACHE_DIR="$ROOT/work/pip-cache"
if ! work/venv/bin/python -c 'import flask, flask_sqlalchemy, psycopg2' >/dev/null 2>&1; then
  echo 'Installing Python dependencies...'
  work/venv/bin/python -m pip install -r requirements.txt
fi

if [[ -z "${ADMIN_PASSWORD:-}" ]]; then
  if [[ ! -f data/admin-password.txt ]]; then
    work/venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(16))' > data/admin-password.txt
    chmod 600 data/admin-password.txt
  fi
  ADMIN_PASSWORD="$(cat data/admin-password.txt)"
fi
export ADMIN_PASSWORD

if [[ -z "${SECRET_KEY:-}" ]]; then
  if [[ ! -f data/secret-key.txt ]]; then
    work/venv/bin/python -c 'import secrets; print(secrets.token_hex(32))' > data/secret-key.txt
    chmod 600 data/secret-key.txt
  fi
  SECRET_KEY="$(cat data/secret-key.txt)"
fi
export SECRET_KEY

work/venv/bin/python -m hotel_common.init_db
echo 'Frontend: http://127.0.0.1:5000'
echo 'Backend:  http://127.0.0.1:5001'
echo 'Admin user: admin'
echo "Admin password: $ADMIN_PASSWORD"
echo 'Press Ctrl+C to stop both servers.'

work/venv/bin/python -m hotel_frontend.app &
FRONTEND_PID=$!
work/venv/bin/python -m hotel_backend.app &
BACKEND_PID=$!

cleanup() {
  kill "$FRONTEND_PID" "$BACKEND_PID" 2>/dev/null || true
  wait "$FRONTEND_PID" "$BACKEND_PID" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT TERM

while kill -0 "$FRONTEND_PID" 2>/dev/null && kill -0 "$BACKEND_PID" 2>/dev/null; do
  sleep 1
done
echo 'A server stopped unexpectedly.' >&2
exit 1
