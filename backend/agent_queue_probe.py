from __future__ import annotations

import json
from pathlib import Path

try:
    from .agent_pipeline import AgentPipeline
except ImportError:
    from agent_pipeline import AgentPipeline


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_queue_probe.json"


def main():
    pipeline = AgentPipeline(ROOT / "backend" / "queue_probe_memory.json")
    result = pipeline.build_simulated_queue("打开时钟并点击底部区域")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
