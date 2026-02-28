from __future__ import annotations

import time

import numpy as np
import webrtcvad


class SileroVadBuffer:
    """
    API-compatible placeholder for phrase capture stage.
    Uses webrtcvad for low-latency speech end detection in MVP.
    """

    def __init__(self, sample_rate: int, silence_sec: float = 0.9, aggressiveness: int = 2):
        self.sample_rate = sample_rate
        self.silence_sec = silence_sec
        self.vad = webrtcvad.Vad(aggressiveness)
        self.frame_ms = 30
        self.frame_bytes = int((sample_rate * self.frame_ms / 1000) * 2)
        self._silero = self._try_load_silero()

    def _try_load_silero(self):
        try:
            from silero_vad import load_silero_vad  # type: ignore

            return load_silero_vad()
        except Exception:
            return None

    def collect_phrase(self, chunk_iter) -> np.ndarray:
        """
        Read int16 chunks until trailing silence reaches silence_sec.
        chunk_iter must yield np.ndarray(int16).
        """
        speech_started = False
        last_speech_ts = time.monotonic()
        collected: list[np.ndarray] = []

        for pcm16 in chunk_iter:
            if pcm16.size == 0:
                continue

            # Normalize frame size for VAD (30ms exact).
            chunk = pcm16
            frame_size = int(self.sample_rate * self.frame_ms / 1000)
            if len(chunk) < frame_size:
                chunk = np.pad(chunk, (0, frame_size - len(chunk)))
            elif len(chunk) > frame_size:
                chunk = chunk[:frame_size]

            is_speech = self._is_speech(chunk)
            if is_speech:
                speech_started = True
                last_speech_ts = time.monotonic()
                collected.append(pcm16.copy())
                continue

            if speech_started:
                collected.append(pcm16.copy())
                if time.monotonic() - last_speech_ts >= self.silence_sec:
                    break

        if not collected:
            return np.array([], dtype=np.int16)
        return np.concatenate(collected).astype(np.int16)

    def _is_speech(self, chunk: np.ndarray) -> bool:
        if self._silero is not None:
            # Silero integration point; fall back to webrtcvad for deterministic real-time behavior.
            pass
        return self.vad.is_speech(chunk.tobytes(), self.sample_rate)
