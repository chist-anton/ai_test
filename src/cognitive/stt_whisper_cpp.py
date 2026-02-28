from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np


class WhisperCppStt:
    def __init__(self, whisper_bin: str, model_path: str, sample_rate: int = 16000):
        self.whisper_bin = whisper_bin
        self.model_path = model_path
        self.sample_rate = sample_rate

    def transcribe(self, pcm16: np.ndarray) -> str:
        if pcm16.size == 0:
            return ""
        if not Path(self.whisper_bin).exists():
            raise FileNotFoundError(f"whisper-cli not found: {self.whisper_bin}")
        if not Path(self.model_path).exists():
            raise FileNotFoundError(f"Whisper model not found: {self.model_path}")

        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            self._write_wav(tmp.name, pcm16)
            cmd = [
                self.whisper_bin,
                "-m",
                self.model_path,
                "-f",
                tmp.name,
                "-l",
                "en",
                "--no-timestamps",
                "--print-special",
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if proc.returncode != 0:
                raise RuntimeError(proc.stderr.strip() or proc.stdout.strip())
            return self._cleanup_text(proc.stdout)

    def _write_wav(self, path: str, pcm16: np.ndarray) -> None:
        with wave.open(path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(pcm16.tobytes())

    @staticmethod
    def _cleanup_text(raw: str) -> str:
        lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
        # Keep only non-meta lines.
        content = [ln for ln in lines if not ln.startswith("[") and not ln.startswith("whisper_")]
        text = " ".join(content).strip()
        return " ".join(text.split())
