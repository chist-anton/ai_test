"""Web service for uploading model files and configuring pipeline paths."""

from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

MODEL_TYPES = ("vision", "stt", "llm", "tts")
EXTENSIONS = {
    "vision": (".hef",),
    "stt": (".bin", ".ggml"),
    "llm": (".gguf",),
    "tts": (".onnx",),
}
CONFIG_FILENAME = "models_config.json"


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_upload_dir() -> Path:
    root = get_project_root()
    upload_dir = root / "models_upload"
    upload_dir.mkdir(exist_ok=True)
    return upload_dir


def get_config_path() -> Path:
    return get_project_root() / CONFIG_FILENAME


def sanitize_filename(name: str) -> str:
    return re.sub(r"[^\w\-\.]", "_", name)[:200]


def load_config() -> dict:
    path = get_config_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except (json.JSONDecodeError, OSError):
        return {}


def save_config(config: dict) -> None:
    get_config_path().write_text(json.dumps(config, indent=2))


app = FastAPI(
    title="Models Upload Service",
    description="Upload model files for Offline AI Companion pipeline",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class UploadResponse(BaseModel):
    model_type: str
    filename: str
    path: str
    size_bytes: int
    active: bool


class ModelsListResponse(BaseModel):
    upload_dir: str
    config: dict
    by_type: dict


class ActivateRequest(BaseModel):
    model_type: str
    filename: str


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Models Upload — AI Companion</title>
  <style>
    * { box-sizing: border-box; }
    body { font-family: 'Segoe UI', system-ui, sans-serif; margin: 0; padding: 2rem; background: #1a1d23; color: #e2e6ec; min-height: 100vh; }
    h1 { font-size: 1.5rem; font-weight: 600; margin: 0 0 1.5rem; color: #f0f4f8; }
    .card { background: #242830; border-radius: 10px; padding: 1.5rem; margin-bottom: 1.5rem; }
    .upload-form { display: flex; flex-wrap: wrap; gap: 1rem; align-items: flex-end; }
    .upload-form label { display: flex; flex-direction: column; gap: 0.25rem; }
    .upload-form span { font-size: 0.8rem; color: #8b949e; }
    select, input[type="file"] { padding: 0.5rem 0.75rem; border-radius: 6px; border: 1px solid #3d4450; background: #1a1d23; color: #e2e6ec; font-size: 0.95rem; }
    input[type="file"]::file-selector-button { padding: 0.35rem 0.75rem; border: none; border-radius: 4px; background: #388bfd; color: white; cursor: pointer; margin-right: 0.5rem; }
    button { padding: 0.5rem 1.25rem; border-radius: 6px; border: none; font-weight: 500; cursor: pointer; font-size: 0.95rem; }
    .btn-primary { background: #238636; color: white; }
    .btn-primary:hover { background: #2ea043; }
    .btn-primary:disabled { background: #3d4450; cursor: not-allowed; opacity: 0.6; }
    .btn-sm { padding: 0.25rem 0.5rem; font-size: 0.8rem; }
    .btn-activate { background: #388bfd; color: white; }
    .btn-activate:hover { background: #58a6ff; }
    .btn-delete { background: #da3633; color: white; }
    .btn-delete:hover { background: #f85149; }
    .progress-wrap { margin-top: 1rem; height: 6px; background: #3d4450; border-radius: 3px; overflow: hidden; display: none; }
    .progress-wrap.visible { display: block; }
    .progress-bar { height: 100%; background: #238636; width: 0%; transition: width 0.2s; }
    .msg { margin-top: 1rem; padding: 0.75rem; border-radius: 6px; font-size: 0.9rem; }
    .msg.success { background: rgba(35,134,54,0.2); color: #3fb950; }
    .msg.error { background: rgba(218,54,51,0.2); color: #f85149; }
    .section { margin-top: 1.5rem; }
    .section h2 { font-size: 1rem; font-weight: 600; margin: 0 0 0.75rem; color: #8b949e; }
    .model-list { display: grid; gap: 0.5rem; }
    .model-row { display: flex; align-items: center; justify-content: space-between; padding: 0.5rem 0.75rem; background: #1a1d23; border-radius: 6px; }
    .model-row.active { border-left: 3px solid #238636; }
    .model-name { font-family: monospace; font-size: 0.85rem; }
    .model-size { font-size: 0.8rem; color: #8b949e; margin-left: 0.5rem; }
    .model-actions { display: flex; gap: 0.5rem; }
    .badge { font-size: 0.7rem; background: #238636; color: white; padding: 0.15rem 0.4rem; border-radius: 4px; margin-left: 0.5rem; }
  </style>
</head>
<body>
  <h1>Models Upload</h1>
  <div class="card">
    <form id="uploadForm" class="upload-form">
      <label>
        <span>Тип модели</span>
        <select name="model_type" required>
          <option value="vision">Vision (Hailo) — .hef</option>
          <option value="stt">STT (Whisper) — .bin, .ggml</option>
          <option value="llm">LLM — .gguf</option>
          <option value="tts">TTS (Piper) — .onnx</option>
        </select>
      </label>
      <label>
        <span>Файл</span>
        <input type="file" name="file" required id="fileInput">
      </label>
      <button type="submit" class="btn-primary" id="submitBtn">Загрузить</button>
    </form>
    <div class="progress-wrap" id="progressWrap">
      <div class="progress-bar" id="progressBar"></div>
    </div>
    <div id="message"></div>
  </div>
  <div class="card">
    <div class="section">
      <h2>Загруженные модели</h2>
      <div id="modelsList"></div>
    </div>
  </div>
  <script>
    const fmtSize = (b) => b < 1024 ? b + ' B' : (b/1024/1024).toFixed(1) + ' MB';
    function showMsg(text, ok) {
      const el = document.getElementById('message');
      el.className = 'msg ' + (ok ? 'success' : 'error');
      el.textContent = text;
      el.style.display = 'block';
    }
    async function loadModels() {
      const r = await fetch('/models');
      const d = await r.json();
      const list = document.getElementById('modelsList');
      const labels = { vision: 'Vision', stt: 'STT', llm: 'LLM', tts: 'TTS' };
      let html = '';
      for (const [type, files] of Object.entries(d.by_type)) {
        if (files.length === 0) continue;
        html += '<h3 style="font-size:0.9rem;margin:0.5rem 0 0.25rem;color:#8b949e">' + labels[type] + '</h3><div class="model-list">';
        for (const f of files) {
          const fnEsc = f.filename.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
          html += '<div class="model-row' + (f.active ? ' active' : '') + '"><span><span class="model-name">' + f.filename.replace(/</g,'&lt;') + '</span><span class="model-size">' + fmtSize(f.size_bytes) + '</span>' + (f.active ? '<span class="badge">active</span>' : '') + '</span><span class="model-actions">' + (!f.active ? '<button class="btn-sm btn-activate" data-action="activate" data-type="' + type + '" data-fn="' + fnEsc + '">Использовать</button>' : '') + '<button class="btn-sm btn-delete" data-action="delete" data-type="' + type + '" data-fn="' + encodeURIComponent(f.filename) + '">Удалить</button></span></div>';
        }
        html += '</div>';
      }
      list.innerHTML = html || '<p style="color:#8b949e;font-size:0.9rem">Нет загруженных моделей</p>';
      list.querySelectorAll('[data-action]').forEach(b => {
        b.onclick = () => { const t=b.dataset.type, fn=b.dataset.fn; b.dataset.action==='delete'?del(t,fn):activate(t,fn); };
      });
    }
    async function activate(type, name) {
      try {
        await fetch('/models/activate', { method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({model_type: type, filename: name}) });
        showMsg('Модель "' + name + '" активирована. Перезапустите Vision/Cognitive ноду.', true);
        loadModels();
      } catch (e) { showMsg(e.message, false); }
    }
    async function del(type, nameEnc) {
      if (!confirm('Удалить ' + decodeURIComponent(nameEnc) + '?')) return;
      try {
        await fetch('/models/' + type + '/' + nameEnc, { method: 'DELETE' });
        showMsg('Файл удалён', true);
        loadModels();
      } catch (e) { showMsg(e.message, false); }
    }
    document.getElementById('uploadForm').onsubmit = async (e) => {
      e.preventDefault();
      const form = e.target;
      const fileInput = document.getElementById('fileInput');
      const btn = document.getElementById('submitBtn');
      const prog = document.getElementById('progressWrap');
      const bar = document.getElementById('progressBar');
      if (!fileInput.files?.length) { showMsg('Выберите файл', false); return; }
      btn.disabled = true;
      prog.classList.add('visible');
      bar.style.width = '0%';
      const fd = new FormData();
      fd.append('file', fileInput.files[0]);
      fd.append('model_type', form.model_type.value);
      try {
        const xhr = new XMLHttpRequest();
        xhr.upload.onprogress = (ev) => { if (ev.lengthComputable) bar.style.width = (ev.loaded/ev.total*100)+'%'; };
        await new Promise((resolve, reject) => {
          xhr.onload = () => xhr.status >= 200 && xhr.status < 300 ? resolve() : reject(new Error(xhr.responseText || 'Upload failed'));
          xhr.onerror = () => reject(new Error('Network error'));
          xhr.open('POST', '/upload');
          xhr.send(fd);
        });
        const r = JSON.parse(xhr.responseText);
        showMsg('Загружено: ' + r.filename + ' (' + fmtSize(r.size_bytes) + '). Модель активирована.', true);
        fileInput.value = '';
        loadModels();
      } catch (err) { showMsg(err.message || 'Ошибка загрузки', false); }
      btn.disabled = false;
      prog.classList.remove('visible');
    };
    loadModels();
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def root():
    return INDEX_HTML


@app.get("/api")
def api_info():
    return {
        "service": "models-upload",
        "endpoints": {
            "POST /upload": "Upload file: form fields 'file' + 'model_type' (vision|stt|llm|tts)",
            "GET /models": "List uploaded models and active config",
            "POST /models/activate": "Set active model: body {model_type, filename}",
        },
    }


@app.post("/upload", response_model=UploadResponse)
async def upload_model(
    file: UploadFile = File(...),
    model_type: str = Form(...),
):
    if model_type not in MODEL_TYPES:
        raise HTTPException(400, f"model_type must be one of: {MODEL_TYPES}")
    if not file.filename:
        raise HTTPException(400, "No filename")

    ext = Path(file.filename).suffix.lower()
    allowed = EXTENSIONS.get(model_type, ())
    if ext not in allowed:
        raise HTTPException(400, f"Expected extensions for {model_type}: {allowed}")

    safe_name = sanitize_filename(file.filename)
    upload_dir = get_upload_dir()
    type_dir = upload_dir / model_type
    type_dir.mkdir(exist_ok=True)
    dest = type_dir / safe_name

    content = await file.read()
    size = len(content)
    dest.write_bytes(content)

    rel_path = f"models_upload/{model_type}/{safe_name}"
    config_key = {"vision": "vision_hef", "stt": "stt_whisper", "llm": "llm_gguf", "tts": "tts_onnx"}[model_type]

    cfg = load_config()
    cfg[config_key] = str(get_project_root() / rel_path)
    save_config(cfg)

    return UploadResponse(
        model_type=model_type,
        filename=safe_name,
        path=str(dest),
        size_bytes=size,
        active=True,
    )


@app.get("/models", response_model=ModelsListResponse)
def list_models():
    upload_dir = get_upload_dir()
    cfg = load_config()
    by_type: dict = {}
    for mt in MODEL_TYPES:
        type_dir = upload_dir / mt
        files = []
        if type_dir.exists():
            for f in type_dir.iterdir():
                if f.is_file():
                    rel = str(f.relative_to(upload_dir))
                    active_path = cfg.get(
                        {"vision": "vision_hef", "stt": "stt_whisper", "llm": "llm_gguf", "tts": "tts_onnx"}[mt]
                    )
                    files.append(
                        {
                            "filename": f.name,
                            "size_bytes": f.stat().st_size,
                            "active": active_path and str(f) == active_path,
                        }
                    )
        by_type[mt] = files
    return ModelsListResponse(
        upload_dir=str(upload_dir),
        config=cfg,
        by_type=by_type,
    )


@app.post("/models/activate")
def activate_model(body: ActivateRequest):
    if body.model_type not in MODEL_TYPES:
        raise HTTPException(400, f"model_type must be one of: {MODEL_TYPES}")
    upload_dir = get_upload_dir()
    dest = upload_dir / body.model_type / sanitize_filename(body.filename)
    if not dest.exists():
        raise HTTPException(404, f"File not found: {body.filename}")
    config_key = {"vision": "vision_hef", "stt": "stt_whisper", "llm": "llm_gguf", "tts": "tts_onnx"}[body.model_type]
    cfg = load_config()
    cfg[config_key] = str(dest)
    save_config(cfg)
    return {"active": body.filename, "path": str(dest)}


@app.delete("/models/{model_type}/{filename}")
def delete_model(model_type: str, filename: str):
    if model_type not in MODEL_TYPES:
        raise HTTPException(400, f"model_type must be one of: {MODEL_TYPES}")
    upload_dir = get_upload_dir()
    dest = upload_dir / model_type / sanitize_filename(filename)
    if not dest.exists():
        raise HTTPException(404, f"File not found: {filename}")
    dest.unlink()
    config_key = {"vision": "vision_hef", "stt": "stt_whisper", "llm": "llm_gguf", "tts": "tts_onnx"}[model_type]
    cfg = load_config()
    if cfg.get(config_key) == str(dest):
        del cfg[config_key]
        save_config(cfg)
    return {"deleted": filename}
