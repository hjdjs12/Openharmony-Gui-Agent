from __future__ import annotations

import json
import time
from pathlib import Path

try:
    from .agent_pipeline import AgentPipeline
except ImportError:
    from agent_pipeline import AgentPipeline


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_cache_probe.json"


def main():
    memory_path = ROOT / "backend" / "cache_probe_memory.json"
    pipeline = AgentPipeline(memory_path)

    start_1 = time.time()
    run_1 = pipeline.start_run("cache-device", "打开设置并进入显示与亮度")
    first_duration = time.time() - start_1
    pipeline.finish_run(run_1.run_id, "cache-probe-trace-1")

    start_2 = time.time()
    run_2 = pipeline.start_run("cache-device", "打开设置并进入显示与亮度")
    second_duration = time.time() - start_2

    result = {
        "first_run_id": run_1.run_id,
        "second_run_id": run_2.run_id,
        "first_duration_seconds": round(first_duration, 6),
        "second_duration_seconds": round(second_duration, 6),
        "second_plan_reasoning": run_2.plan.reasoning,
        "second_inference_summary": run_2.plan.inference_summary,
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
