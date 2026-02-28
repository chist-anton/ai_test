# Offline AI Companion MVP (RPi 5 + Hailo-8L)

Offline voice + vision assistant with two async processes:

- `Vision Node`: OV5647 camera + Hailo-8L object detection -> ZeroMQ publish.
- `Cognitive Node`: wake word + VAD + STT + local LLM + streaming TTS.

Target latency: start speaking within `1.5-3s` after user stops speaking.

## Project layout

- `src/vision`: camera capture, Hailo inference, ZMQ publisher.
- `src/cognitive`: wake word, VAD, STT, LLM, TTS.
- `src/common`: config and bus utilities.
- `docs`: stage-by-stage implementation and debugging logs.
- `scripts`: setup and run scripts for Ubuntu Server 24.04.
- `systemd`: auto-start services.

## Quick start

1. Create venv:
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
2. Install Python deps:
   - `pip install -r requirements.txt`
3. Fill environment file:
   - `cp .env.example .env`
   - adjust model paths and audio device settings.
4. Run nodes in separate terminals:
   - `bash scripts/run_vision.sh`
   - `bash scripts/run_cognitive.sh`

## Notes

- No Docker in this MVP stage.
- Use host ALSA and CSI camera directly.
- Keep docs updated after each milestone (done, issues, next steps).
