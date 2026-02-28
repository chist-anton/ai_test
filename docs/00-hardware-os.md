# Day 1 - Hardware and OS Bring-up

## Goal

Bring Raspberry Pi 5 peripherals to stable baseline:

- Hailo-8L via PCIe Gen3.
- OV5647 camera on CSI as `/dev/video0`.
- USB audio CM108 as default capture/playback.

## Steps completed

1. Config overlays in `/boot/firmware/config.txt`:
   - `dtparam=pciex1_gen=3`
   - `dtoverlay=ov5647`
2. Installed base tools:
   - `v4l-utils`, `alsa-utils`, build tools.
3. Added setup helper:
   - `scripts/setup_ubuntu_24_04.sh`

## Validation commands

### PCIe + HailoRT

- `hailortcli run`
- `lspci | grep -i hailo`

Expected: Hailo PCIe device visible and `hailortcli` returns success.

### Camera

- `v4l2-ctl --list-devices`
- `ls -l /dev/video0`
- `v4l2-ctl -d /dev/video0 --all`

Expected: OV5647 mapped to `/dev/video0`.

### Audio (CM108)

- `arecord -l`
- `aplay -l`
- `arecord -d 3 -f cd test.wav`
- `aplay test.wav`

Expected: clean record/playback without XRUN spam.

## Known risks

- Kernel/package mismatch can break HailoRT driver.
- Wrong ALSA default card leads to silent TTS output.
- Camera overlay not loaded until reboot.

## Next steps

- Move to Vision Node and lock stable 10-15 FPS capture.
