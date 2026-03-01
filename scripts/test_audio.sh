#!/usr/bin/env bash
# Тест микрофона и динамика (ALSA).
# Запускает tests/test_mic_speaker.py с PYTHONPATH.
# Для устройства hw:1,0 (CM108): AUDIO_DEVICE_INDEX=1
#
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
[[ -d ".venv" ]] && source .venv/bin/activate
export PYTHONPATH="${ROOT_DIR}:${PYTHONPATH:-}"
exec python3 tests/test_mic_speaker.py "$@"
