#!/bin/sh
set -eu

if [ "${RUN_MIGRATIONS:-true}" = "true" ]; then
  echo "[physiotrack-backend] Running Alembic database migrations..."
  alembic upgrade head
fi

echo "[physiotrack-backend] Starting Uvicorn API server..."
exec uvicorn app.main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers "${UVICORN_WORKERS:-2}" \
  --proxy-headers \
  --forwarded-allow-ips="*"
