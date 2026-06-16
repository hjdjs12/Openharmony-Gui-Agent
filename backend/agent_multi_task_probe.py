from __future__ import annotations

import json
from pathlib import Path

from agent_pipeline import AgentPipeline


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "agent_multi_task_probe.json"


def main():
    tasks = [
        "打开设置并进入显示与亮度",
        "打开备忘录并查看一条笔记",
        "打开计算器并计算 1+2",
        "打开时钟并点击底部区域",
        "打开 CSDI agent 并点击 stop",
    ]
    pipeline = AgentPipeline(ROOT / "backend" / "multi_task_probe_memory.json")
    result = []
    for task in tasks:
        queue = pipeline.build_simulated_queue(task)
        result.append(queue)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
