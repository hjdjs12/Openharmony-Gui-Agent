from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class UIObservation:
    device_id: str
    task: str
    screenshot_path: str = ""
    window_dump: str = ""
    extras: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PlanStep:
    step_id: str
    description: str
    action_hint: str
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskPlan:
    task: str
    app_name: str
    steps: List[PlanStep] = field(default_factory=list)
    reasoning: str = ""
    inference_summary: str = ""
    inference_confidence: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ActionDecision:
    action_type: str
    params: Dict[str, Any] = field(default_factory=dict)
    reasoning: str = ""
    terminal: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ExperienceRecord:
    task: str
    app_name: str
    trace_id: str
    summary: str
    action_sequence: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AgentRunState:
    run_id: str
    device_id: str
    task: str
    app_name: str
    plan: TaskPlan
    current_step_index: int = 0
    finished: bool = False
    history: List[Dict[str, Any]] = field(default_factory=list)
    last_observation: Optional[UIObservation] = None
    context_summary: Dict[str, Any] = field(default_factory=dict)
    decision_count: int = 0

    def current_step(self) -> Optional[PlanStep]:
        if self.current_step_index < 0 or self.current_step_index >= len(self.plan.steps):
            return None
        return self.plan.steps[self.current_step_index]
