#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."

if ! docker info >/dev/null 2>&1; then
  echo "Open Docker Desktop, then rerun this script."
  exit 1
fi

echo "Stopping FlowPilot without deleting PostgreSQL data..."
docker compose down --remove-orphans

echo "Rebuilding upgraded backend and frontend..."
docker compose build --no-cache backend frontend celery

echo "Starting FlowPilot AI 3.0..."
docker compose up
