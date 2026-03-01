#!/usr/bin/env bash
#
# Остановка стенда (Vision + Cognitive).
#
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PID_FILE="${ROOT_DIR}/.stand.pids"

cd "${ROOT_DIR}"

if [[ -f "${PID_FILE}" ]]; then
  echo "Stopping stand..."
  while read -r pid; do
    if kill -0 "${pid}" 2>/dev/null; then
      kill "${pid}" 2>/dev/null || true
      echo "  Stopped PID ${pid}"
    fi
  done < "${PID_FILE}"
  rm -f "${PID_FILE}"
  echo "Done."
else
  echo "No .stand.pids found. Stand may not be running."
fi
