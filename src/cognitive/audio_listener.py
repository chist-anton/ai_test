from __future__ import annotations

import queue
import time
from dataclasses import dataclass

import numpy as np

try:
    import sounddevice as sd  # type: ignore
except (OSError, ImportError):
    sd = None  # type: ignore


@dataclass
class AudioChunk:
    pcm16: np.ndarray
    sample_rate: int


class AudioListener:
    def __init__(self, sample_rate: int, channels: int, block_ms: int, device_index: int | None):
        self.sample_rate = sample_rate
        self.channels = channels
        self.block_ms = block_ms
        self.device_index = device_index
        self.blocksize = int((sample_rate * block_ms) / 1000)
        self._q: queue.Queue[AudioChunk] = queue.Queue(maxsize=256)
        self._stream: sd.InputStream | None = None

    def start(self) -> None:
        if sd is None:
            raise OSError("PortAudio library not found. Install libportaudio2 or use COGNITIVE_MOCK=1.")

        def _callback(indata, frames, time_info, status):  # noqa: ANN001
            _ = frames, time_info, status
            pcm_float = indata[:, 0].astype(np.float32)
            pcm16 = np.clip(pcm_float * 32767.0, -32768, 32767).astype(np.int16)
            try:
                self._q.put_nowait(AudioChunk(pcm16=pcm16, sample_rate=self.sample_rate))
            except queue.Full:
                # Drop oldest in overload to keep real-time behavior.
                _ = self._q.get_nowait()
                self._q.put_nowait(AudioChunk(pcm16=pcm16, sample_rate=self.sample_rate))

        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="float32",
            blocksize=self.blocksize,
            device=self.device_index,
            callback=_callback,
        )
        self._stream.start()

    def read(self, timeout: float = 0.5) -> AudioChunk | None:
        try:
            return self._q.get(timeout=timeout)
        except queue.Empty:
            return None

    def stop(self) -> None:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None


class MockAudioListener:
    """Yields silent chunks; wake word never triggers. Use with --demo to simulate one response."""

    def __init__(self, sample_rate: int, _channels: int, _block_ms: int, _device_index) -> None:
        self.sample_rate = sample_rate
        self.blocksize = int((sample_rate * 30) / 1000)
        self._count = 0

    def start(self) -> None:
        pass

    def read(self, timeout: float = 0.5) -> AudioChunk | None:
        import time as _t
        _t.sleep(0.05)
        self._count += 1
        chunk = np.zeros(self.blocksize, dtype=np.int16)
        return AudioChunk(pcm16=chunk, sample_rate=self.sample_rate)

    def stop(self) -> None:
        pass
