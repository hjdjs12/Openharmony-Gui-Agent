from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Dict, List

try:
    from .agent_pipeline import AgentPipeline
    from .models import UIObservation
except ImportError:
    from agent_pipeline import AgentPipeline
    from models import UIObservation


@dataclass
class OrchestratedTask:
    orchestration_id: str
    device_id: str
    task: str
    run_id: str
    queued_actions: List[Dict[str, Any]] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)


class TaskOrchestrator:
    """Converts server-side planning/decision outputs into queued actions."""

    def __init__(self, pipeline: AgentPipeline):
        self.pipeline = pipeline
        self.tasks: Dict[str, OrchestratedTask] = {}

    def submit_task(self, device_id: str, task: str) -> OrchestratedTask:
        run = self.pipeline.start_run(device_id, task)
        orchestration = OrchestratedTask(
            orchestration_id=str(uuid.uuid4()),
            device_id=device_id,
            task=task,
            run_id=run.run_id,
        )
        self.tasks[orchestration.orchestration_id] = orchestration
        return orchestration

    def submit_batch(self, device_id: str, tasks: List[str]) -> List[OrchestratedTask]:
        return [self.submit_task(device_id, task) for task in tasks]

    def plan_next_actions(self, orchestration_id: str, observation: UIObservation, budget: int = 3) -> List[Dict[str, Any]]:
        orchestration = self.tasks[orchestration_id]
        actions: List[Dict[str, Any]] = []
        for _ in range(budget):
            decision = self.pipeline.decide_next_action(orchestration.run_id, observation)
            action_payload = {
                "action_type": decision.action_type,
                "params": decision.params,
                "reasoning": decision.reasoning,
                "terminal": decision.terminal,
            }
            actions.append(action_payload)
            orchestration.queued_actions.append(action_payload)
            if decision.terminal:
                break
        return actions

    def finish(self, orchestration_id: str, trace_id: str):
        orchestration = self.tasks.get(orchestration_id)
        if orchestration is None:
            return
        self.pipeline.finish_run(orchestration.run_id, trace_id)
        del self.tasks[orchestration_id]
