from __future__ import annotations

import shlex
import subprocess
import tempfile
from pathlib import Path


class PiperTts:
    def __init__(self, piper_bin: str, model_path: str, alsa_play_cmd: str = "aplay -q"):
        self.piper_bin = piper_bin
        self.model_path = model_path
        self.alsa_play_cmd = alsa_play_cmd

    def speak(self, text: str) -> None:
        if not text.strip():
            return
        if not Path(self.piper_bin).exists():
            raise FileNotFoundError(f"Piper binary not found: {self.piper_bin}")
        if not Path(self.model_path).exists():
            raise FileNotFoundError(f"Piper model not found: {self.model_path}")

        with tempfile.NamedTemporaryFile(suffix=".wav") as out_wav:
            piper_cmd = [
                self.piper_bin,
                "--model",
                self.model_path,
                "--output_file",
                out_wav.name,
            ]
            synth = subprocess.run(
                piper_cmd,
                input=text,
                text=True,
                capture_output=True,
                check=False,
            )
            if synth.returncode != 0:
                raise RuntimeError(synth.stderr.strip() or "Piper synthesis failed")

            play_cmd = shlex.split(self.alsa_play_cmd) + [out_wav.name]
            play = subprocess.run(play_cmd, capture_output=True, text=True, check=False)
            if play.returncode != 0:
                raise RuntimeError(play.stderr.strip() or "ALSA playback failed")
