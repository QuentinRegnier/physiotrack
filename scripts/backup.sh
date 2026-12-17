#!/usr/bin/env bash
set -euo pipefail

# PhysioTrack PostgreSQL Backup Script
# Usage: ./scripts/backup.sh [output_directory]

BACKUP_DIR="${1:-./backups}"
CONTAINER_NAME="${POSTGRES_CONTAINER:-physiotrack-db}"
DB_NAME="${POSTGRES_DB:-physiotrack}"
DB_USER="${POSTGRES_USER:-physiotrack}"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
OUT_FILE="${BACKUP_DIR}/physiotrack_${TIMESTAMP}.sql.gz"

mkdir -p "${BACKUP_DIR}"

echo "[PhysioTrack] Creating PostgreSQL backup from container '${CONTAINER_NAME}'..."
docker exec -t "${CONTAINER_NAME}" pg_dump -U "${DB_USER}" -d "${DB_NAME}" --clean --if-exists | gzip > "${OUT_FILE}"

echo "[PhysioTrack] Backup written to: ${OUT_FILE}"
ls -lh "${OUT_FILE}"
