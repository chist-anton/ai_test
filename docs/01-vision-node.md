# Day 2 - Vision Node

## Goal

Run camera capture and publish object context once per second over ZMQ.

## Implemented components

- `src/vision/camera.py`
  - V4L2 camera reader with buffer size 1 to reduce lag.
- `src/vision/hailo_detector.py`
  - Hailo detector adapter (runtime hook + label extraction).
- `src/vision/main.py`
  - Main loop for capture -> detect -> aggregate -> publish.
- Topic schema:
  - `vision.state {"ts": <ms>, "objects": [...], "fps": <float>}`

## Runtime commands

- `bash scripts/run_vision.sh`

## Performance checks

- Keep `CAMERA_FPS=15` (or 10 if CPU high).
- Watch `htop` for process CPU.
- Watch detector+publish timings in logs.

## Camera: isOpened() = True but read() returns empty

Some V4L2 drivers (e.g. OV5647 after power-up) report `isOpened() == True` yet `read()` yields empty/failed frames initially. `CameraSource` handles this:

- **Warmup**: drain 5 frames on `open()` to clear stale buffer.
- **Retries**: up to 5 attempts per `read()` with short sleep between attempts.
- **Logging**: warn on warmup failure, debug on read retries.

See `src/vision/camera.py`.

## Current gap

- `HailoDetector.detect()` is wired as an adapter stub and must be bound to the exact Hailo Python runtime API version installed on target.

## Next steps

- Validate HEF execution and map detections to class labels.
