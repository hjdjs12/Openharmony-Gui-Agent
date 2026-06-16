from __future__ import annotations

import json
from pathlib import Path

try:
    from .agent_pipeline import AgentPipeline
    from .models import UIObservation
except ImportError:
    from agent_pipeline import AgentPipeline
    from models import UIObservation


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_pipeline_probe.json"


def main():
    pipeline = AgentPipeline(ROOT / "backend" / "probe_memory.json")
    run = pipeline.start_run("probe-device", "打开设置并进入显示与亮度")

    decisions = []
    while True:
        observation = UIObservation(
            device_id="probe-device",
            task=run.task,
            screenshot_path="",
            window_dump="",
            extras={"step_index": len(decisions)},
        )
        decision = pipeline.decide_next_action(run.run_id, observation)
        decisions.append(decision.to_dict())
        if decision.terminal:
            break
        if run.finished and run.current_step() is None:
            break

    pipeline.finish_run(run.run_id, "probe-trace-001")

    result = {
        "task": run.task,
        "app_name": run.app_name,
        "plan": run.plan.to_dict(),
        "decisions": decisions,
        "memory_path": str(ROOT / "backend" / "probe_memory.json"),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
