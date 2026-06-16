from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any, Dict


@dataclass
class AgentMetrics:
    started_at: float
    total_runs_started: int = 0
    total_runs_finished: int = 0
    total_decisions: int = 0
    total_memory_hits: int = 0
    total_context_bytes_in: int = 0
    total_context_bytes_out: int = 0

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["uptime_seconds"] = round(time.time() - self.started_at, 3)
        if self.total_context_bytes_in > 0:
            payload["context_compression_ratio"] = round(self.total_context_bytes_out / self.total_context_bytes_in, 3)
        else:
            payload["context_compression_ratio"] = 1.0
        return payload
