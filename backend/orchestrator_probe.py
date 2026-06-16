from __future__ import annotations

import json
import threading
import time
import urllib.request
from pathlib import Path

from agent_server import Handler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "orchestrator_probe.json"


def post_json(url: str, body: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9014), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)

    base = "http://127.0.0.1:9014"
    start = post_json(f"{base}/api/v1/agent/orchestrate/start", {"device_id": "orc-device", "task": "打开时钟并点击底部区域"})
    orchestration_id = start["orchestration_id"]
    actions = post_json(
        f"{base}/api/v1/agent/orchestrate/decide",
        {
            "orchestration_id": orchestration_id,
            "device_id": "orc-device",
            "task": "打开时钟并点击底部区域",
            "window_dump": "",
            "screenshot_path": "",
            "extras": {"phase": "probe"},
            "budget": 3,
        },
    )
    finish = post_json(f"{base}/api/v1/agent/orchestrate/finish", {"orchestration_id": orchestration_id, "trace_id": "orchestrator-probe-trace"})
    result = {"start": start, "actions": actions, "finish": finish}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
