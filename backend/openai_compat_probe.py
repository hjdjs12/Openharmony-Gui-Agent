from __future__ import annotations

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    from .agent_pipeline import AgentPipeline
except ImportError:
    from agent_pipeline import AgentPipeline


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "openai_compat_probe.json"


class StubOpenAIHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        payload = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "summary": "OpenAI-compatible stub selected Notes.",
                                "app_name_hint": "Notes",
                                "confidence": 0.91,
                                "metadata": {"mode": "openai_compatible_stub"},
                            }
                        )
                    }
                }
            ]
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
    server = ThreadingHTTPServer(("127.0.0.1", 9017), StubOpenAIHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    os.environ["CSDI_MODEL_ENDPOINT"] = "http://127.0.0.1:9017"
    os.environ["CSDI_MODEL_MODE"] = "openai_compatible"
    os.environ["CSDI_MODEL_NAME"] = "stub-model"
    pipeline = AgentPipeline(ROOT / "backend" / "openai_probe_memory.json")
    run = pipeline.start_run("openai-device", "打开备忘录并查看一条笔记")
    result = {
        "run_id": run.run_id,
        "plan": run.plan.to_dict(),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
