from __future__ import annotations

import json
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

from agent_server import Handler, ThreadingHTTPServer


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_simulation_probe.json"


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9012), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)

    task = urllib.parse.quote("打开时钟并点击底部区域")
    with urllib.request.urlopen(f"http://127.0.0.1:9012/api/v1/agent/run/simulate?task={task}", timeout=10) as response:
        result = json.loads(response.read().decode("utf-8"))

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
