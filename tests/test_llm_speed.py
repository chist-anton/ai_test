#!/usr/bin/env python3
"""
Тест скорости LLM (Llama.cpp).
Скармливает тестовый промпт и измеряет скорость генерации.
Порог: LLM_MIN_TOKENS_PER_SEC (по умолчанию 2.0). RPi 5: ≥10.
"""
from __future__ import annotations

import os
import sys
import time

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

try:
    from llama_cpp import Llama
except ImportError as e:
    print(f"ОШИБКА: Требуется llama-cpp-python: {e}")
    print("  pip install llama-cpp-python")
    sys.exit(1)

# Конфигурация — приоритет: env, models_config.json, дефолт
def _resolve_llm_path() -> str:
    p = os.environ.get("LLM_MODEL_PATH")
    if p and os.path.exists(p):
        return p
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = os.path.join(root, "models_config.json")
    if os.path.exists(cfg):
        import json
        try:
            d = json.load(open(cfg))
            if d.get("llm_gguf") and os.path.exists(d["llm_gguf"]):
                return d["llm_gguf"]
        except (json.JSONDecodeError, OSError):
            pass
    return os.environ.get("LLM_MODEL_PATH", "/home/antony/models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf")

MODEL_PATH = _resolve_llm_path()
CTX_SIZE = int(os.environ.get("LLM_CTX_SIZE", "2048"))
MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS", "64"))
THREADS = int(os.environ.get("LLM_THREADS", "4"))
MIN_TOKENS_PER_SEC = float(os.environ.get("LLM_MIN_TOKENS_PER_SEC", "2.0"))

# Тестовый промпт
TEST_PROMPT = (
    "System: You are a helpful assistant. Keep answers short.\n"
    "User: What is 2+2?\n"
    "Assistant:"
)


def main() -> int:
    print("=" * 60)
    print("ТЕСТ: Скорость LLM (Llama.cpp)")
    print("=" * 60)

    if not os.path.exists(MODEL_PATH):
        print(f"FAIL: Модель не найдена: {MODEL_PATH}")
        print("  Модели в проекте: models_upload/llm/*.gguf")
        print("  Пути в models_config.json. Запускайте: bash scripts/run_tests.sh")
        return 1

    print(f"\nМодель: {MODEL_PATH}")
    print(f"Контекст: {CTX_SIZE}, max_tokens: {MAX_TOKENS}, threads: {THREADS}")
    print(f"Критерий: >= {MIN_TOKENS_PER_SEC} токенов/сек")
    print("\nЗагрузка модели...")

    try:
        llm = Llama(
            model_path=MODEL_PATH,
            n_ctx=CTX_SIZE,
            n_threads=THREADS,
            verbose=False,
        )
    except Exception as e:
        print(f"FAIL: Ошибка загрузки модели: {e}")
        return 1

    print("Генерация...")
    token_count = 0
    start = time.monotonic()

    try:
        stream = llm(
            TEST_PROMPT,
            max_tokens=MAX_TOKENS,
            temperature=0.0,
            stream=True,
        )
        for chunk in stream:
            _ = chunk["choices"][0]["text"]
            token_count += 1
    except Exception as e:
        print(f"FAIL: Ошибка генерации: {e}")
        return 1

    elapsed = time.monotonic() - start
    tokens_per_sec = token_count / elapsed if elapsed > 0 else 0

    print(f"\nРезультат: {token_count} токенов за {elapsed:.2f} сек = {tokens_per_sec:.1f} токенов/сек")

    passed = tokens_per_sec >= MIN_TOKENS_PER_SEC
    if passed:
        print(f"OK: {tokens_per_sec:.1f} >= {MIN_TOKENS_PER_SEC} токенов/сек")
    else:
        print(f"FAIL: {tokens_per_sec:.1f} < {MIN_TOKENS_PER_SEC} токенов/сек")

    print("\n" + "=" * 60)
    print("ТЕСТ ПРОЙДЕН" if passed else "ТЕСТ НЕ ПРОЙДЕН")
    print("=" * 60)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
