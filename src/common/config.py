from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field


class VisionConfig(BaseModel):
    mock: bool = False
    camera_device: str = "/dev/video0"
    camera_width: int = 1280
    camera_height: int = 720
    camera_fps: int = 15
    publish_hz: int = 1
    hailo_hef_path: str = "/home/antony/models/yolov8n.hef"
    confidence: float = 0.35


class AudioConfig(BaseModel):
    sample_rate: int = 16000
    channels: int = 1
    block_ms: int = 30
    device_index: int | None = None
    wakeword_threshold: float = 0.45
    vad_silence_sec: float = 0.9


class SttConfig(BaseModel):
    whisper_bin: str = "/home/antony/whisper.cpp/build/bin/whisper-cli"
    whisper_model: str = "/home/antony/models/ggml-tiny.en.bin"


class LlmConfig(BaseModel):
    model_path: str = "/home/antony/models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf"
    ctx_size: int = 2048
    max_tokens: int = 96
    threads: int = 4
    temperature: float = 0.4


class TtsConfig(BaseModel):
    piper_bin: str = "/usr/local/bin/piper"
    piper_model: str = "/home/antony/models/en_US-lessac-medium.onnx"
    alsa_play_cmd: str = "aplay -q"


class AppConfig(BaseModel):
    log_level: str = "INFO"
    zmq_endpoint: str = "tcp://127.0.0.1:5555"
    cognitive_mock: bool = False
    vision: VisionConfig = Field(default_factory=VisionConfig)
    audio: AudioConfig = Field(default_factory=AudioConfig)
    stt: SttConfig = Field(default_factory=SttConfig)
    llm: LlmConfig = Field(default_factory=LlmConfig)
    tts: TtsConfig = Field(default_factory=TtsConfig)


def load_config() -> AppConfig:
    env_path = Path(".env")
    if env_path.exists():
        load_dotenv(env_path)

    return AppConfig(
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        zmq_endpoint=os.getenv("ZMQ_ENDPOINT", "tcp://127.0.0.1:5555"),
        cognitive_mock=os.getenv("COGNITIVE_MOCK", "0").lower() in ("1", "true", "yes"),
        vision=VisionConfig(
            mock=os.getenv("VISION_MOCK", "0").lower() in ("1", "true", "yes"),
            camera_device=os.getenv("CAMERA_DEVICE", "/dev/video0"),
            camera_width=int(os.getenv("CAMERA_WIDTH", "1280")),
            camera_height=int(os.getenv("CAMERA_HEIGHT", "720")),
            camera_fps=int(os.getenv("CAMERA_FPS", "15")),
            publish_hz=int(os.getenv("VISION_PUBLISH_HZ", "1")),
            hailo_hef_path=os.getenv("HAILO_HEF_PATH", "/home/antony/models/yolov8n.hef"),
            confidence=float(os.getenv("VISION_CONFIDENCE", "0.35")),
        ),
        audio=AudioConfig(
            sample_rate=int(os.getenv("AUDIO_SAMPLE_RATE", "16000")),
            channels=int(os.getenv("AUDIO_CHANNELS", "1")),
            block_ms=int(os.getenv("AUDIO_BLOCK_MS", "30")),
            device_index=(
                int(os.getenv("AUDIO_DEVICE_INDEX")) if os.getenv("AUDIO_DEVICE_INDEX") else None
            ),
            wakeword_threshold=float(os.getenv("WAKEWORD_THRESHOLD", "0.45")),
            vad_silence_sec=float(os.getenv("VAD_SILENCE_SEC", "0.9")),
        ),
        stt=SttConfig(
            whisper_bin=os.getenv("WHISPER_BIN", "/home/antony/whisper.cpp/build/bin/whisper-cli"),
            whisper_model=os.getenv("WHISPER_MODEL", "/home/antony/models/ggml-tiny.en.bin"),
        ),
        llm=LlmConfig(
            model_path=os.getenv("LLM_MODEL_PATH", "/home/antony/models/model.gguf"),
            ctx_size=int(os.getenv("LLM_CTX_SIZE", "2048")),
            max_tokens=int(os.getenv("LLM_MAX_TOKENS", "96")),
            threads=int(os.getenv("LLM_THREADS", "4")),
            temperature=float(os.getenv("LLM_TEMP", "0.4")),
        ),
        tts=TtsConfig(
            piper_bin=os.getenv("PIPER_BIN", "/usr/local/bin/piper"),
            piper_model=os.getenv("PIPER_MODEL", "/home/antony/models/voice.onnx"),
            alsa_play_cmd=os.getenv("ALSA_PLAY_CMD", "aplay -q"),
        ),
    )
