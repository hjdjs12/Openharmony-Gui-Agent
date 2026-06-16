from __future__ import annotations

import json
import os
from pathlib import Path

from agent_pipeline import AgentPipeline


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "task_traces" / "real_model_probe.json"


def main():
    os.environ["CSDI_MODEL_ENDPOINT"] = "https://api.horizon1123.top"
    os.environ["CSDI_MODEL_MODE"] = "openai_compatible"
    os.environ["CSDI_MODEL_NAME"] = "gpt-5.4"
    os.environ["CSDI_MODEL_API_KEY"] = "sk-3c990dd737186529b6678b0d9c4dbe724440ed96060a4cc64127e9e7cbf34a2a"

    pipeline = AgentPipeline(ROOT / "backend" / "real_model_probe_memory.json")
    run = pipeline.start_run("real-model-device", "open settings and enter display and brightness")
    result = {
        "run_id": run.run_id,
        "adapter": pipeline.inference_info(),
        "plan": run.plan.to_dict(),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
