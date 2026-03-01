#!/bin/bash
#
# Тест аудио: Слух и Голос (ALSA)
# Записывает 5 секунд с микрофона CM108 и воспроизводит через динамик.
# Цель: ALSA настроена, устройство hw:1,0 подхватывается, звук без треска.
#
set -e

DURATION=5
DEVICE="${AUDIO_DEVICE:-hw:1,0}"
RATE=16000
FILE="/tmp/test_audio_$$.wav"

echo "============================================================"
echo "ТЕСТ: Аудио (микрофон + динамик)"
echo "============================================================"
echo ""
echo "Устройство: $DEVICE"
echo "Длительность: ${DURATION} сек"
echo ""

# Проверка ALSA
echo "[1/3] Проверка ALSA (arecord/aplay)..."
if ! arecord -l &>/dev/null || ! aplay -l &>/dev/null; then
  echo "FAIL: ALSA не настроена"
  exit 1
fi
echo "OK: ALSA доступна"

# Запись
echo ""
echo "[2/3] Запись ${DURATION} секунд... (говорите в микрофон)"
if ! arecord -D "$DEVICE" -f S16_LE -r "$RATE" -c 1 -d "$DURATION" -q "$FILE" 2>/dev/null; then
  echo "FAIL: Ошибка записи. Проверьте устройство ($DEVICE) и права (группа audio)"
  rm -f "$FILE"
  exit 1
fi
echo "OK: Запись завершена ($(stat -c%s "$FILE") байт)"

# Воспроизведение
echo ""
echo "[3/3] Воспроизведение... (проверьте звук)"
if ! aplay -D "$DEVICE" -q "$FILE" 2>/dev/null; then
  echo "FAIL: Ошибка воспроизведения"
  rm -f "$FILE"
  exit 1
fi
rm -f "$FILE"
echo "OK: Воспроизведение завершено"

echo ""
echo "============================================================"
echo "ТЕСТ ПРОЙДЕН: Аудио работает"
echo "============================================================"
