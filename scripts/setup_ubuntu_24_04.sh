#!/usr/bin/env bash
set -euo pipefail

CONFIG_FILE="/boot/firmware/config.txt"

echo "[1/5] Installing base packages"
sudo apt update
sudo apt install -y \
  python3-venv python3-pip \
  v4l-utils alsa-utils \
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

echo "[4/5] Camera check"
echo "Run after reboot:"
echo "  v4l2-ctl --list-devices"
echo "  ls -l /dev/video0"

echo "[5/5] Audio check"
echo "  arecord -d 3 -f cd test.wav"
echo "  aplay test.wav"

echo "Setup script completed. Reboot is required for config.txt changes."
