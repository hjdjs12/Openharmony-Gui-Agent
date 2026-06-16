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
OUTPUT = ROOT / "task_traces" / "backend_benchmark_probe.json"


def timed_get_json(url: str) -> dict:
    started = time.perf_counter()
    with urllib.request.urlopen(url, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return {
        "payload": payload,
        "duration_ms": round((time.perf_counter() - started) * 1000, 3),
    }


def timed_post_json(url: str, body: dict) -> dict:
    started = time.perf_counter()
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return {
        "payload": payload,
        "duration_ms": round((time.perf_counter() - started) * 1000, 3),
    }


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9019), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)

    base = "http://127.0.0.1:9019"
    model_info = timed_get_json(f"{base}/api/v1/agent/model/info")
    start = timed_post_json(f"{base}/api/v1/agent/run/start", {"device_id": "bench-device", "task": "打开设置并进入显示与亮度"})
    run_id = start["payload"]["run_id"]
    decide = timed_post_json(
        f"{base}/api/v1/agent/run/decide",
        {
            "run_id": run_id,
            "device_id": "bench-device",
            "task": "打开设置并进入显示与亮度",
            "window_dump": "",
            "screenshot_path": "",
            "extras": {"phase": "benchmark"},
        },
    )
    metrics = timed_get_json(f"{base}/api/v1/agent/metrics")
    result = {
        "model_info": model_info,
        "start_run": start,
        "decide": decide,
        "metrics": metrics,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
