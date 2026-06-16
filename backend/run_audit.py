from __future__ import annotations

import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List


@dataclass
class RunAuditEvent:
    kind: str
    timestamp: float
    payload: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RunAudit:
    run_id: str
    events: List[RunAuditEvent] = field(default_factory=list)
    started_at: float = field(default_factory=time.time)

    def add_event(self, kind: str, payload: Dict[str, Any] | None = None):
        self.events.append(RunAuditEvent(kind=kind, timestamp=time.time(), payload=payload or {}))

    def summary(self) -> Dict[str, Any]:
        return {
            "run_id": self.run_id,
            "started_at": self.started_at,
            "duration_seconds": round(time.time() - self.started_at, 3),
            "event_count": len(self.events),
            "events": [asdict(event) for event in self.events],
        }
