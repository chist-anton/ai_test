from __future__ import annotations

import argparse
import logging
import signal
from collections.abc import Iterator

import numpy as np

from src.cognitive.audio_listener import AudioListener, MockAudioListener
from src.cognitive.vad_buffer import SileroVadBuffer
from src.cognitive.wakeword import WakeWordDetector
from src.common import load_config, make_sub, recv_latest_json


class MockStt:
    def transcribe(self, _pcm) -> str:
        return "What do you see?"


class MockLlm:
    def __init__(self) -> None:
        self._last_objects: list[str] = []

    def build_prompt(self, user_text: str, visible_objects: list[str]) -> str:
        self._last_objects = list(visible_objects)
        return f"User: {user_text} | Objects: {visible_objects}"

    def stream_sentences(self, prompt: str):
        _ = prompt
        objs = ", ".join(self._last_objects) if self._last_objects else "nothing"
        yield f"I see {objs}. [mock response]"


class MockTts:
    def speak(self, text: str) -> None:
        LOG.info("[MOCK TTS] Would say: %s", text)

LOG = logging.getLogger("cognitive-node")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cognitive node for offline AI companion")
    parser.add_argument("--topic", default="vision.state", help="Vision topic in ZMQ bus")
    parser.add_argument("--demo", action="store_true", help="Run one mock response then exit (for demo without mic)")
    return parser.parse_args()


def _chunk_iterator(listener: AudioListener) -> Iterator[np.ndarray]:
    while True:
        chunk = listener.read(timeout=1.0)
        if chunk is None:
            continue
        yield chunk.pcm16


def run() -> None:
    args = parse_args()
    cfg = load_config()
    logging.basicConfig(
        level=getattr(logging, cfg.log_level.upper(), logging.INFO),
        format="%(asctime)s %(name)s [%(levelname)s] %(message)s",
    )

    running = True

    def _stop(*_):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    use_mock_audio = cfg.cognitive_mock or args.demo
    if use_mock_audio:
        listener = MockAudioListener(
            sample_rate=cfg.audio.sample_rate,
            _channels=cfg.audio.channels,
            _block_ms=cfg.audio.block_ms,
            _device_index=cfg.audio.device_index,
        )
    else:
        listener = AudioListener(
            sample_rate=cfg.audio.sample_rate,
            channels=cfg.audio.channels,
            block_ms=cfg.audio.block_ms,
            device_index=cfg.audio.device_index,
        )
    wake = WakeWordDetector(threshold=cfg.audio.wakeword_threshold)
    vad = SileroVadBuffer(
        sample_rate=cfg.audio.sample_rate,
        silence_sec=cfg.audio.vad_silence_sec,
    )
    if cfg.cognitive_mock or args.demo:
        stt = MockStt()
        llm = MockLlm()
        tts = MockTts()
        LOG.info("Cognitive node in MOCK mode (no Whisper/LLM/Piper)")
    else:
        from src.cognitive.llm_llama_cpp import LlamaCppResponder
        from src.cognitive.stt_whisper_cpp import WhisperCppStt
        from src.cognitive.tts_piper import PiperTts
        stt = WhisperCppStt(
            whisper_bin=cfg.stt.whisper_bin,
            model_path=cfg.stt.whisper_model,
            sample_rate=cfg.audio.sample_rate,
        )
        llm = LlamaCppResponder(
            model_path=cfg.llm.model_path,
            ctx_size=cfg.llm.ctx_size,
            max_tokens=cfg.llm.max_tokens,
            threads=cfg.llm.threads,
            temperature=cfg.llm.temperature,
        )
        tts = PiperTts(
            piper_bin=cfg.tts.piper_bin,
            model_path=cfg.tts.piper_model,
            alsa_play_cmd=cfg.tts.alsa_play_cmd,
        )
    _, sub = make_sub(cfg.zmq_endpoint, args.topic)

    listener.start()
    wake.initialize()
    last_vision: dict | None = None
    LOG.info("Cognitive node started")

    def do_one_response() -> None:
        nonlocal last_vision
        last_vision = recv_latest_json(sub) or last_vision
        user_text = stt.transcribe(np.array([], dtype=np.int16)).strip()
        if not user_text:
            user_text = "What do you see?"
        visible_objects = list(last_vision.get("objects", [])) if isinstance(last_vision, dict) else []
        prompt = llm.build_prompt(user_text=user_text, visible_objects=visible_objects)
        LOG.info("User: %s | Objects: %s", user_text, visible_objects)
        for sentence in llm.stream_sentences(prompt):
            LOG.info("Assistant sentence: %s", sentence)
            tts.speak(sentence)

    if args.demo:
        import time as _t
        _t.sleep(2)
        do_one_response()
        LOG.info("Demo completed")
        running = False

    try:
        while running:
            last_vision = recv_latest_json(sub) or last_vision
            chunk = listener.read(timeout=0.5)
            if chunk is None:
                continue
            if not wake.is_triggered(chunk.pcm16):
                continue

            LOG.info("Wake word detected (score=%.3f)", wake.last_score)
            phrase_pcm = vad.collect_phrase(_chunk_iterator(listener))
            if phrase_pcm.size == 0:
                LOG.info("Empty phrase captured after wake word")
                continue

            user_text = stt.transcribe(phrase_pcm).strip()
            if not user_text:
                LOG.info("STT produced empty text")
                continue

            visible_objects = []
            if isinstance(last_vision, dict):
                visible_objects = list(last_vision.get("objects", []))

            prompt = llm.build_prompt(user_text=user_text, visible_objects=visible_objects)
            LOG.info("User: %s | Objects: %s", user_text, visible_objects)

            for sentence in llm.stream_sentences(prompt):
                LOG.info("Assistant sentence: %s", sentence)
                tts.speak(sentence)
    finally:
        listener.stop()
        sub.close(linger=0)
        LOG.info("Cognitive node stopped")


if __name__ == "__main__":
    run()
