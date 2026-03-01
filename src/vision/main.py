from __future__ import annotations

import argparse
import logging
import signal
import time

from src.common import load_config, make_pub, monotonic_ms, publish_json
from src.vision.camera import MockCameraSource, create_camera_source
from src.vision.hailo_detector import HailoDetector

LOG = logging.getLogger("vision-node")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Vision node for offline AI companion")
    parser.add_argument("--topic", default="vision.state", help="ZMQ topic")
    return parser.parse_args()


def run() -> None:
    args = parse_args()
    cfg = load_config()
    logging.basicConfig(
        level=getattr(logging, cfg.log_level.upper(), logging.INFO),
        format="%(asctime)s %(name)s [%(levelname)s] %(message)s",
    )

    running = True

    def _stop(*_):
        nonlocal running
        running = False

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    if cfg.vision.mock:
        cam = MockCameraSource(
            width=cfg.vision.camera_width,
            height=cfg.vision.camera_height,
            _fps=cfg.vision.camera_fps,
        )
    else:
        cam = create_camera_source(
            device=cfg.vision.camera_device,
            width=cfg.vision.camera_width,
            height=cfg.vision.camera_height,
            fps=cfg.vision.camera_fps,
        )
    detector = HailoDetector(
        hef_path=cfg.vision.hailo_hef_path,
        confidence=cfg.vision.confidence,
    )
    _, pub = make_pub(cfg.zmq_endpoint)

    cam.open()
    detector.initialize(mock=cfg.vision.mock)
    LOG.info("Vision node started on %s", cfg.zmq_endpoint)

    window_started = time.monotonic()
    label_cache: set[str] = set()
    frame_count = 0

    try:
        while running:
            frame = cam.read()
            if frame is None:
                time.sleep(0.01)
                continue

            frame_count += 1
            detections = detector.detect(frame)
            labels = detector.extract_labels(detections)
            label_cache.update(labels)

            elapsed = time.monotonic() - window_started
            if elapsed >= max(0.1, 1.0 / cfg.vision.publish_hz):
                payload = {
                    "ts": monotonic_ms(),
                    "objects": sorted(label_cache),
                    "fps": round(frame_count / elapsed, 2),
                }
                publish_json(pub, args.topic, payload)
                LOG.debug("Published: %s", payload)
                window_started = time.monotonic()
                frame_count = 0
                label_cache.clear()
    finally:
        cam.close()
        pub.close(linger=0)
        LOG.info("Vision node stopped")


if __name__ == "__main__":
    run()
