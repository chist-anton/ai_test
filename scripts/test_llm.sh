#!/usr/bin/env bash
# Тест скорости LLM. Модель из models_config.json.
#
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
[[ -d ".venv" ]] && source .venv/bin/activate
export PYTHONPATH="${ROOT_DIR}:${PYTHONPATH:-}"
# Путь к модели из models_config.json
if [[ -f "${ROOT_DIR}/models_config.json" ]]; then
  path=$(python3 -c "
import json,sys
d=json.load(open(sys.argv[1]))
print(d.get('llm_gguf') or '')
" "${ROOT_DIR}/models_config.json" 2>/dev/null)
  [[ -n "${path}" && -f "${path}" ]] && export LLM_MODEL_PATH="${path}"
fi
exec python3 tests/test_llm_speed.py "$@"
