from __future__ import annotations

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    from .agent_pipeline import AgentPipeline
except ImportError:
    from agent_pipeline import AgentPipeline
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "http_model_probe.json"


class StubHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        payload = {
            "summary": "Stub HTTP model selected Settings from provided task.",
            "app_name_hint": "Settings",
            "confidence": 0.87,
            "metadata": {"mode": "http_stub"},
        }
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args):
        return


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9011), StubHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    os.environ["CSDI_MODEL_ENDPOINT"] = "http://127.0.0.1:9011"
    pipeline = AgentPipeline(ROOT / "backend" / "http_probe_memory.json")
    run = pipeline.start_run("http-probe-device", "打开设置并进入显示与亮度")

    result = {
        "run_id": run.run_id,
        "app_name": run.app_name,
        "plan": run.plan.to_dict(),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
