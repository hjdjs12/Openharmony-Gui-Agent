from __future__ import annotations

import argparse
import json
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from agent_server import Handler, ThreadingHTTPServer
from openharmony_controller import OpenHarmonyController


ROOT = Path(__file__).resolve().parents[1]
TRACE_ROOT = ROOT / "task_traces" / "csdi_agent_flow"


def http_get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def http_post_json(url: str, body: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for_device(base_url: str, device_id: str, timeout: int = 40) -> dict | None:
    started = time.time()
    while time.time() - started < timeout:
        payload = http_get_json(f"{base_url}/api/v1/agent/devices")
        for item in payload.get("devices", []):
            if item.get("device_id") == device_id:
                return item
        time.sleep(1)
    return None


def wait_for_report(base_url: str, predicate, timeout: int = 40) -> dict | None:
    started = time.time()
    while time.time() - started < timeout:
        payload = http_get_json(f"{base_url}/api/v1/agent/reports")
        reports = payload.get("reports", [])
        for item in reversed(reports):
            if predicate(item):
                return item
        time.sleep(1)
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--device-id", required=True)
    parser.add_argument("--agent-device-id", default="hh-scdayu200")
    args = parser.parse_args()

    TRACE_ROOT.mkdir(parents=True, exist_ok=True)

    server = ThreadingHTTPServer(("0.0.0.0", 9000), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    controller = OpenHarmonyController(device_id=args.device_id)
    controller.start_ability("com.example.csdi_hw", "EntryAbility")
    time.sleep(3)

    base_url = "http://127.0.0.1:9000"
    device = wait_for_device(base_url, args.agent_device_id, timeout=40)
    snapshot_file = TRACE_ROOT / "00_agent_ui.png"
    try:
      controller.screenshot(str(snapshot_file))
    except Exception:
      pass

    result = {
        "device_registered": device is not None,
        "device_record": device,
        "heartbeat_report": None,
        "snapshot_action": None,
        "snapshot_completion": None,
        "timestamp": time.time(),
    }

    if device is not None:
        result["heartbeat_report"] = wait_for_report(
            base_url,
            lambda item: item.get("device_id") == args.agent_device_id and item.get("status") in {"online", "idle", "done"},
            timeout=20,
        )
        result["snapshot_action"] = http_post_json(
            f"{base_url}/api/v1/agent/action",
            {"device_id": args.agent_device_id, "action_type": "capture_snapshot", "params": {}},
        )
        result["snapshot_completion"] = wait_for_report(
            base_url,
            lambda item: item.get("device_id") == args.agent_device_id and item.get("status") in {"done", "unsupported"},
            timeout=30,
        )

    (TRACE_ROOT / "probe_result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))

    server.shutdown()
    server.server_close()


if __name__ == "__main__":
    main()
