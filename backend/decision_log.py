from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


class DecisionLogStore:
    """Persists decision logs for server-side runs."""

    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.storage_path.exists():
            self.storage_path.write_text("[]", encoding="utf-8")

    def append(self, record: Dict[str, Any]):
        payload: List[Dict[str, Any]] = json.loads(self.storage_path.read_text(encoding="utf-8"))
        payload.append(record)
        self.storage_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
