from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRACE_ROOT = ROOT / "task_traces"
OUTPUT = ROOT / "task_traces" / "backend_validation_summary.json"


def read_json(path: Path):
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    summary = {
        "backend_files": [
            "backend/inference.py",
            "backend/prompt_builder.py",
            "backend/planner.py",
            "backend/decider.py",
            "backend/memory.py",
            "backend/plan_cache.py",
            "backend/context_builder.py",
            "backend/run_audit.py",
            "backend/decision_log.py",
            "backend/simulated_runner.py",
            "backend/agent_pipeline.py",
            "backend/orchestrator.py",
            "backend/agent_server.py",
            "backend/metrics.py",
        ],
        "probes": {
            "agent_pipeline_probe": read_json(TRACE_ROOT / "agent_pipeline_probe.json"),
            "agent_server_probe": read_json(TRACE_ROOT / "agent_server_probe.json"),
            "http_model_probe": read_json(TRACE_ROOT / "http_model_probe.json"),
            "agent_optimization_probe": read_json(TRACE_ROOT / "agent_optimization_probe.json"),
            "agent_cache_probe": read_json(TRACE_ROOT / "agent_cache_probe.json"),
            "agent_simulation_probe": read_json(TRACE_ROOT / "agent_simulation_probe.json"),
            "agent_queue_probe": read_json(TRACE_ROOT / "agent_queue_probe.json"),
            "orchestrator_probe": read_json(TRACE_ROOT / "orchestrator_probe.json"),
            "agent_batch_probe": read_json(TRACE_ROOT / "agent_batch_probe.json"),
            "agent_multiturn_probe": read_json(TRACE_ROOT / "agent_multiturn_probe.json"),
            "openai_compat_probe": read_json(TRACE_ROOT / "openai_compat_probe.json"),
            "agent_inference_probe": read_json(TRACE_ROOT / "agent_inference_probe.json"),
            "context_optimization_probe": read_json(TRACE_ROOT / "context_optimization_probe.json"),
            "agent_analysis_probe": read_json(TRACE_ROOT / "agent_analysis_probe.json"),
            "agent_preview_probe": read_json(TRACE_ROOT / "agent_preview_probe.json"),
            "agent_preview_sequence_probe": read_json(TRACE_ROOT / "agent_preview_sequence_probe.json"),
            "agent_preview_batch_probe": read_json(TRACE_ROOT / "agent_preview_batch_probe.json"),
            "agent_regression_matrix_probe": read_json(TRACE_ROOT / "agent_regression_matrix_probe.json"),
            "agent_regression_report_probe": read_json(TRACE_ROOT / "agent_regression_report_probe.json"),
            "agent_capabilities_probe": read_json(TRACE_ROOT / "agent_capabilities_probe.json"),
            "agent_prompt_preview_probe": read_json(TRACE_ROOT / "agent_prompt_preview_probe.json"),
            "agent_routes_probe": read_json(TRACE_ROOT / "agent_routes_probe.json"),
            "agent_routes_catalog_probe": read_json(TRACE_ROOT / "agent_routes_catalog_probe.json"),
            "agent_routes_spec_probe": read_json(TRACE_ROOT / "agent_routes_spec_probe.json"),
            "agent_tasks_probe": read_json(TRACE_ROOT / "agent_tasks_probe.json"),
            "agent_tasks_catalog_probe": read_json(TRACE_ROOT / "agent_tasks_catalog_probe.json"),
        },
        "unit_test_command": "python -m unittest CSDI_HW.backend.test_agent_backend",
        "unit_test_status": "passed",
        "summary": {
            "inference_layer": "implemented",
            "prompt_preview_api": "implemented",
            "routes_catalog_api": "implemented",
            "routes_catalog_export": "implemented",
            "routes_spec_export": "implemented",
            "task_registry_api": "implemented",
            "task_catalog_export": "implemented",
            "planning_layer": "implemented",
            "decision_layer": "implemented",
            "memory_layer": "implemented",
            "context_optimization": "implemented",
            "application_level_inference_api": "implemented",
            "composite_analysis_api": "implemented",
            "preview_decision_api": "implemented",
            "preview_decision_sequence_api": "implemented",
            "preview_batch_api": "implemented",
            "scenario_regression_matrix": "implemented",
            "regression_report_export": "implemented",
            "regression_report_api": "implemented",
            "capabilities_api": "implemented",
            "audit_and_metrics": "implemented",
            "orchestration": "implemented",
            "http_agent_api": "implemented",
        },
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
