#!/usr/bin/env bash
set -euo pipefail

CONFIG_FILE="/boot/firmware/config.txt"

echo "[1/5] Installing base packages"
sudo apt update
sudo apt install -y \
  python3-venv python3-pip \
  v4l-utils alsa-utils \
  libportaudio2 \
  build-essential cmake pkg-config git curl

echo "[2/5] Ensuring PCIe Gen3 and OV5647 overlays in ${CONFIG_FILE}"
if ! sudo grep -q '^dtparam=pciex1_gen=3$' "${CONFIG_FILE}"; then
  echo 'dtparam=pciex1_gen=3' | sudo tee -a "${CONFIG_FILE}" >/dev/null
fi
if ! sudo grep -q '^dtoverlay=ov5647$' "${CONFIG_FILE}"; then
  echo 'dtoverlay=ov5647' | sudo tee -a "${CONFIG_FILE}" >/dev/null
fi

echo "[3/5] HailoRT note"
echo "Install HailoRT PCIe driver and userspace package from official Hailo repo for Ubuntu 24.04."
echo "Then validate with: hailortcli run"

echo "[4/5] Camera (OV5647 на RPi) — Picamera2 обязателен для libcamera"
sudo apt install -y python3-picamera2 2>/dev/null || echo "  python3-picamera2: установите вручную (RPi OS: apt, Ubuntu: возможно из репо Raspberry Pi)"
echo "Проверка: python3 -c 'from picamera2 import Picamera2; p=Picamera2(); p.start(); print(\"OK\", p.capture_array().shape)'"

echo "[5/5] Audio check (requires libportaudio2 for sounddevice)"
echo "  arecord -d 3 -f cd test.wav"
echo "  aplay test.wav"
echo "  python -m tests.test_mic_speaker  # full audio test"

echo "Setup script completed. Reboot is required for config.txt changes."
