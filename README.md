# Offline AI Companion MVP (RPi 5 + Hailo-8L)

Offline voice + vision assistant with two async processes:

- `Vision Node`: OV5647 camera + Hailo-8L object detection -> ZeroMQ publish.
- `Cognitive Node`: wake word + VAD + STT + local LLM + streaming TTS.

Target latency: start speaking within `1.5-3s` after user stops speaking.

## Project layout

- `src/vision`: camera capture, Hailo inference, ZMQ publisher.
- `src/cognitive`: wake word, VAD, STT, LLM, TTS.
- `src/common`: config and bus utilities.
- `src/models_service`: web API for uploading model files from another computer.
- `docs`: stage-by-stage implementation and debugging logs.
- `scripts`: setup and run scripts for Ubuntu Server 24.04.
- `systemd`: auto-start services.

## Quick start

1. **System setup** (Ubuntu 24.04):

   ```bash
   bash scripts/setup_ubuntu_24_04.sh
   ```

   For Python audio (PortAudio) and ARM/RPi notes: `docs/07-installation.md`.

2. Create venv and install deps:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   On ARM/RPi, `llama-cpp-python` may need a source build — see `docs/07-installation.md`.

3. **Models**: download and place files (or use Models Upload Service). See [Models](#models) below.

4. Fill environment file:

   ```bash
   cp .env.example .env
   # adjust model paths and audio device settings
   ```

5. Run nodes in separate terminals:

   ```bash
   bash scripts/run_vision.sh
   bash scripts/run_cognitive.sh
   ```

## Models

Place model files in `models_upload/<type>/` or any path referenced in `.env` / `models_config.json`.

| Type   | Extensions | Example sources |
|--------|------------|------------------|
| Vision | `.hef`     | [Hailo model zoo](https://hailo.ai/developer-zone/model-zoo/), YOLOv8n HEF export |
| STT    | `.bin`, `.ggml` | [whisper.cpp](https://github.com/ggerganov/whisper.cpp) — `tiny.en`, `base.en` |
| LLM    | `.gguf`    | [Hugging Face](https://huggingface.co/models?search=gguf), e.g. Qwen2.5-1.5B-Instruct-Q4_K_M |
| TTS    | `.onnx`    | [Piper voices](https://huggingface.co/rhasspy/piper-voices) |

After upload via web service, paths are written to `models_config.json`. Or set in `.env`:

- `HAILO_HEF_PATH` / `WHISPER_MODEL` / `LLM_MODEL_PATH` / `PIPER_MODEL`

## Стенд (для тестировщика)

Запуск с реальным железом и моделями из проекта:

```bash
# 1. Зависимости
bash scripts/install_deps.sh
sudo apt install libportaudio2   # если ещё не установлен

# 2. Whisper + Piper (если нет)
bash scripts/setup_voice_tools.sh
# piper: sudo snap install piper-tts --edge

# 3. Запуск стенда (Vision + Cognitive в фоне)
bash scripts/run_stand.sh

# 4. В другом терминале — тесты
bash scripts/run_tests.sh

# Остановить стенд
bash scripts/stop_stand.sh
```

Модели берутся из `models_config.json` (пути в `models_upload/`).

## Tests

```bash
# Сначала установите зависимости (llama-cpp-python, libportaudio2)
bash scripts/install_deps.sh

bash scripts/run_tests.sh
```

Если камера недоступна: `VISION_MOCK=1 bash scripts/run_tests.sh`

## Models upload service

Загрузка моделей с другого компьютера:

```bash
bash scripts/run_models_service.sh   # http://0.0.0.0:8765
```

```bash
# С другого ПК — загрузить модель LLM
curl -X POST -F "file=@model.gguf" -F "model_type=llm" http://RPI_IP:8765/upload
```

Подробнее: `docs/06-models-upload-service.md`.

## Notes

- No Docker in this MVP stage.
- Use host ALSA and CSI camera directly.
- Installation details (PortAudio, llama-cpp-python on ARM): `docs/07-installation.md`.
- Keep docs updated after each milestone (done, issues, next steps).
