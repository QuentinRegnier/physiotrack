#!/usr/bin/env bash
set -euo pipefail

# Build, tag, and optionally push PhysioTrack Docker images for Portainer deployment
# Usage:
#   ./scripts/build-images.sh [registry_prefix] [tag] [--push]
# Example:
#   ./scripts/build-images.sh ghcr.io/myorg 1.0.0 --push

PREFIX="${1:-physiotrack}"
TAG="${2:-1.0.0}"
PUSH="${3:-}"

if [ "${PREFIX}" = "physiotrack" ]; then
  BACKEND_IMG="physiotrack-backend:${TAG}"
  FRONTEND_IMG="physiotrack-frontend:${TAG}"
else
  BACKEND_IMG="${PREFIX}/physiotrack-backend:${TAG}"
  FRONTEND_IMG="${PREFIX}/physiotrack-frontend:${TAG}"
fi

echo "[PhysioTrack] Building backend image: ${BACKEND_IMG}"
docker build -t "${BACKEND_IMG}" -f backend/Dockerfile ./backend

echo "[PhysioTrack] Building frontend image: ${FRONTEND_IMG}"
docker build -t "${FRONTEND_IMG}" -f frontend/Dockerfile ./frontend

if [ "${PUSH}" = "--push" ]; then
  echo "[PhysioTrack] Pushing ${BACKEND_IMG} and ${FRONTEND_IMG}..."
  docker push "${BACKEND_IMG}"
  docker push "${FRONTEND_IMG}"
fi

echo "[PhysioTrack] Done."
