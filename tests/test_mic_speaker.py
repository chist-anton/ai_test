#!/usr/bin/env python3
"""
Тест микрофона и динамика (ALSA).
Записывает 5 секунд звука и воспроизводит.
Проверка: ALSA настроена, нет треска, громкость ок.
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
import time

try:
    import numpy as np
    import sounddevice as sd
except ImportError as e:
    print(f"ОШИБКА: Требуются numpy и sounddevice: {e}")
    print("  pip install numpy sounddevice")
    sys.exit(1)

SAMPLE_RATE = 16000
CHANNELS = 1
DURATION_SEC = 5
# Пороги для проверки
MAX_CLIPPING_RATIO = 0.01  # максимум 1% сэмплов в клипинге


def check_audio_group() -> bool:
    """Проверка: пользователь в группе audio."""
    try:
        import grp
        audio_gid = grp.getgrnam("audio").gr_gid
        return audio_gid in os.getgroups()
    except (KeyError, OSError):
        return False


def check_alsa() -> bool:
    """Проверка доступности ALSA."""
    try:
        subprocess.run(
            ["arecord", "-l"],
            check=True,
            capture_output=True,
            timeout=5,
        )
        subprocess.run(
            ["aplay", "-l"],
            check=True,
            capture_output=True,
            timeout=5,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as e:
        print(f"ALSA проверка: {e}")
        return False


def analyze_audio(pcm: np.ndarray) -> tuple[float, float, float]:
    """Возвращает (rms, clipping_ratio, max_amplitude)."""
    pcm_f = pcm.astype(np.float64) / 32768.0
    rms = float(np.sqrt(np.mean(pcm_f ** 2)))
    clipping = np.sum(np.abs(pcm_f) >= 1.0) / len(pcm_f)
    max_amp = float(np.max(np.abs(pcm_f)))
    return rms, clipping, max_amp


def main() -> int:
    print("=" * 60)
    print("ТЕСТ: Микрофон + динамик (ALSA)")
    print("=" * 60)

    # 1. Проверка ALSA
    print("\n[1/4] Проверка ALSA...")
    if not check_alsa():
        print("FAIL: ALSA не настроена (arecord/aplay)")
        return 1
    print("OK: ALSA доступна")

    # Проверка группы audio
    if not check_audio_group():
        print("WARN: пользователь не в группе audio — возможны ошибки записи")
        print("  sudo usermod -aG audio $USER   # затем перелогиньтесь")

    # 2. Запись
    dev = os.environ.get("AUDIO_DEVICE_INDEX") or os.environ.get("AUDIO_DEVICE")
    device_idx = int(dev) if dev and str(dev).strip().lstrip("-").isdigit() else None
    dev_desc = f" device={device_idx}" if device_idx is not None else " (default)"

    print(f"\n[2/4] Запись {DURATION_SEC} секунд... (говорите в микрофон){dev_desc}")

    try:
        recording = sd.rec(
            int(DURATION_SEC * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype="int16",
            device=device_idx,
        )
        sd.wait()
    except Exception as e:
        err_msg = str(e)
        print(f"FAIL: Ошибка записи: {err_msg}")
        print("  Проверьте устройство (напр. hw:1,0) и права: sudo usermod -aG audio $USER")
        print("  Для CM108: AUDIO_DEVICE_INDEX=1  или  AUDIO_DEVICE_INDEX=0")
        return 1

    recording = recording.flatten()
    print("OK: Запись завершена")

    # 3. Анализ записи
    print("\n[3/4] Анализ записи...")
    rms, clipping, max_amp = analyze_audio(recording)
    rms_db = 20 * math.log10(rms + 1e-10) if rms > 0 else -100

    print(f"  RMS: {rms:.6f} ({rms_db:.1f} dB)")
    print(f"  Клипинг: {clipping * 100:.2f}%")
    print(f"  Макс. амплитуда: {max_amp:.4f}")

    if clipping > MAX_CLIPPING_RATIO:
        print(f"WARN: Много клипинга ({clipping*100:.1f}%) — возможен треск")
    else:
        print("OK: Клипинг в норме")

    if rms < 1e-6:
        print("WARN: Запись почти пустая — проверьте микрофон и громкость")
    elif rms_db < -50:
        print("WARN: Очень тихая запись — увеличьте громкость входа")
    else:
        print("OK: Громкость в норме")

    # 4. Воспроизведение
    print("\n[4/4] Воспроизведение... (проверьте звук)")
    try:
        sd.play(recording, samplerate=SAMPLE_RATE, device=device_idx)
        sd.wait()
    except Exception as e:
        print(f"FAIL: Ошибка воспроизведения: {e}")
        return 1
    print("OK: Воспроизведение завершено")

    print("\n" + "=" * 60)
    print("ТЕСТ ПРОЙДЕН: Микрофон и динамик работают")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(main())
