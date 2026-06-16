from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

try:
    from .models import ExperienceRecord
except ImportError:
    from models import ExperienceRecord


class ExperienceMemory:
    """Owned lightweight experience memory with JSON persistence."""

    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._records: List[ExperienceRecord] = []
        self._load()

    def _load(self):
        if not self.storage_path.exists():
            return
        payload = json.loads(self.storage_path.read_text(encoding="utf-8"))
        self._records = [ExperienceRecord(**item) for item in payload]

    def _save(self):
        payload = [record.__dict__ for record in self._records]
        self.storage_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def find_similar(self, task: str, app_name: str) -> Optional[ExperienceRecord]:
        lowered = task.lower()
        for record in reversed(self._records):
            if record.app_name == app_name and (record.task == task or record.task.lower() == lowered):
                return record
        return None

    def add_record(self, record: ExperienceRecord):
        self._records.append(record)
        self._save()
