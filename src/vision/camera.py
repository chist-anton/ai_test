from __future__ import annotations

import time

import cv2
import numpy as np


class MockCameraSource:
    """Synthetic frame source for demo when camera/Hailo unavailable."""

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
    def __init__(self, device: str, width: int, height: int, fps: int) -> None:
        self.device = device
        self.width = width
        self.height = height
        self.fps = fps
        self.cap: cv2.VideoCapture | None = None

    def open(self) -> None:
        self.cap = cv2.VideoCapture(self.device, cv2.CAP_V4L2)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if not self.cap.isOpened():
            raise RuntimeError(f"Unable to open camera: {self.device}")

    def read(self):
        if self.cap is None:
            raise RuntimeError("Camera is not opened")
        ok, frame = self.cap.read()
        if not ok:
            return None
        return frame

    def close(self) -> None:
        if self.cap is not None:
            self.cap.release()
            self.cap = None
