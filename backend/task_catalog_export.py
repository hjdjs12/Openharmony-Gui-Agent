from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TASKS_PATH = ROOT / "tasks" / "openharmony_tasks.json"
OUTPUT = ROOT / "backend_task_catalog.md"


def build_task_catalog_text(tasks: list[dict]) -> str:
    lines = [
        "# Backend Task Catalog",
        "",
        "This document lists the owned canonical OpenHarmony task set exposed by the backend task registry.",
        "",
        "| Task ID | Scene | Description | Step Count |",
        "| --- | --- | --- | ---: |",
    ]
    for task in tasks:
        lines.append(
            f"| {task['id']} | {task['scene']} | {task['description']} | {len(task.get('steps', []))} |"
        )
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- The catalog is generated from `tasks/openharmony_tasks.json`.",
            "- It is intended for backend integration, regression planning, and submission review.",
            "",
        ]
    )
    return "\n".join(lines)


def export_task_catalog(tasks: list[dict] | None = None) -> Path:
    tasks = tasks or json.loads(TASKS_PATH.read_text(encoding="utf-8"))
    OUTPUT.write_text(build_task_catalog_text(tasks), encoding="utf-8")
    return OUTPUT


def main():
    path = export_task_catalog()
    print(path)


if __name__ == "__main__":
    main()
