# Day 3 - Audio Input and STT

## Goal

Capture user phrase only after wake word and convert it to text.

## Implemented components

- `src/cognitive/audio_listener.py`
  - Continuous mic stream into queue.
- `src/cognitive/wakeword.py`
  - `openWakeWord` detector with confidence threshold.
- `src/cognitive/vad_buffer.py`
  - Phrase collection with silence timeout (`0.8-1.0s` target).
- `src/cognitive/stt_whisper_cpp.py`
  - WAV handoff to `whisper.cpp` CLI and text cleanup.

## Runtime flow

1. Read audio chunks from CM108.
2. Wait for wake word score >= threshold.
3. Collect phrase until trailing silence.
4. Call `whisper-cli` and get plain text.

## Tuning knobs

- `WAKEWORD_THRESHOLD`
- `VAD_SILENCE_SEC`
- `AUDIO_DEVICE_INDEX`
- Whisper model: `tiny.en` for speed, `base.en` for quality.

## Debug checklist

- If false triggers: increase wake threshold.
- If phrase cuts too early: increase silence timeout.
- If transcription is empty: verify sample rate and whisper model path.

## Next steps

- Connect STT output to prompt builder + local LLM streaming.
