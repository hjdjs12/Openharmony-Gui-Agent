from __future__ import annotations

import json
import threading
import time
import urllib.request
from pathlib import Path

try:
    from .agent_server import Handler, ThreadingHTTPServer
except ImportError:
    from agent_server import Handler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_batch_probe.json"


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
    server = ThreadingHTTPServer(("127.0.0.1", 9015), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)

    base = "http://127.0.0.1:9015"
    batch = post_json(
        f"{base}/api/v1/agent/orchestrate/batch",
        {
            "device_id": "batch-device",
            "tasks": [
                "打开设置并进入显示与亮度",
                "打开备忘录并查看一条笔记",
                "打开时钟并点击底部区域",
            ],
        },
    )
    metrics = get_json(f"{base}/api/v1/agent/metrics")
    result = {"batch": batch, "metrics": metrics}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
