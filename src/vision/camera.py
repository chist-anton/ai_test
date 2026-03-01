"""
Camera sources for vision pipeline.
- Picamera2CameraSource: libcamera on Raspberry Pi (OV5647, IMX219) — работает с RPi 5
- CameraSource: OpenCV V4L2 (legacy USB/legacy CSI)
- MockCameraSource: синтетические кадры для тестов
"""
from __future__ import annotations

import logging
import time

import cv2
import numpy as np

LOG = logging.getLogger(__name__)


def _create_picamera2_source(width: int, height: int, fps: int):
    """Picamera2 для Raspberry Pi с libcamera. Возвращает класс или None."""
    try:
        from picamera2 import Picamera2
    except ImportError:
        return None

    class Picamera2CameraSource:
        """Камера через libcamera (Picamera2). Работает с OV5647 на RPi 5."""

        def __init__(self, width: int, height: int, fps: int) -> None:
            self.width = width
            self.height = height
            self.fps = fps
            self._picam: Picamera2 | None = None

        def open(self) -> None:
            self._picam = Picamera2()
            config = self._picam.create_preview_configuration(
                main={"format": "XRGB8888", "size": (self.width, self.height)}
            )
            self._picam.configure(config)
            self._picam.set_controls({"FrameRate": float(self.fps)})
            self._picam.start()
            time.sleep(1.0)  # libcamera warmup
            LOG.info("Camera opened via Picamera2 (libcamera) %dx%d", self.width, self.height)

        def read(self):
            if self._picam is None:
                raise RuntimeError("Camera is not opened")
            arr = self._picam.capture_array()
            if arr is None or arr.size == 0:
                return None
            # XRGB8888 -> BGR for OpenCV
            return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGR)

        def close(self) -> None:
            if self._picam is not None:
                self._picam.stop()
                self._picam = None

    return Picamera2CameraSource


class MockCameraSource:
    """Синтетические кадры для демо без камеры."""

    def __init__(self, width: int, height: int, _fps: int) -> None:
        self.width = width
        self.height = height
        self._last = time.monotonic()

    def open(self) -> None:
        pass

    def read(self):
        now = time.monotonic()
        if now - self._last < 1.0 / 15:
            time.sleep(0.02)
        self._last = time.monotonic()
        return np.zeros((self.height, self.width, 3), dtype=np.uint8)

    def close(self) -> None:
        pass


class CameraSource:
    """OpenCV V4L2. Для USB-камер. На RPi с libcamera используйте Picamera2."""

    def __init__(
        self,
        device: str,
        width: int,
        height: int,
        fps: int,
    ) -> None:
        self.device = device
        self.width = width
        self.height = height
        self.fps = fps
        self.cap: cv2.VideoCapture | None = None

    def open(self) -> None:
        # Сначала без CAP_V4L2 — автовыбор бэкенда
        for backend in (cv2.CAP_ANY, cv2.CAP_V4L2):
            cap = cv2.VideoCapture(self.device, backend)
            if not cap.isOpened():
                cap.release()
                continue
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            cap.set(cv2.CAP_PROP_FPS, self.fps)
            # BUFFERSIZE=1 может ломать некоторые драйверы — не ставим
            for _ in range(10):
                ok, frame = cap.read()
                if ok and frame is not None and frame.size > 0:
                    self.cap = cap
                    self.width = frame.shape[1]
                    self.height = frame.shape[0]
                    LOG.info("Camera opened: %s %dx%d (backend=%s)", self.device, self.width, self.height, backend)
                    return
                time.sleep(0.05)
            cap.release()
        raise RuntimeError(f"Camera {self.device}: read() returns empty. On RPi use Picamera2: sudo apt install python3-picamera2")

    def read(self):
        if self.cap is None:
            raise RuntimeError("Camera is not opened")
        ok, frame = self.cap.read()
        if ok and frame is not None and frame.size > 0:
            return frame
        return None

    def close(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None


def create_camera_source(
    device: str,
    width: int,
    height: int,
    fps: int,
    *,
    prefer_picamera2: bool = True,
) -> MockCameraSource | CameraSource:
    """
    Создаёт источник кадров.
    prefer_picamera2=True: на RPi пробует Picamera2 (libcamera), иначе OpenCV.
    """
    if prefer_picamera2:
        PicamClass = _create_picamera2_source(width, height, fps)
        if PicamClass is not None:
            return PicamClass(width, height, fps)
    return CameraSource(device=device, width=width, height=height, fps=fps)
