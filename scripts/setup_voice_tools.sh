#!/usr/bin/env bash
#
# Установка whisper.cpp и Piper для STT/TTS.
# Опционально — если их ещё нет.
#
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

echo "[1/2] Whisper (whisper.cpp)"
if command -v whisper-cli &>/dev/null; then
  echo "  OK: whisper-cli найден в PATH"
elif [[ -x "${HOME}/whisper.cpp/build/bin/whisper-cli" ]]; then
  echo "  OK: ${HOME}/whisper.cpp/build/bin/whisper-cli"
else
  echo "  Сборка whisper.cpp..."
  if [[ ! -d "${HOME}/whisper.cpp" ]]; then
    git clone https://github.com/ggerganov/whisper.cpp.git "${HOME}/whisper.cpp"
  fi
  cd "${HOME}/whisper.cpp"
  cmake -B build -DBUILD_SHARED_LIBS=OFF
  cmake --build build --config Release
  echo "  OK: ${HOME}/whisper.cpp/build/bin/whisper-cli"
  cd "${ROOT_DIR}"
fi

echo ""
echo "[2/2] Piper (TTS)"
if command -v piper &>/dev/null; then
  echo "  OK: piper найден в PATH"
else
  echo "  Варианты установки Piper:"
  echo "    Snap:   sudo snap install piper-tts --edge"
  echo "    Или:   https://github.com/rhasspy/piper/releases"
  echo "  После установки укажите PIPER_BIN в .env или .env.stand"
fi

echo ""
echo "Готово. Проверка:"
echo "  WHISPER_BIN: \${WHISPER_BIN:-${HOME}/whisper.cpp/build/bin/whisper-cli}"
echo "  PIPER_BIN:   \${PIPER_BIN:-/usr/local/bin/piper или \$(which piper)}"
