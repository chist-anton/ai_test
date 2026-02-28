# Day 4 - Cognitive Core (LLM)

## Goal

Build contextual prompt from user speech + latest vision state and stream short replies.

## Implemented components

- `src/common/zmq_bus.py`
  - Subscriber helper with latest-message semantics.
- `src/cognitive/llm_llama_cpp.py`
  - Local `llama.cpp` wrapper with streaming tokens.
  - Sentence chunking by punctuation (`.?!`) for low-latency TTS handoff.
- `src/cognitive/main.py`
  - Orchestration of wake word -> VAD -> STT -> prompt -> streaming output.

## Prompt policy

- Keep answer short.
- Include current vision context.
- Include latest user transcript.

## Suggested latency probes

- `t_stt_end`
- `t_first_token`
- `t_first_sentence`
- `t_first_audio_out`

Track these in `docs/perf-latency-log.md`.

## Next steps

- Pipe sentence stream directly to Piper playback.
