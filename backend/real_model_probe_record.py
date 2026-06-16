from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "real_model_probe_record.json"


def main():
    payload = {
        "attempted": True,
        "endpoint": "https://api.horizon1123.top",
        "mode": "openai_compatible",
        "model": "gpt-5.4",
        "status": "network_blocked",
        "error": {
            "type": "URLError",
            "detail": "[WinError 10013] socket access forbidden by local environment",
        },
        "note": "The backend inference adapter was switched to real OpenAI-compatible settings, but the current Windows network environment blocked the outbound socket before an HTTP response was received.",
    }
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
