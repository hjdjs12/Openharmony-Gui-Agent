from __future__ import annotations

from typing import Dict, List

try:
    from .models import ActionDecision, TaskPlan
except ImportError:
    from models import ActionDecision, TaskPlan


class SimulatedRunner:
    """Turns a task plan into a simulated action queue for backend-only validation."""

    def build_action_queue(self, plan: TaskPlan) -> List[Dict]:
        queue: List[Dict] = []
        for step in plan.steps:
            queue.append(
                {
                    "step_id": step.step_id,
                    "action_type": step.action_hint,
                    "params": step.params,
                    "description": step.description,
                }
            )
        return queue

    def simulate_decision(self, decision: ActionDecision) -> Dict:
        return {
            "action_type": decision.action_type,
            "params": decision.params,
            "reasoning": decision.reasoning,
            "terminal": decision.terminal,
        }
