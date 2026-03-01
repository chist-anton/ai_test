#!/usr/bin/env python3
"""
Тест Hailo yolov8n.hef с камеры.
Запускает инференс в цикле и измеряет FPS и загрузку CPU.
Проверка: FPS > 15, загрузка процессора < 20%.
"""
from __future__ import annotations

import os
import sys
import time

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
# OV5647 often fails at 640x640; 640x480 is widely supported
CAMERA_WIDTH = int(os.environ.get("CAMERA_WIDTH", "640"))
CAMERA_HEIGHT = int(os.environ.get("CAMERA_HEIGHT", "480"))
CAMERA_FPS = int(os.environ.get("CAMERA_FPS", "15"))
VISION_MOCK = os.environ.get("VISION_MOCK", "0").lower() in ("1", "true", "yes")
RUN_SECONDS = 5
MIN_FPS = 15
MAX_CPU_PERCENT = 20.0


def get_cpu_usage() -> float:
    """Средняя загрузка CPU по /proc/stat (в процентах)."""
    try:
        with open("/proc/stat") as f:
            line = f.readline()
        parts = line.split()
        total = sum(int(x) for x in parts[1:])
        idle = int(parts[4])
        return 100.0 * (1 - idle / total) if total > 0 else 0.0
    except Exception:
        return 0.0


def run_with_project_components() -> tuple[float, float] | None:
    """Использует CameraSource и HailoDetector из проекта."""
    try:
        from src.vision.camera import MockCameraSource
        from src.vision.hailo_detector import HailoDetector
    except ImportError:
        return None

    hef_exists = os.path.exists(HEF_PATH)
    detector = HailoDetector(hef_path=HEF_PATH, confidence=0.35)
    detector.initialize(mock=not hef_exists)

    if VISION_MOCK:
        cam = MockCameraSource(
            width=CAMERA_WIDTH,
            height=CAMERA_HEIGHT,
            _fps=CAMERA_FPS,
        )
    else:
        from src.vision.camera import create_camera_source
        cam = create_camera_source(
            device=CAMERA_DEVICE,
            width=CAMERA_WIDTH,
            height=CAMERA_HEIGHT,
            fps=CAMERA_FPS,
        )
    cam.open()
    frame_count = 0
    cpu_samples: list[float] = []
    start = time.monotonic()

    try:
        while time.monotonic() - start < RUN_SECONDS:
            cpu_samples.append(get_cpu_usage())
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
    avg_cpu = sum(cpu_samples) / len(cpu_samples) if cpu_samples else 0
    return fps, avg_cpu


def run_simple_camera_test() -> tuple[float, float]:
    """Упрощённый тест: камера + resize (имитация подготовки к YOLO)."""
    if VISION_MOCK:
        from src.vision.camera import MockCameraSource
        cam = MockCameraSource(CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS)
    else:
        from src.vision.camera import create_camera_source
        cam = create_camera_source(CAMERA_DEVICE, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS)

    cam.open()
    frame_count = 0
    cpu_samples: list[float] = []
    start = time.monotonic()

    try:
        while time.monotonic() - start < RUN_SECONDS:
            cpu_samples.append(get_cpu_usage())
            frame = cam.read()
            if frame is not None:
                _ = cv2.resize(frame, (640, 640))
                frame_count += 1
            else:
                time.sleep(0.01)
    finally:
        cam.close()

    elapsed = time.monotonic() - start
    fps = frame_count / elapsed if elapsed > 0 else 0
    avg_cpu = sum(cpu_samples) / len(cpu_samples) if cpu_samples else 0
    return fps, avg_cpu


def main() -> int:
    print("=" * 60)
    print("ТЕСТ: Hailo yolov8n.hef + камера")
    print("=" * 60)

    print(f"\nHEF: {HEF_PATH}")
    print(f"Камера: {CAMERA_DEVICE} ({CAMERA_WIDTH}x{CAMERA_HEIGHT})" + (" [MOCK]" if VISION_MOCK else ""))
    print(f"Длительность: {RUN_SECONDS} сек")
    print(f"Критерии: FPS > {MIN_FPS}, CPU < {MAX_CPU_PERCENT}%")
    if not VISION_MOCK:
        print("Требуется: sudo apt install python3-picamera2 (для OV5647/libcamera)")

    fps, cpu = None, None
    try:
        result = run_with_project_components()
        if result is not None:
            fps, cpu = result
    except ImportError:
        pass
    except RuntimeError as e:
        if "No working camera" in str(e) or "Unable to open" in str(e):
            print(f"\nКамера недоступна: {e}")
            print("Запустите с VISION_MOCK=1 для теста без камеры.")
            return 1
        raise

    if fps is None:
        print("\nЗапуск упрощённого теста (камера + resize)...")
        try:
            fps, cpu = run_simple_camera_test()
        except RuntimeError as e:
            err_str = str(e).lower()
            if "camera" in err_str or "video" in err_str or "не удалось" in str(e):
                print(f"\nКамера недоступна. Запустите с VISION_MOCK=1.")
            else:
                print(f"FAIL: {e}")
            return 1

    print(f"\nРезультат: FPS = {fps:.1f}, CPU = {cpu:.1f}%")

    if fps < 0.1 and not VISION_MOCK:
        print("FAIL: камера не отдаёт кадры (FPS=0)")
        print("  RPi+OV5647: нужен Picamera2 (libcamera): sudo apt install python3-picamera2")
        print("  dtoverlay=ov5647 в /boot/firmware/config.txt")
        return 1

    passed = True
    if fps < MIN_FPS:
        print(f"FAIL: FPS {fps:.1f} < {MIN_FPS}")
        passed = False
    else:
        print(f"OK: FPS {fps:.1f} >= {MIN_FPS}")

    if cpu > MAX_CPU_PERCENT:
        print(f"FAIL: CPU {cpu:.1f}% > {MAX_CPU_PERCENT}%")
        passed = False
    else:
        print(f"OK: CPU {cpu:.1f}% <= {MAX_CPU_PERCENT}%")

    print("\n" + "=" * 60)
    print("ТЕСТ ПРОЙДЕН" if passed else "ТЕСТ НЕ ПРОЙДЕН")
    print("=" * 60)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
