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
OUTPUT = ROOT / "task_traces" / "agent_optimization_probe.json"


def main():
    pipeline = AgentPipeline(ROOT / "backend" / "optimization_probe_memory.json")
    run = pipeline.start_run("opt-device", "打开设置并进入显示与亮度")
    observation = UIObservation(
        device_id="opt-device",
        task=run.task,
        screenshot_path="mock://screen.png",
        window_dump="""
WindowName           DisplayId Pid     WinId Type Mode
settings0            0         1234    65    1    1
SystemUi_StatusBar   0         981     6     2108 102
Focus window: 65
""".strip(),
        extras={"retry": 0, "network": "local"},
    )
    decision = pipeline.decide_next_action(run.run_id, observation)
    audit = pipeline.get_audit_summary(run.run_id)
    result = {
        "plan": run.plan.to_dict(),
        "context_summary": run.context_summary,
        "decision": decision.to_dict(),
        "audit": audit,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
