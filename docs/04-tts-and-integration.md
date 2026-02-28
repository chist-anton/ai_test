# Day 5 - TTS and Integration

## Goal

Speak while LLM is still generating, sentence by sentence.

## Implemented components

- `src/cognitive/tts_piper.py`
  - Synthesizes one sentence at a time via Piper.
  - Plays audio with ALSA command from `.env`.
- `src/cognitive/main.py`
  - Sends each completed sentence from LLM stream to TTS immediately.

## End-to-end test scenario

1. Start `Vision Node`.
2. Start `Cognitive Node`.
3. Show a cup/laptop/person to camera.
4. Say wake word + `What do you see?`
5. Verify assistant mentions visible objects and begins speaking quickly.

## Troubleshooting

- No audio: verify `ALSA_PLAY_CMD`, `aplay -l`, and default card.
- Long delay before speech: reduce `LLM_MAX_TOKENS`, use smaller GGUF, check sentence boundaries.
- Broken context: inspect `vision.state` messages on ZMQ.
