from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "backend_api_catalog.md"


def build_catalog_text(routes: list[str]) -> str:
    lines = [
        "# Backend API Catalog",
        "",
        "This document lists the owned server-side HTTP endpoints exposed by `CSDI_HW/backend/agent_server.py`.",
        "",
        "| Route |",
        "| --- |",
    ]
    for route in routes:
        lines.append(f"| `{route}` |")
    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- The catalog is generated from the owned backend route registry.",
            "- It is intended for integration, testing, and submission review.",
            "",
        ]
    )
    return "\n".join(lines)


def export_catalog(routes: list[str]) -> Path:
    OUTPUT.write_text(build_catalog_text(routes), encoding="utf-8")
    return OUTPUT


def main():
    from agent_server import ROUTES

    path = export_catalog(ROUTES)
    print(path)


if __name__ == "__main__":
    main()
