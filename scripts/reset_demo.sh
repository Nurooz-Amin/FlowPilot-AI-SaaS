#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
read -r -p "This deletes FlowPilot database, Redis and uploaded-file volumes. Continue? [y/N] " answer
case "$answer" in
  y|Y|yes|YES)
    docker compose down -v
    echo "FlowPilot demo data has been reset. Run ./scripts/start_docker.sh to recreate it."
    ;;
  *) echo "Cancelled." ;;
esac
