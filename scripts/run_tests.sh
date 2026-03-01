#!/usr/bin/env bash
#
# Run all tests sequentially.
# Exit code: 0 if all pass, 1 if any fail.
# Использует модели из models_config.json.
#
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

if [[ -d ".venv" ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

export PYTHONPATH="${ROOT_DIR}:${PYTHONPATH:-}"

# Пути к моделям из models_config.json (для тестов)
if [[ -f "${ROOT_DIR}/models_config.json" ]]; then
  while IFS='=' read -r k v; do
    [[ -n "${k}" && -n "${v}" ]] && export "${k}=${v}"
  done < <(python3 -c "
import json,sys
d=json.load(open(sys.argv[1]))
m={'vision_hef':'HAILO_HEF_PATH','stt_whisper':'WHISPER_MODEL','llm_gguf':'LLM_MODEL_PATH'}
for k,env in m.items():
    if d.get(k): print(env+'='+d[k])
" "${ROOT_DIR}/models_config.json" 2>/dev/null || true)
fi

FAILED=0

run_one() {
  local name="$1"
  local cmd="$2"
  echo ""
  echo "========== ${name} =========="
  if eval "${cmd}"; then
    echo "PASS: ${name}"
  else
    echo "FAIL: ${name}"
    FAILED=1
  fi
}

run_one "test_mic_speaker"      "python3 tests/test_mic_speaker.py"
run_one "test_hailo_fps"        "python3 tests/test_hailo_fps.py"
run_one "test_llm_speed"        "python3 tests/test_llm_speed.py"

echo ""
echo "========================================"
if [[ ${FAILED} -eq 0 ]]; then
  echo "All tests passed"
  exit 0
else
  echo "Some tests failed"
  exit 1
fi
