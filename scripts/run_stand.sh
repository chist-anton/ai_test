#!/usr/bin/env bash
#
# Запуск стенда: Vision Node + Cognitive Node.
# Реальное железо, модели из models_config.json.
#
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
PID_FILE="${ROOT_DIR}/.stand.pids"
LOG_DIR="${ROOT_DIR}/logs"

mkdir -p "${LOG_DIR}"

if [[ -d ".venv" ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export PYTHONPATH="${ROOT_DIR}:${PYTHONPATH:-}"

# Загрузить конфиг стенда
if [[ -f ".env.stand" ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env.stand
  set +a
  echo "Loaded .env.stand"
elif [[ -f ".env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
  echo "Loaded .env"
fi

# Переопределить mock-режимы для стенда
export VISION_MOCK="${VISION_MOCK:-0}"
export COGNITIVE_MOCK="${COGNITIVE_MOCK:-0}"

echo "=========================================="
echo "  Offline AI Companion — Стенд"
echo "=========================================="
echo "Vision:  mock=${VISION_MOCK}"
echo "Cognitive: mock=${COGNITIVE_MOCK}"
echo "ZMQ: ${ZMQ_ENDPOINT:-tcp://127.0.0.1:5555}"
echo ""

# Запуск Vision Node
echo "Starting Vision Node..."
python -m src.vision.main >> "${LOG_DIR}/vision.log" 2>&1 &
VISION_PID=$!
echo "${VISION_PID}" > "${PID_FILE}"
sleep 2
if kill -0 "${VISION_PID}" 2>/dev/null; then
  echo "  Vision PID: ${VISION_PID}"
else
  echo "  FAIL: Vision node exited. Check logs/vision.log"
  exit 1
fi

# Запуск Cognitive Node
echo "Starting Cognitive Node..."
python -m src.cognitive.main >> "${LOG_DIR}/cognitive.log" 2>&1 &
COGNITIVE_PID=$!
echo "${COGNITIVE_PID}" >> "${PID_FILE}"
sleep 2
if kill -0 "${COGNITIVE_PID}" 2>/dev/null; then
  echo "  Cognitive PID: ${COGNITIVE_PID}"
else
  echo "  FAIL: Cognitive node exited. Check logs/cognitive.log"
  kill "${VISION_PID}" 2>/dev/null || true
  exit 1
fi

echo ""
echo "=========================================="
echo "  Стенд запущен"
echo "=========================================="
echo ""
echo "Логи:"
echo "  tail -f logs/vision.log"
echo "  tail -f logs/cognitive.log"
echo ""
echo "Тесты (в отдельном терминале):"
echo "  cd $(pwd)"
echo "  bash scripts/run_tests.sh"
echo ""
echo "Остановить:"
echo "  bash scripts/stop_stand.sh"
echo "=========================================="
