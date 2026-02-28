from __future__ import annotations

import logging

import numpy as np

LOG = logging.getLogger(__name__)


class WakeWordDetector:
    def __init__(self, threshold: float = 0.45):
        self.threshold = threshold
        self._model = None
        self._last_score = 0.0

    def initialize(self) -> None:
        try:
            from openwakeword.model import Model  # type: ignore
        except ImportError as exc:
            raise RuntimeError("openwakeword is not installed") from exc

        self._model = Model()
        LOG.info("WakeWord initialized")

    def is_triggered(self, pcm16: np.ndarray) -> bool:
        if self._model is None:
            raise RuntimeError("WakeWord model is not initialized")
        scores = self._model.predict(pcm16)
        if not scores:
            return False
        self._last_score = float(max(scores.values()))
        return self._last_score >= self.threshold

    @property
    def last_score(self) -> float:
        return self._last_score
