# Проверка перед тестированием

## 1. Модели — все 5 найдены

| Файл | Путь |
|------|------|
| yolov8n.hef | models_upload/vision/yolov8n.hef |
| for-tests-ggml-tiny.en.bin | models_upload/stt/for-tests-ggml-tiny.en.bin |
| qwen2.5-1.5b-instruct-q4_k_m.gguf | models_upload/llm/qwen2.5-1.5b-instruct-q4_k_m.gguf |
| en_GB-southern_english_female-low.onnx | models_upload/tts/en_GB-southern_english_female-low.onnx |
| ru_RU-irina-medium.onnx | models_upload/tts/ru_RU-irina-medium.onnx |

Пути в `models_config.json` — тесты и приложение подхватывают автоматически.

## 2. Камера — Picamera2 (libcamera)

На RPi с OV5647 OpenCV/V4L2 **не работает** — libcamera использует свой пайплайн.

**Установка:**
```bash
sudo apt install python3-picamera2
```

Если пакет не в репозитории (Ubuntu): см. docs по сборке libcamera для Ubuntu arm64.

**Проверка:**
```bash
python3 -c "from picamera2 import Picamera2; p=Picamera2(); p.start(); print('OK', p.capture_array().shape)"
```

## 3. Запуск тестов

```bash
cd ~/offline-ai-companion-mvp
bash scripts/install_deps.sh   # libportaudio2, picamera2, pip deps
bash scripts/run_tests.sh
```

## 4. Ожидаемые результаты

- **test_mic_speaker**: PASS (при корректном ALSA и группе audio)
- **test_hailo_fps**: PASS при установленном Picamera2 и OV5647
- **test_llm_speed**: PASS на RPi 5 (≥10 tok/s); на слабом железе — возможно FAIL по скорости
