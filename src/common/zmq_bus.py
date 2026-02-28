from __future__ import annotations

import json
import time
from typing import Any

import zmq


def make_pub(endpoint: str) -> tuple[zmq.Context, zmq.Socket]:
    context = zmq.Context.instance()
    socket = context.socket(zmq.PUB)
    socket.bind(endpoint)
    return context, socket


def make_sub(endpoint: str, topic: str = "") -> tuple[zmq.Context, zmq.Socket]:
    context = zmq.Context.instance()
    socket = context.socket(zmq.SUB)
    socket.connect(endpoint)
    socket.setsockopt_string(zmq.SUBSCRIBE, topic)
    return context, socket


def publish_json(pub: zmq.Socket, topic: str, payload: dict[str, Any]) -> None:
    message = f"{topic} {json.dumps(payload, ensure_ascii=True)}"
    pub.send_string(message)


def recv_latest_json(sub: zmq.Socket, timeout_ms: int = 20) -> dict[str, Any] | None:
    poller = zmq.Poller()
    poller.register(sub, zmq.POLLIN)
    events = dict(poller.poll(timeout=timeout_ms))
    if sub not in events:
        return None

    latest: dict[str, Any] | None = None
    while True:
        raw = sub.recv_string()
        try:
            _, content = raw.split(" ", 1)
            latest = json.loads(content)
        except (ValueError, json.JSONDecodeError):
            latest = None
        if not sub.getsockopt(zmq.EVENTS) & zmq.POLLIN:
            break
    return latest


def monotonic_ms() -> int:
    return int(time.monotonic() * 1000)
