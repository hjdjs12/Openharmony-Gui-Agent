from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRACE_ROOT = ROOT / "task_traces"
CONTEXT_SOURCE = TRACE_ROOT / "context_optimization_probe.json"
REGRESSION_SOURCE = TRACE_ROOT / "agent_regression_matrix_probe.json"
CAPABILITY_SOURCE = TRACE_ROOT / "backend_capability_report.json"
OUTPUT = ROOT / "backend_optimization_report.md"


def build_optimization_report(context_payload: dict, regression_payload: dict, capability_payload: dict) -> str:
    context = context_payload["context_summary"]
    lines = [
        "# Backend Optimization Report",
        "",
        "This report summarizes the owned server-side cloud-side optimization state for OpenHarmony GUI-Agent validation.",
        "",
        "## Context Compression",
        "",
        f"- Compression ratio: `{context['compression_ratio']}`",
        f"- Input lines: `{context['line_count_before']}`",
        f"- Output lines: `{context['line_count_after']}`",
        f"- Focus window: `{context['focus_window']}`",
        f"- Screenshot attached: `{context['screenshot_attached']}`",
        "",
        "## Regression Coverage",
        "",
        f"- Canonical task count: `{regression_payload['task_count']}`",
        f"- First-action coverage: `{len(regression_payload['rows'])}` tasks previewed",
        "",
        "## Backend Validation",
        "",
        f"- Automated tests: `{capability_payload['automated_test_status']}`",
        "",
        "## Notes",
        "",
        "- The optimization summary is based on owned probe files only.",
        "- It reflects server-side context compression and planning/decision validation, not device-side runtime closure.",
        "",
    ]
    return "\n".join(lines)


def export_optimization_report(
    context_payload: dict | None = None,
    regression_payload: dict | None = None,
    capability_payload: dict | None = None,
) -> Path:
    context_payload = context_payload or json.loads(CONTEXT_SOURCE.read_text(encoding="utf-8"))
    regression_payload = regression_payload or json.loads(REGRESSION_SOURCE.read_text(encoding="utf-8"))
    capability_payload = capability_payload or json.loads(CAPABILITY_SOURCE.read_text(encoding="utf-8"))
    OUTPUT.write_text(
        build_optimization_report(context_payload, regression_payload, capability_payload),
        encoding="utf-8",
    )
    return OUTPUT


def main():
    path = export_optimization_report()
    print(path)


if __name__ == "__main__":
    main()
