from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "backend_api_spec.json"


def build_spec(routes: list[str]) -> dict:
    return {
        "title": "CSDI_HW Backend API Spec",
        "version": "0.1",
        "route_count": len(routes),
        "routes": [
            {
                "path": route,
                "method": "GET/POST",
                "owned": True,
            }
            for route in routes
        ],
    }


def export_spec(routes: list[str]) -> Path:
    OUTPUT.write_text(json.dumps(build_spec(routes), ensure_ascii=False, indent=2), encoding="utf-8")
    return OUTPUT


def main():
    from agent_server import ROUTES

    path = export_spec(ROUTES)
    print(path)


if __name__ == "__main__":
    main()
