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
OUTPUT = ROOT / "task_traces" / "agent_server_probe.json"


def http_post_json(url: str, body: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9010), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)

    base = "http://127.0.0.1:9010"
    start = http_post_json(
        f"{base}/api/v1/agent/run/start",
        {"device_id": "probe-device", "task": "打开设置并进入显示与亮度"},
    )
    run_id = start["run_id"]
    decide_1 = http_post_json(
        f"{base}/api/v1/agent/run/decide",
        {
            "run_id": run_id,
            "device_id": "probe-device",
            "task": "打开设置并进入显示与亮度",
            "screenshot_path": "",
            "window_dump": "",
            "extras": {"step_index": 0},
        },
    )
    decide_2 = http_post_json(
        f"{base}/api/v1/agent/run/decide",
        {
            "run_id": run_id,
            "device_id": "probe-device",
            "task": "打开设置并进入显示与亮度",
            "screenshot_path": "",
            "window_dump": "",
            "extras": {"step_index": 1},
        },
    )
    finish = http_post_json(
        f"{base}/api/v1/agent/run/finish",
        {"run_id": run_id, "trace_id": "agent-server-probe-trace"},
    )

    result = {
        "start": start,
        "decide_1": decide_1,
        "decide_2": decide_2,
        "finish": finish,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
