#!/usr/bin/env bash
#
# Install runtime dependencies so tests can reach hardware checks.
# Run from project root. Uses sudo for system packages.
#
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"

echo "[1/4] System packages (PortAudio for sounddevice)"
if command -v apt-get &>/dev/null; then
  sudo apt-get update
  sudo apt-get install -y libportaudio2
  echo "OK: libportaudio2"
else
  echo "WARN: apt-get not found. Install libportaudio2 manually."
  echo "  Debian/Ubuntu: sudo apt install libportaudio2"
  echo "  Fedora: sudo dnf install portaudio"
fi

echo ""
echo "[2/4] Picamera2 (камера OV5647 на RPi)"
if command -v apt-get &>/dev/null; then
  sudo apt-get install -y python3-picamera2 2>/dev/null || echo "  WARN: python3-picamera2 не установлен. На RPi: sudo apt install python3-picamera2"
else
  echo "  Установите python3-picamera2 для работы камеры"
fi

echo ""
echo "[3/4] Python venv"
if [[ ! -d ".venv" ]]; then
  python3 -m venv .venv
  echo "OK: created .venv"
else
  echo "OK: .venv exists"
fi
source .venv/bin/activate

echo ""
echo "[4/4] Python packages (including llama-cpp-python)"
pip install -r requirements.txt
echo "OK: pip install"

echo ""
echo "Done. Run: bash scripts/run_tests.sh"
