from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

from agent_pipeline import AgentPipeline


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "sample_model_service_probe.json"


def main():
    proc = subprocess.Popen(
        ["python", str(ROOT / "backend" / "sample_model_service.py")],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        time.sleep(1)
        os.environ["CSDI_MODEL_ENDPOINT"] = "http://127.0.0.1:9021"
        os.environ["CSDI_MODEL_MODE"] = "openai_compatible"
        os.environ["CSDI_MODEL_NAME"] = "stub-model"
        pipeline = AgentPipeline(ROOT / "backend" / "sample_model_probe_memory.json")
        run = pipeline.start_run("sample-model-device", "打开设置并进入显示与亮度")
        result = {
            "run_id": run.run_id,
            "plan": run.plan.to_dict(),
        }
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
    finally:
        proc.kill()
        proc.wait(timeout=5)


if __name__ == "__main__":
    main()
