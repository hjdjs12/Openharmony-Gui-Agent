from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    server_version = "CSDIHWModelStub/0.1"

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            self.send_response(404)
            self.end_headers()
            return
        body = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "summary": "Local sample model selected Settings and suggested a 3-step flow.",
                                "app_name_hint": "Settings",
                                "confidence": 0.92,
                                "metadata": {"mode": "sample_model_service"},
                            }
                        )
                    }
                }
            ]
        }
        payload = json.dumps(body).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt: str, *args):
        return


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 9021), Handler)
    print("Sample model service listening on http://127.0.0.1:9021/v1/chat/completions")
    server.serve_forever()


if __name__ == "__main__":
    main()
