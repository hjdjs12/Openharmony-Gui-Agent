from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from urllib.request import Request, urlopen

from agent_server import Handler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "context_optimization_probe.json"


def post_json(url: str, body: dict) -> dict:
    req = Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9024), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.3)
    try:
        payload = post_json(
            "http://127.0.0.1:9024/api/v1/agent/context/optimize",
            {
                "device_id": "context-probe-device",
                "task": "打开设置并进入显示与亮度",
                "screenshot_path": "mock://screen.png",
                "window_dump": "\n".join(
                    [
                        "WindowName DisplayId Pid WinId Type Mode",
                        "settings0 0 1234 65 1 1",
                        "SystemUi_StatusBar 0 981 6 2108 102",
                        "Focus window: 65",
                        "Node line 1",
                        "Node line 2",
                        "Node line 3",
                        "Node line 4",
                        "Node line 5",
                        "Node line 6",
                        "Node line 7",
                        "Node line 8",
                        "Node line 9",
                    ]
                ),
                "extras": {"network": "cloud-assisted", "probe": "context_optimization"},
            },
        )
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
