#!/usr/bin/env bash
set -euo pipefail

: "${DATABASE_URL:?Set DATABASE_URL to your PostgreSQL connection URL}"
: "${SECRET_KEY:?Set SECRET_KEY to a random value}"
: "${ADMIN_PASSWORD:?Set ADMIN_PASSWORD to a strong password}"

python -m hotel_common.init_db
exec gunicorn --bind "0.0.0.0:${PORT:-10000}" wsgi:app
