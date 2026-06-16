from __future__ import annotations

import json
import threading
import time
import urllib.request
from pathlib import Path

from agent_server import Handler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_enqueue_probe.json"


def post_json(url: str, body: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9016), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)

    base = "http://127.0.0.1:9016"
    register = post_json(
        f"{base}/api/v1/agent/register",
        {
            "device_id": "enqueue-device",
            "device_name": "enqueue-device",
            "bundle_name": "com.example.csdi_hw",
            "platform": "OpenHarmony",
            "transport": "http-polling",
            "capabilities": ["poll_action"],
        },
    )
    enqueue = post_json(
        f"{base}/api/v1/agent/orchestrate/enqueue",
        {
            "device_id": "enqueue-device",
            "task": "打开设置并进入显示与亮度",
            "window_dump": "Focus window: 65",
            "screenshot_path": "mock://screen.png",
            "extras": {"phase": "enqueue_probe"},
            "budget": 2,
        },
    )
    action = get_json(f"{base}/api/v1/agent/action?device_id=enqueue-device")
    state = get_json(f"{base}/api/v1/agent/orchestrations")
    result = {
        "register": register,
        "enqueue": enqueue,
        "next_action": action,
        "orchestrations": state,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
