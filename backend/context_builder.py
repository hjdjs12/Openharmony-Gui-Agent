from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict

try:
    from .models import UIObservation
except ImportError:
    from models import UIObservation


@dataclass
class ObservationContext:
    device_id: str
    task: str
    screenshot_path: str
    window_summary: str
    focus_window: str
    line_count_before: int
    line_count_after: int
    compression_ratio: float
    screenshot_attached: bool
    extras: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ContextBuilder:
    """Compresses raw observation data into a planner/decider-friendly context."""

    def build(self, observation: UIObservation) -> ObservationContext:
        lines = [line.strip() for line in observation.window_dump.splitlines() if line.strip()]
        kept_lines = lines[:12]
        summary = " | ".join(kept_lines)
        focus_window = next((line for line in lines if "Focus window" in line), "")
        line_count_before = len(lines)
        line_count_after = len(kept_lines)
        compression_ratio = round((line_count_after / line_count_before), 3) if line_count_before else 1.0
        return ObservationContext(
            device_id=observation.device_id,
            task=observation.task,
            screenshot_path=observation.screenshot_path,
            window_summary=summary,
            focus_window=focus_window,
            line_count_before=line_count_before,
            line_count_after=line_count_after,
            compression_ratio=compression_ratio,
            screenshot_attached=bool(observation.screenshot_path),
            extras=observation.extras,
        )
