#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

if [[ -d ".venv" ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export PYTHONPATH="${ROOT_DIR}:${PYTHONPATH:-}"
PORT="${MODELS_SERVICE_PORT:-8765}"
echo "Models upload service: http://0.0.0.0:${PORT}"
exec uvicorn src.models_service.main:app --host 0.0.0.0 --port "${PORT}"
