from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import numpy as np

LOG = logging.getLogger(__name__)


class HailoDetector:
    """
    Thin adapter for Hailo Python runtime.
    Keep this class focused on model I/O so swapping TAPPAS pipelines stays easy.
    """

    def __init__(self, hef_path: str, confidence: float = 0.35) -> None:
        self.hef_path = hef_path
        self.confidence = confidence
        self._runtime: Any | None = None

    def initialize(self, mock: bool = False) -> None:
        if mock or not Path(self.hef_path).exists():
            self._runtime = "mock"
            LOG.info("Hailo detector in MOCK mode (no HEF/HailoRT)")
            return

        try:
            import hailo_platform  # type: ignore
        except ImportError:
            self._runtime = "mock"
            LOG.warning(
                "hailo_platform not available, using MOCK. Install HailoRT for real inference."
            )
            return

        self._runtime = hailo_platform
        LOG.info("Hailo runtime initialized with HEF: %s", self.hef_path)

    def detect(self, frame: np.ndarray) -> list[dict[str, Any]]:
        if self._runtime is None:
            raise RuntimeError("Detector is not initialized")

        if self._runtime == "mock":
            return [{"label": "person", "score": 0.9}]

        _ = frame
        return []

    @staticmethod
    def extract_labels(detections: list[dict[str, Any]]) -> list[str]:
        labels: set[str] = set()
        for det in detections:
            label = det.get("label")
            score = float(det.get("score", 0.0))
            if label and score > 0:
                labels.add(str(label))
        return sorted(labels)
