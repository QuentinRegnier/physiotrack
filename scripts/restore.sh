#!/usr/bin/env bash
set -euo pipefail

# PhysioTrack PostgreSQL Restore Script
# Usage: ./scripts/restore.sh <path/to/physiotrack_YYYYMMDD_HHMMSS.sql.gz>

if [ $# -lt 1 ]; then
  echo "Usage: $0 <backup_file.sql.gz>"
  exit 1
fi

BACKUP_FILE="$1"
CONTAINER_NAME="${POSTGRES_CONTAINER:-physiotrack-db}"
DB_NAME="${POSTGRES_DB:-physiotrack}"
DB_USER="${POSTGRES_USER:-physiotrack}"

if [ ! -f "${BACKUP_FILE}" ]; then
  echo "Error: backup file '${BACKUP_FILE}' not found."
  exit 1
fi

echo "[PhysioTrack] Restoring '${BACKUP_FILE}' into '${DB_NAME}' on container '${CONTAINER_NAME}'..."
gunzip -c "${BACKUP_FILE}" | docker exec -i "${CONTAINER_NAME}" psql -U "${DB_USER}" -d "${DB_NAME}"

echo "[PhysioTrack] Restore complete."
