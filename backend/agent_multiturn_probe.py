from __future__ import annotations

import json
from pathlib import Path

from agent_pipeline import AgentPipeline
from models import UIObservation


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_multiturn_probe.json"


def main():
    pipeline = AgentPipeline(ROOT / "backend" / "multiturn_probe_memory.json")
    pipeline.strategy.max_decision_steps = 2
    run = pipeline.start_run("multiturn-device", "打开设置并进入显示与亮度")

    decisions = []
    for index in range(4):
        observation = UIObservation(
            device_id="multiturn-device",
            task=run.task,
            screenshot_path="",
            window_dump=f"Focus window: {65 + index}",
            extras={"step_index": index},
        )
        decision = pipeline.decide_next_action(run.run_id, observation)
        decisions.append(decision.to_dict())
        if decision.terminal:
            break

    audit = pipeline.get_audit_summary(run.run_id)
    result = {
        "strategy": pipeline.strategy.to_dict(),
        "decisions": decisions,
        "audit": audit,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
