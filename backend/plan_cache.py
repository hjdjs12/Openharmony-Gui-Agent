from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Optional

try:
    from .models import TaskPlan
except ImportError:
    from models import TaskPlan


class PlanCache:
    """Caches generated task plans for repeated tasks."""

    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._cache: Dict[str, Dict] = {}
        self._load()

    def _load(self):
        if not self.storage_path.exists():
            return
        self._cache = json.loads(self.storage_path.read_text(encoding="utf-8"))

    def _save(self):
        self.storage_path.write_text(json.dumps(self._cache, ensure_ascii=False, indent=2), encoding="utf-8")

    def get(self, task: str) -> Optional[TaskPlan]:
        item = self._cache.get(task)
        if item is None:
            return None
        try:
            from .models import PlanStep  # local import to avoid cycle
        except ImportError:
            from models import PlanStep
        steps = [PlanStep(**step) for step in item.get("steps", [])]
        return TaskPlan(
            task=item["task"],
            app_name=item["app_name"],
            steps=steps,
            reasoning=item.get("reasoning", ""),
            inference_summary=item.get("inference_summary", ""),
            inference_confidence=item.get("inference_confidence", 0.0),
        )

    def put(self, plan: TaskPlan):
        self._cache[plan.task] = plan.to_dict()
        self._save()
