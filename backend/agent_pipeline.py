from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

try:
    from .context_builder import ContextBuilder
    from .decider import RuleBasedDecider
    from .decision_log import DecisionLogStore
    from .inference import InferenceRequest, create_inference_adapter
    from .memory import ExperienceMemory
    from .metrics import AgentMetrics
    from .models import ActionDecision, AgentRunState, ExperienceRecord, TaskPlan, UIObservation
    from .plan_cache import PlanCache
    from .planner import RuleBasedPlanner
    from .prompt_builder import PromptBuilder
    from .run_audit import RunAudit
    from .simulated_runner import SimulatedRunner
    from .strategy import AgentStrategy
except ImportError:
    from context_builder import ContextBuilder
    from decider import RuleBasedDecider
    from decision_log import DecisionLogStore
    from inference import InferenceRequest, create_inference_adapter
    from memory import ExperienceMemory
    from metrics import AgentMetrics
    from models import ActionDecision, AgentRunState, ExperienceRecord, TaskPlan, UIObservation
    from plan_cache import PlanCache
    from planner import RuleBasedPlanner
    from prompt_builder import PromptBuilder
    from run_audit import RunAudit
    from simulated_runner import SimulatedRunner
    from strategy import AgentStrategy


class AgentPipeline:
    """Owned server-side pipeline for planning, decision, and lightweight memory reuse."""

    def __init__(self, memory_path: Path):
        self.root = memory_path.resolve().parents[1]
        self.inference = create_inference_adapter()
        self.planner = RuleBasedPlanner()
        self.prompt_builder = PromptBuilder()
        self.decider = RuleBasedDecider()
        self.context_builder = ContextBuilder()
        self.strategy = AgentStrategy()
        self.memory = ExperienceMemory(memory_path)
        self.plan_cache = PlanCache(memory_path.with_name(f"{memory_path.stem}_plan_cache.json"))
        self.simulated_runner = SimulatedRunner()
        self.decision_log = DecisionLogStore(memory_path.with_name(f"{memory_path.stem}_decision_log.json"))
        self.runs: Dict[str, AgentRunState] = {}
        self.audits: Dict[str, RunAudit] = {}
        self.metrics = AgentMetrics(started_at=time.time())

    def infer_task(self, observation: UIObservation) -> Dict[str, Any]:
        inference = self.inference.infer(
            InferenceRequest(
                task=observation.task,
                screenshot_path=observation.screenshot_path,
                window_dump=observation.window_dump,
                extras=observation.extras,
            )
        )
        context = self.context_builder.build(observation)
        self.metrics.total_context_bytes_in += len(observation.window_dump.encode("utf-8"))
        self.metrics.total_context_bytes_out += len(context.window_summary.encode("utf-8"))
        return {
            "task": observation.task,
            "context_summary": context.to_dict(),
            "inference": {
                "summary": inference.summary,
                "app_name_hint": inference.app_name_hint,
                "confidence": inference.confidence,
                "metadata": inference.metadata,
            },
            "adapter": self.inference.info(),
        }

    def preview_prompt(self, observation: UIObservation) -> Dict[str, Any]:
        bundle = self.prompt_builder.build(
            observation.task,
            observation.screenshot_path,
            observation.window_dump,
            observation.extras,
        )
        return {
            "task": observation.task,
            "prompt": {
                "system_prompt": bundle.system_prompt,
                "user_prompt": bundle.user_prompt,
                "metadata": bundle.metadata,
            },
            "adapter": self.inference.info(),
        }

    def analyze_task(self, observation: UIObservation) -> Dict[str, Any]:
        inference_payload = self.infer_task(observation)
        plan = self.planner.create_plan(observation.task)
        inference = inference_payload["inference"]
        plan.inference_summary = inference["summary"]
        plan.inference_confidence = inference["confidence"]
        plan.reasoning = f"{plan.reasoning} Inference metadata: {inference['metadata']}"
        return {
            "task": observation.task,
            "context_summary": inference_payload["context_summary"],
            "inference": inference,
            "adapter": inference_payload["adapter"],
            "plan": plan.to_dict(),
            "simulated_queue": self.simulated_runner.build_action_queue(plan),
        }

    def preview_task(self, observation: UIObservation) -> Dict[str, Any]:
        analysis = self.analyze_task(observation)
        preview_state = self._build_preview_state(observation, analysis["plan"])
        decision = self.decider.decide(preview_state, observation)
        return {
            **analysis,
            "preview_decision": decision.to_dict(),
        }

    def preview_decision_sequence(self, observation: UIObservation, budget: int = 3) -> Dict[str, Any]:
        analysis = self.analyze_task(observation)
        preview_state = self._build_preview_state(observation, analysis["plan"])
        decisions = []
        steps = min(max(budget, 1), self.strategy.max_decision_steps)
        for _ in range(steps):
            decision = self.decider.decide(preview_state, observation)
            decisions.append(decision.to_dict())
            if decision.terminal:
                break
        return {
            **analysis,
            "preview_decisions": decisions,
            "preview_finished": preview_state.finished,
        }

    def preview_batch(self, device_id: str, tasks: list[str], budget: int = 3) -> Dict[str, Any]:
        results = []
        for task in tasks:
            observation = UIObservation(device_id=device_id, task=task)
            results.append(self.preview_decision_sequence(observation, budget=budget))
        return {"device_id": device_id, "count": len(results), "results": results}

    def scenario_regression_matrix(self, device_id: str, budget: int = 2) -> Dict[str, Any]:
        tasks_path = self.root / "tasks" / "openharmony_tasks.json"
        task_specs = json.loads(tasks_path.read_text(encoding="utf-8"))
        rows = []
        for spec in task_specs:
            task_text = spec["description"]
            preview = self.preview_decision_sequence(UIObservation(device_id=device_id, task=task_text), budget=budget)
            rows.append(
                {
                    "task_id": spec["id"],
                    "scene": spec["scene"],
                    "description": task_text,
                    "predicted_app": preview["plan"]["app_name"],
                    "first_action": preview["preview_decisions"][0]["action_type"] if preview["preview_decisions"] else "",
                    "decision_count": len(preview["preview_decisions"]),
                    "preview_finished": preview["preview_finished"],
                }
            )
        return {
            "device_id": device_id,
            "task_count": len(rows),
            "rows": rows,
        }

    def _build_preview_state(self, observation: UIObservation, plan_dict: Dict[str, Any]) -> AgentRunState:
        plan = self.planner.create_plan(observation.task)
        plan.reasoning = plan_dict["reasoning"]
        plan.inference_summary = plan_dict["inference_summary"]
        plan.inference_confidence = plan_dict["inference_confidence"]
        return AgentRunState(
            run_id="preview",
            device_id=observation.device_id,
            task=observation.task,
            app_name=plan_dict["app_name"],
            plan=plan,
        )

    def start_run(self, device_id: str, task: str) -> AgentRunState:
        cached_plan = self.plan_cache.get(task)
        if cached_plan is None:
            inference = self.inference.infer(InferenceRequest(task=task))
            plan = self.planner.create_plan(task)
            plan.inference_summary = inference.summary
            plan.inference_confidence = inference.confidence
            plan.reasoning = f"{plan.reasoning} Inference metadata: {inference.metadata}"
            self.plan_cache.put(plan)
        else:
            plan = cached_plan
        run = AgentRunState(
            run_id=str(uuid.uuid4()),
            device_id=device_id,
            task=task,
            app_name=plan.app_name,
            plan=plan,
        )
        self.runs[run.run_id] = run
        self.metrics.total_runs_started += 1
        audit = RunAudit(run.run_id)
        audit.add_event("run_started", {"task": task, "app_name": plan.app_name, "strategy": self.strategy.to_dict()})
        audit.add_event("plan_cached", {"cached": cached_plan is not None})
        self.audits[run.run_id] = audit
        return run

    def decide_next_action(self, run_id: str, observation: UIObservation) -> ActionDecision:
        run = self.runs[run_id]
        if run.decision_count >= self.strategy.max_decision_steps:
            run.finished = True
            self.audits[run_id].add_event(
                "decision_budget_exhausted",
                {"max_decision_steps": self.strategy.max_decision_steps},
            )
            return ActionDecision(
                action_type="finish",
                reasoning=f"Decision budget exhausted at {self.strategy.max_decision_steps} steps.",
                terminal=True,
            )
        context = self.context_builder.build(observation)
        self.metrics.total_context_bytes_in += len(observation.window_dump.encode("utf-8"))
        self.metrics.total_context_bytes_out += len(context.window_summary.encode("utf-8"))
        run.context_summary = context.to_dict()
        memory_hit = self.memory.find_similar(run.task, run.app_name) if self.strategy.enable_memory_reuse else None
        if memory_hit and not run.history:
            sequence = memory_hit.action_sequence
            if sequence:
                step = sequence[0]
                run.history.append({"memory_reused": True, "timestamp": time.time()})
                self.metrics.total_memory_hits += 1
                self.audits[run_id].add_event(
                    "memory_reused",
                    {"trace_id": memory_hit.trace_id, "action_type": step["action_type"]},
                )
                return ActionDecision(
                    action_type=step["action_type"],
                    params=step.get("params", {}),
                    reasoning=f"Reused first cached action from experience memory trace {memory_hit.trace_id}.",
                )
        decision = self.decider.decide(run, observation)
        run.decision_count += 1
        self.metrics.total_decisions += 1
        run.history.append(
            {
                "observation": context.to_dict(),
                "decision": decision.to_dict(),
                "timestamp": time.time(),
            }
        )
        self.audits[run_id].add_event(
            "decision_made",
            {"action_type": decision.action_type, "terminal": decision.terminal, "context": context.to_dict()},
        )
        self.decision_log.append(
            {
                "run_id": run_id,
                "task": run.task,
                "app_name": run.app_name,
                "action_type": decision.action_type,
                "params": decision.params,
                "reasoning": decision.reasoning,
                "terminal": decision.terminal,
                "timestamp": time.time(),
            }
        )
        return decision

    def finish_run(self, run_id: str, trace_id: str):
        run = self.runs.get(run_id)
        if run is None:
            return
        sequence = [item["decision"] for item in run.history if "decision" in item]
        self.memory.add_record(
            ExperienceRecord(
                task=run.task,
                app_name=run.app_name,
                trace_id=trace_id,
                summary=f"Run for {run.task} on {run.app_name}",
                action_sequence=sequence,
            )
        )
        self.audits[run_id].add_event("run_finished", {"trace_id": trace_id, "history_size": len(run.history)})
        self.metrics.total_runs_finished += 1
        del self.runs[run_id]

    def get_audit_summary(self, run_id: str) -> Dict[str, Any] | None:
        audit = self.audits.get(run_id)
        if audit is None:
            return None
        return audit.summary()

    def build_simulated_queue(self, task: str) -> Dict[str, Any]:
        plan = self.plan_cache.get(task)
        if plan is None:
            plan = self.planner.create_plan(task)
            self.plan_cache.put(plan)
        return {
            "task": task,
            "app_name": plan.app_name,
            "strategy": self.strategy.to_dict(),
            "queue": self.simulated_runner.build_action_queue(plan),
        }

    def metrics_summary(self) -> Dict[str, Any]:
        return self.metrics.to_dict()

    def inference_info(self) -> Dict[str, Any]:
        return self.inference.info()
