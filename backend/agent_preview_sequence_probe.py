from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from urllib.request import Request, urlopen

from agent_server import Handler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_preview_sequence_probe.json"


def post_json(url: str, body: dict) -> dict:
    req = Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9027), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.3)
    try:
        payload = post_json(
            "http://127.0.0.1:9027/api/v1/agent/preview_sequence",
            {
                "device_id": "preview-sequence-probe-device",
                "task": "open clock and tap bottom area",
                "screenshot_path": "mock://clock.png",
                "window_dump": "WindowName DisplayId Pid WinId Type Mode\nclock0 0 1234 65 1 1\nFocus window: 65",
                "extras": {"probe": "preview_sequence_flow"},
                "budget": 3,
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
