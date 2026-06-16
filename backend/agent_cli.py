from __future__ import annotations

import argparse
import json
import threading
import time
import urllib.request

from agent_server import Handler, ThreadingHTTPServer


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
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=9020)
    parser.add_argument("--task", default="打开设置并进入显示与亮度")
    parser.add_argument("--device-id", default="cli-device")
    args = parser.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)

    base = f"http://127.0.0.1:{args.port}"
    register = post_json(
        f"{base}/api/v1/agent/register",
        {
            "device_id": args.device_id,
            "device_name": args.device_id,
            "bundle_name": "com.example.csdi_hw",
            "platform": "OpenHarmony",
            "transport": "http-polling",
            "capabilities": ["poll_action"],
        },
    )
    orchestration = post_json(
        f"{base}/api/v1/agent/orchestrate/enqueue",
        {
            "device_id": args.device_id,
            "task": args.task,
            "window_dump": "",
            "screenshot_path": "",
            "extras": {"source": "agent_cli"},
            "budget": 3,
        },
    )
    next_action = get_json(f"{base}/api/v1/agent/action?device_id={args.device_id}")
    metrics = get_json(f"{base}/api/v1/agent/metrics")

    result = {
        "register": register,
        "orchestration": orchestration,
        "next_action": next_action,
        "metrics": metrics,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
