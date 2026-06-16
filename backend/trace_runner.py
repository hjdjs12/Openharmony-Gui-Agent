from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Dict, List

try:
    from .openharmony_controller import OpenHarmonyController
except ImportError:
    from openharmony_controller import OpenHarmonyController


ROOT = Path(__file__).resolve().parents[1]
TRACE_ROOT = ROOT / "task_traces"
TASKS_PATH = ROOT / "tasks" / "openharmony_tasks.json"


def load_tasks() -> Dict[str, List[Dict]]:
    payload = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
    return {item["id"]: item["steps"] for item in payload}


class TraceRunner:
    def __init__(self, device_id: str | None = None):
        self.controller = OpenHarmonyController(device_id=device_id)

    def prepare_home(self):
        self.controller.ensure_interactive_foreground()
        self.controller.dismiss_info_popup()
        self.controller.home()
        time.sleep(1)
        self.controller.home()
        time.sleep(1)
        self.controller.dismiss_known_popup()
        self.controller.dismiss_info_popup()

    def _execute_step(self, step: Dict):
        action_type = step["type"]
        if action_type == "click":
            self.controller.click(step["x"], step["y"])
        elif action_type == "long_click":
            self.controller.long_click(step["x"], step["y"])
        elif action_type == "double_click":
            self.controller.double_click(step["x"], step["y"])
        elif action_type == "swipe":
            if "direction" in step:
                self.controller.swipe(step["direction"], step.get("scale", 0.55))
            else:
                self.controller.swipe_with_coords(step["x1"], step["y1"], step["x2"], step["y2"], step.get("velocity", 2000))
        elif action_type == "input":
            self.controller.input_text(step["text"])
        elif action_type == "start_ability":
            self.controller.start_ability(step["bundle"], step["ability"])
        elif action_type == "stop_app":
            self.controller.stop_app(step["bundle"])
        elif action_type == "home":
            self.controller.home()
        elif action_type == "back":
            self.controller.back()
        elif action_type == "power":
            self.controller.power()
        else:
            raise ValueError(f"Unsupported step type: {action_type}")

    def run_task(self, task_id: str, replay: bool = False) -> Path:
        tasks = load_tasks()
        steps = tasks[task_id]
        task_dir = TRACE_ROOT / task_id
        task_dir.mkdir(parents=True, exist_ok=True)

        trace_path = task_dir / "trace.json"
        if replay and trace_path.exists():
            previous = json.loads(trace_path.read_text(encoding="utf-8"))
            started_at = time.time()
            for item in previous:
                self._execute_step(item["action_payload"])
                time.sleep(item["action_payload"].get("sleep", 1))
            replay_report = {
                "task_id": task_id,
                "mode": "replay",
                "step_count": len(previous),
                "duration_seconds": round(time.time() - started_at, 3),
                "timestamp": time.time(),
            }
            (task_dir / "replay_report.json").write_text(
                json.dumps(replay_report, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            return task_dir

        self.prepare_home()
        started_at = time.time()
        trace = []
        for index, step in enumerate(steps):
            self._execute_step(step)
            time.sleep(step.get("sleep", 1))
            screenshot_path = task_dir / f"{index:02d}.png"
            self.controller.screenshot(str(screenshot_path))
            item = {
                "step": index,
                "action": step["name"],
                "action_payload": step,
                "screenshot": str(screenshot_path),
            }
            try:
                item["state"] = self.controller.current_state()
            except Exception as exc:
                item["state_error"] = str(exc)
            trace.append(item)
            trace_path.write_text(json.dumps(trace, ensure_ascii=False, indent=2), encoding="utf-8")
        run_report = {
            "task_id": task_id,
            "mode": "record",
            "step_count": len(trace),
            "duration_seconds": round(time.time() - started_at, 3),
            "timestamp": time.time(),
        }
        (task_dir / "run_report.json").write_text(
            json.dumps(run_report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return task_dir


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--device-id", default=None)
    parser.add_argument("--task", required=True)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()

    runner = TraceRunner(device_id=args.device_id)
    task_dir = runner.run_task(args.task, replay=args.replay)
    print(task_dir)


if __name__ == "__main__":
    main()
