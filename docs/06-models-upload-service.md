# Models Upload Service

Web-сервис для загрузки файлов моделей с другого компьютера. Загруженные модели автоматически подхватываются Vision/Cognitive нодами при следующем запуске.

## Web-интерфейс

Откройте в браузере `http://IP_RPi:8765` — форма загрузки, список моделей, кнопки «Использовать» и «Удалить».

## Запуск

```bash
bash scripts/run_models_service.sh
```

По умолчанию: `http://0.0.0.0:8765`. Порт задаётся через `MODELS_SERVICE_PORT`.

## API

### POST /upload

Загрузка файла модели.

**Form data:**
- `file` — файл модели
- `model_type` — `vision` | `stt` | `llm` | `tts`

**Расширения:**
- vision: `.hef`
- stt: `.bin`, `.ggml`
- llm: `.gguf`
- tts: `.onnx`

**Пример (curl):**
```bash
curl -X POST -F "file=@yolov8n.hef" -F "model_type=vision" http://RPI_IP:8765/upload
curl -X POST -F "file=@Qwen2.5-1.5B-Instruct-Q4_K_M.gguf" -F "model_type=llm" http://RPI_IP:8765/upload
```

### GET /models

Список загруженных моделей и активные пути.

### POST /models/activate

Активировать уже загруженную модель (переключить на другой файл того же типа).

**Body:** `{"model_type": "llm", "filename": "other-model.gguf"}`

### DELETE /models/{model_type}/{filename}

Удалить загруженную модель.

## Интеграция с пайплайном

Сервис пишет `models_config.json` в корень проекта. Vision Node и Cognitive Node при запуске читают пути к моделям из этого файла (приоритет над `.env`).

После загрузки модели нужно **перезапустить** Vision или Cognitive ноду, чтобы она подхватила новый файл.
