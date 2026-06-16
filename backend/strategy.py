from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict


@dataclass
class AgentStrategy:
    planner_mode: str = "rule_based"
    inference_mode: str = "rule_based"
    enable_memory_reuse: bool = True
    enable_context_compression: bool = True
    max_decision_steps: int = 12

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
