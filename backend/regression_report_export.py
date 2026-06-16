from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TRACE_ROOT = ROOT / "task_traces"
SOURCE = TRACE_ROOT / "agent_regression_matrix_probe.json"
OUTPUT = ROOT / "backend_regression_report.md"


def build_report_text(payload: dict) -> str:
    lines = [
        "# Backend Regression Report",
        "",
        "This report summarizes the owned server-side regression matrix for canonical OpenHarmony GUI tasks.",
        "",
        f"- Device ID: `{payload['device_id']}`",
        f"- Task count: `{payload['task_count']}`",
        "",
        "| Task ID | Scene | Predicted App | First Action | Decision Count | Preview Finished |",
        "| --- | --- | --- | --- | ---: | --- |",
    ]
    for row in payload["rows"]:
        lines.append(
            f"| {row['task_id']} | {row['scene']} | {row['predicted_app']} | {row['first_action']} | {row['decision_count']} | {row['preview_finished']} |"
        )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- The matrix is generated from the owned `tasks/openharmony_tasks.json` task set.",
            "- Results reflect server-side inference, planning, and bounded decision preview only.",
            "- This report does not claim device-side runtime execution success.",
            "",
        ]
    )
    return "\n".join(lines)


def export_report(payload: dict | None = None) -> Path:
    payload = payload or json.loads(SOURCE.read_text(encoding="utf-8"))
    OUTPUT.write_text(build_report_text(payload), encoding="utf-8")
    return OUTPUT


def main():
    path = export_report()
    print(path)


if __name__ == "__main__":
    main()
