#!/usr/bin/env python3
"""
Тест камеры и Hailo (Зрение).
Захватывает поток с /dev/video0, прогоняет через yolov8n.hef и выводит FPS и температуру CPU.
Цель: PCIe Gen 3, камера, HailoRT, RPi 5 не перегревается (>75°C).
"""
from __future__ import annotations

import os
import sys
import time

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

try:
    import cv2
    import numpy as np
except ImportError as e:
    print(f"ОШИБКА: Требуются opencv-python, numpy: {e}")
    sys.exit(1)

HEF_PATH = os.environ.get("HAILO_HEF_PATH", "/home/antony/models/yolov8n.hef")
CAMERA_DEVICE = os.environ.get("CAMERA_DEVICE", "/dev/video0")
CAMERA_WIDTH = int(os.environ.get("CAMERA_WIDTH", "640"))
CAMERA_HEIGHT = int(os.environ.get("CAMERA_HEIGHT", "480"))
RUN_SECONDS = 5
MAX_CPU_TEMP_C = 75.0


def get_cpu_temp() -> float:
    """Температура CPU (RPi: /sys/class/thermal/thermal_zone0/temp)."""
    for path in ["/sys/class/thermal/thermal_zone0/temp", "/sys/class/hwmon/hwmon0/temp1_input"]:
        if os.path.exists(path):
            try:
                with open(path) as f:
                    return float(f.read().strip()) / 1000.0
            except (ValueError, OSError):
                pass
    return 0.0


def run_test() -> tuple[float, float]:
    """Захват камеры + инференс Hailo, возвращает (fps, cpu_temp)."""
    from src.vision.camera import CameraSource
    from src.vision.hailo_detector import HailoDetector

    hef_exists = os.path.exists(HEF_PATH)
    detector = HailoDetector(hef_path=HEF_PATH, confidence=0.35)
    detector.initialize(mock=not hef_exists)

    cam = CameraSource(
        device=CAMERA_DEVICE,
        width=CAMERA_WIDTH,
        height=CAMERA_HEIGHT,
        fps=15,
    )
    cam.open()

    frame_count = 0
    start = time.monotonic()
    temp_samples: list[float] = []

    try:
        while time.monotonic() - start < RUN_SECONDS:
            temp_samples.append(get_cpu_temp())
            frame = cam.read()
            if frame is None:
                time.sleep(0.01)
                continue
            _ = detector.detect(frame)
            frame_count += 1
    finally:
        cam.close()

    elapsed = time.monotonic() - start
    fps = frame_count / elapsed if elapsed > 0 else 0
    avg_temp = sum(temp_samples) / len(temp_samples) if temp_samples else 0
    return fps, avg_temp


def main() -> int:
    print("=" * 60)
    print("ТЕСТ: Камера + Hailo (yolov8n.hef)")
    print("=" * 60)

    print(f"\nHEF: {HEF_PATH}")
    print(f"Камера: {CAMERA_DEVICE} ({CAMERA_WIDTH}x{CAMERA_HEIGHT})")
    print(f"Длительность: {RUN_SECONDS} сек")
    print(f"Критерий перегрева: < {MAX_CPU_TEMP_C}°C")
    print()

    try:
        fps, cpu_temp = run_test()
    except Exception as e:
        print(f"FAIL: {e}")
        return 1

    print(f"\nРезультат: FPS = {fps:.1f}, CPU temp = {cpu_temp:.1f}°C")

    passed = True
    if fps < 1:
        print(f"FAIL: FPS {fps:.1f} — камера не отдаёт кадры")
        passed = False
    else:
        print(f"OK: FPS {fps:.1f}")

    if cpu_temp > MAX_CPU_TEMP_C and cpu_temp > 0:
        print(f"WARN: Перегрев {cpu_temp:.1f}°C > {MAX_CPU_TEMP_C}°C")
        passed = False
    else:
        print(f"OK: Температура {cpu_temp:.1f}°C")

    print("\n" + "=" * 60)
    print("ТЕСТ ПРОЙДЕН" if passed else "ТЕСТ НЕ ПРОЙДЕН")
    print("=" * 60)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
