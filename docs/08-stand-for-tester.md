# Стенд для тестировщика

## Быстрый старт

```bash
cd ~/offline-ai-companion-mvp

# 1. Запустить стенд (Vision + Cognitive в фоне)
bash scripts/run_stand.sh

# 2. В новом терминале — прогнать тесты
bash scripts/run_tests.sh

# 3. Остановить стенд
bash scripts/stop_stand.sh
```

## Отдельные тесты (имена для тестировщика)

- **Аудио**: `bash scripts/test_audio.sh` (или `python3 tests/test_mic_speaker.py`)
  - Устройство hw:1,0: `AUDIO_DEVICE_INDEX=1 bash scripts/test_audio.sh`
  - Группа audio: `sudo usermod -aG audio $USER` + перелогин
- **Зрение**: `python3 tests/test_hailo_fps.py`
  - Камера не отдаёт кадры: `VISION_MOCK=1 bash scripts/run_tests.sh`
- **LLM**: `bash scripts/test_llm.sh` (берёт модель из models_config.json)

## Модели

Все модели — в `models_upload/`. Пути в `models_config.json`.

| Тип  | Файл |
|------|------|
| Vision | yolov8n.hef |
| STT | for-tests-ggml-tiny.en.bin |
| LLM | qwen2.5-1.5b-instruct-q4_k_m.gguf |
| TTS | en_GB-southern_english_female-low.onnx |

## Железо и типичные проблемы

| Проверка | Решение |
|----------|---------|
| **Камера** — /dev/video0 не отдаёт кадры | RPi: `dtoverlay=ov5647` в /boot/firmware/config.txt. Обход: `VISION_MOCK=1` |
| **Аудио** — ошибка записи hw:1,0 | `sudo usermod -aG audio $USER`, перелогин. `AUDIO_DEVICE_INDEX=1` для CM108 |
| **LLM** — модель не найдена | Модели в `models_upload/llm/`. Запуск через `bash scripts/run_tests.sh` или `bash scripts/test_llm.sh` |
| **Существование /home/antony/models/** | Не требуется. Модели в `models_upload/`, пути в `models_config.json` |

- **Камера**: OV5647 на CSI, `/dev/video0`. Если нет — `VISION_MOCK=1 bash scripts/run_tests.sh`
- **Аудио**: ALSA (arecord/aplay), libportaudio2. `sudo apt install libportaudio2`
- **Hailo**: если HailoRT не установлен — детектор работает в mock.
- **Whisper/Piper**: для полного когнитивного пайплайна. `bash scripts/setup_voice_tools.sh`

## Логи стенда

```bash
tail -f logs/vision.log
tail -f logs/cognitive.log
```

## Конфиг

- `.env.stand` — для стенда (реальное железо)
- `.env` — для разработки (mock по умолчанию)
