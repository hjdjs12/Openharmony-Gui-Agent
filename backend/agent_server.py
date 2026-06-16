from __future__ import annotations

import json
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import parse_qs, urlparse

try:
    from .agent_pipeline import AgentPipeline
    from .models import UIObservation
    from .orchestrator import TaskOrchestrator
    from .api_catalog_export import export_catalog
    from .api_spec_export import export_spec
    from .optimization_report_export import export_optimization_report
    from .task_catalog_export import export_task_catalog
    from .regression_report_export import export_report
except ImportError:
    from agent_pipeline import AgentPipeline
    from api_catalog_export import export_catalog
    from api_spec_export import export_spec
    from optimization_report_export import export_optimization_report
    from task_catalog_export import export_task_catalog
    from models import UIObservation
    from orchestrator import TaskOrchestrator
    from regression_report_export import export_report


ROOT = Path(__file__).resolve().parents[1]
EXPORT_PATH = ROOT / "backend" / "runtime_state.json"
MEMORY_PATH = ROOT / "backend" / "experience_memory.json"
CAPABILITY_PATH = ROOT / "task_traces" / "backend_capability_report.json"
TASKS_PATH = ROOT / "tasks" / "openharmony_tasks.json"
ROUTES = [
    "/healthz",
    "/api/v1/agent/action",
    "/api/v1/agent/devices",
    "/api/v1/agent/reports",
    "/api/v1/agent/runs",
    "/api/v1/agent/audits",
    "/api/v1/agent/orchestrations",
    "/api/v1/agent/metrics",
    "/api/v1/agent/model/info",
    "/api/v1/agent/capabilities",
    "/api/v1/agent/prompt_preview",
    "/api/v1/agent/infer",
    "/api/v1/agent/context/optimize",
    "/api/v1/agent/analyze",
    "/api/v1/agent/preview",
    "/api/v1/agent/preview_sequence",
    "/api/v1/agent/preview_batch",
    "/api/v1/agent/regression_matrix",
    "/api/v1/agent/regression_report",
    "/api/v1/agent/run/simulate",
    "/api/v1/agent/run/start",
    "/api/v1/agent/run/decide",
    "/api/v1/agent/run/finish",
    "/api/v1/agent/orchestrate/start",
    "/api/v1/agent/orchestrate/batch",
    "/api/v1/agent/orchestrate/decide",
    "/api/v1/agent/orchestrate/finish",
    "/api/v1/agent/orchestrate/enqueue",
]


@dataclass
class DeviceRecord:
    device_id: str
    device_name: str
    bundle_name: str
    platform: str
    transport: str
    capabilities: List[str] = field(default_factory=list)
    last_seen: float = field(default_factory=time.time)
    last_status: str = "registered"
    last_detail: str = ""


@dataclass
class ActionRecord:
    action_id: str
    device_id: str
    action_type: str
    params: Dict[str, Any]
    created_at: float = field(default_factory=time.time)
    delivered: bool = False
    completed: bool = False
    result: Optional[Dict[str, Any]] = None


STATE_LOCK = threading.Lock()
DEVICES: Dict[str, DeviceRecord] = {}
ACTIONS: Dict[str, List[ActionRecord]] = {}
REPORTS: List[Dict[str, Any]] = []
PIPELINE = AgentPipeline(MEMORY_PATH)
ORCHESTRATOR = TaskOrchestrator(PIPELINE)


def export_state():
    payload = {
        "devices": [asdict(item) for item in DEVICES.values()],
        "actions": {
            device_id: [asdict(action) for action in queue]
            for device_id, queue in ACTIONS.items()
        },
        "reports": REPORTS,
        "agent_runs": {
            run_id: {
                "device_id": run.device_id,
                "task": run.task,
                "app_name": run.app_name,
                "current_step_index": run.current_step_index,
                "finished": run.finished,
                "history_size": len(run.history),
                "context_summary": run.context_summary,
            }
            for run_id, run in PIPELINE.runs.items()
        },
        "agent_audits": {
            run_id: PIPELINE.get_audit_summary(run_id)
            for run_id in PIPELINE.audits.keys()
        },
        "orchestrations": {
            orchestration_id: {
                "device_id": item.device_id,
                "task": item.task,
                "run_id": item.run_id,
                "queued_actions": item.queued_actions,
            }
            for orchestration_id, item in ORCHESTRATOR.tasks.items()
        },
        "metrics": PIPELINE.metrics_summary(),
    }
    EXPORT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


class Handler(BaseHTTPRequestHandler):
    server_version = "CSDIHWAgentServer/0.1"

    def _send(self, code: int, payload: Dict[str, Any]):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/healthz":
            self._send(200, {"status": "ok", "devices": len(DEVICES), "actions": sum(len(v) for v in ACTIONS.values())})
            return

        if parsed.path == "/api/v1/agent/action":
            device_id = parse_qs(parsed.query).get("device_id", [""])[0]
            with STATE_LOCK:
                queue = ACTIONS.setdefault(device_id, [])
                for action in queue:
                    if not action.delivered and not action.completed:
                        action.delivered = True
                        export_state()
                        self._send(
                            200,
                            {
                                "actionId": action.action_id,
                                "actionType": action.action_type,
                                "params": action.params,
                            },
                        )
                        return
            self._send(200, {})
            return

        if parsed.path == "/api/v1/agent/devices":
            with STATE_LOCK:
                self._send(200, {"devices": [asdict(item) for item in DEVICES.values()]})
            return

        if parsed.path == "/api/v1/agent/reports":
            with STATE_LOCK:
                self._send(200, {"reports": REPORTS[-100:]})
            return

        if parsed.path == "/api/v1/agent/runs":
            with STATE_LOCK:
                self._send(
                    200,
                    {
                        "runs": {
                            run_id: {
                                "device_id": run.device_id,
                                "task": run.task,
                                "app_name": run.app_name,
                                "current_step_index": run.current_step_index,
                                "finished": run.finished,
                                "context_summary": run.context_summary,
                            }
                            for run_id, run in PIPELINE.runs.items()
                        }
                    },
                )
            return

        if parsed.path == "/api/v1/agent/audits":
            with STATE_LOCK:
                self._send(
                    200,
                    {
                        "audits": {
                            run_id: PIPELINE.get_audit_summary(run_id)
                            for run_id in PIPELINE.audits.keys()
                        }
                    },
                )
            return

        if parsed.path == "/api/v1/agent/orchestrations":
            with STATE_LOCK:
                self._send(
                    200,
                    {
                        "orchestrations": {
                            orchestration_id: {
                                "device_id": item.device_id,
                                "task": item.task,
                                "run_id": item.run_id,
                                "queued_actions": item.queued_actions,
                            }
                            for orchestration_id, item in ORCHESTRATOR.tasks.items()
                        }
                    },
                )
            return

        if parsed.path == "/api/v1/agent/metrics":
            with STATE_LOCK:
                self._send(200, {"metrics": PIPELINE.metrics_summary()})
            return

        if parsed.path == "/api/v1/agent/model/info":
            with STATE_LOCK:
                self._send(200, {"model": PIPELINE.inference_info()})
            return

        if parsed.path == "/api/v1/agent/routes":
            self._send(200, {"ok": True, "routes": ROUTES})
            return

        if parsed.path == "/api/v1/agent/routes/catalog":
            path = export_catalog(ROUTES)
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "catalog_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/routes/spec":
            path = export_spec(ROUTES)
            payload = json.loads(path.read_text(encoding="utf-8"))
            self._send(200, {"ok": True, "spec_path": str(path), "route_count": payload["route_count"]})
            return

        if parsed.path == "/api/v1/agent/capabilities":
            payload = json.loads(CAPABILITY_PATH.read_text(encoding="utf-8"))
            self._send(
                200,
                {
                    "ok": True,
                    "summary": payload.get("summary", {}),
                    "automated_test_status": payload.get("automated_test_status", ""),
                    "backend_modules": payload.get("backend_modules", []),
                },
            )
            return

        if parsed.path == "/api/v1/agent/tasks":
            tasks = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
            self._send(200, {"ok": True, "task_count": len(tasks), "tasks": tasks})
            return

        if parsed.path == "/api/v1/agent/tasks/catalog":
            tasks = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
            path = export_task_catalog(tasks)
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "catalog_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/prompt_preview":
            task = parse_qs(parsed.query).get("task", [""])[0]
            screenshot_path = parse_qs(parsed.query).get("screenshot_path", [""])[0]
            window_dump = parse_qs(parsed.query).get("window_dump", [""])[0]
            observation = UIObservation(
                device_id="query-device",
                task=task,
                screenshot_path=screenshot_path,
                window_dump=window_dump,
            )
            with STATE_LOCK:
                payload = PIPELINE.preview_prompt(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/infer":
            task = parse_qs(parsed.query).get("task", [""])[0]
            observation = UIObservation(device_id="query-device", task=task)
            with STATE_LOCK:
                payload = PIPELINE.infer_task(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/context/optimize":
            task = parse_qs(parsed.query).get("task", [""])[0]
            window_dump = parse_qs(parsed.query).get("window_dump", [""])[0]
            observation = UIObservation(device_id="query-device", task=task, window_dump=window_dump)
            with STATE_LOCK:
                payload = PIPELINE.infer_task(observation)
            self._send(200, {"ok": True, "context_summary": payload["context_summary"], "adapter": payload["adapter"]})
            return

        if parsed.path == "/api/v1/agent/analyze":
            task = parse_qs(parsed.query).get("task", [""])[0]
            window_dump = parse_qs(parsed.query).get("window_dump", [""])[0]
            screenshot_path = parse_qs(parsed.query).get("screenshot_path", [""])[0]
            observation = UIObservation(
                device_id="query-device",
                task=task,
                screenshot_path=screenshot_path,
                window_dump=window_dump,
            )
            with STATE_LOCK:
                payload = PIPELINE.analyze_task(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/preview":
            task = parse_qs(parsed.query).get("task", [""])[0]
            window_dump = parse_qs(parsed.query).get("window_dump", [""])[0]
            screenshot_path = parse_qs(parsed.query).get("screenshot_path", [""])[0]
            observation = UIObservation(
                device_id="query-device",
                task=task,
                screenshot_path=screenshot_path,
                window_dump=window_dump,
            )
            with STATE_LOCK:
                payload = PIPELINE.preview_task(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/preview_sequence":
            task = parse_qs(parsed.query).get("task", [""])[0]
            window_dump = parse_qs(parsed.query).get("window_dump", [""])[0]
            screenshot_path = parse_qs(parsed.query).get("screenshot_path", [""])[0]
            budget = int(parse_qs(parsed.query).get("budget", ["3"])[0])
            observation = UIObservation(
                device_id="query-device",
                task=task,
                screenshot_path=screenshot_path,
                window_dump=window_dump,
            )
            with STATE_LOCK:
                payload = PIPELINE.preview_decision_sequence(observation, budget=budget)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/preview_batch":
            tasks = parse_qs(parsed.query).get("task", [])
            budget = int(parse_qs(parsed.query).get("budget", ["3"])[0])
            with STATE_LOCK:
                payload = PIPELINE.preview_batch("query-device", tasks, budget=budget)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/regression_matrix":
            budget = int(parse_qs(parsed.query).get("budget", ["2"])[0])
            with STATE_LOCK:
                payload = PIPELINE.scenario_regression_matrix("query-device", budget=budget)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/regression_report":
            budget = int(parse_qs(parsed.query).get("budget", ["2"])[0])
            with STATE_LOCK:
                payload = PIPELINE.scenario_regression_matrix("query-device", budget=budget)
                path = export_report(payload)
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "report_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/optimization_report":
            path = export_optimization_report()
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "report_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/run/simulate":
            task = parse_qs(parsed.query).get("task", [""])[0]
            with STATE_LOCK:
                queue = PIPELINE.build_simulated_queue(task)
            self._send(200, {"ok": True, "simulation": queue})
            return

        self._send(404, {"error": "not found"})

    def do_POST(self):
        parsed = urlparse(self.path)
        body = self._read_json()

        if parsed.path == "/api/v1/agent/register":
            with STATE_LOCK:
                DEVICES[body["device_id"]] = DeviceRecord(
                    device_id=body["device_id"],
                    device_name=body.get("device_name", ""),
                    bundle_name=body.get("bundle_name", ""),
                    platform=body.get("platform", "OpenHarmony"),
                    transport=body.get("transport", "http-polling"),
                    capabilities=body.get("capabilities", []),
                )
                ACTIONS.setdefault(body["device_id"], [])
                export_state()
            self._send(200, {"ok": True, "device_id": body["device_id"]})
            return

        if parsed.path == "/api/v1/agent/report":
            with STATE_LOCK:
                device = DEVICES.get(body["device_id"])
                if device:
                    device.last_seen = time.time()
                    device.last_status = body.get("status", "")
                    device.last_detail = body.get("detail", "")
                REPORTS.append(body)
                export_state()
            self._send(200, {"ok": True})
            return

        if parsed.path == "/api/v1/agent/action":
            action = ActionRecord(
                action_id=str(uuid.uuid4()),
                device_id=body["device_id"],
                action_type=body["action_type"],
                params=body.get("params", {}),
            )
            with STATE_LOCK:
                ACTIONS.setdefault(body["device_id"], []).append(action)
                export_state()
            self._send(200, {"ok": True, "action_id": action.action_id})
            return

        if parsed.path == "/api/v1/agent/run/start":
            with STATE_LOCK:
                run = PIPELINE.start_run(body["device_id"], body["task"])
                export_state()
            self._send(
                200,
                {
                    "ok": True,
                    "run_id": run.run_id,
                    "plan": run.plan.to_dict(),
                },
            )
            return

        if parsed.path == "/api/v1/agent/routes":
            self._send(200, {"ok": True, "routes": ROUTES})
            return

        if parsed.path == "/api/v1/agent/routes/catalog":
            path = export_catalog(ROUTES)
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "catalog_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/routes/spec":
            path = export_spec(ROUTES)
            payload = json.loads(path.read_text(encoding="utf-8"))
            self._send(200, {"ok": True, "spec_path": str(path), "route_count": payload["route_count"]})
            return

        if parsed.path == "/api/v1/agent/capabilities":
            payload = json.loads(CAPABILITY_PATH.read_text(encoding="utf-8"))
            self._send(
                200,
                {
                    "ok": True,
                    "summary": payload.get("summary", {}),
                    "automated_test_status": payload.get("automated_test_status", ""),
                    "backend_modules": payload.get("backend_modules", []),
                },
            )
            return

        if parsed.path == "/api/v1/agent/tasks":
            tasks = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
            self._send(200, {"ok": True, "task_count": len(tasks), "tasks": tasks})
            return

        if parsed.path == "/api/v1/agent/tasks/catalog":
            tasks = json.loads(TASKS_PATH.read_text(encoding="utf-8"))
            path = export_task_catalog(tasks)
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "catalog_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/prompt_preview":
            observation = UIObservation(
                device_id=body.get("device_id", ""),
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                payload = PIPELINE.preview_prompt(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/infer":
            observation = UIObservation(
                device_id=body.get("device_id", ""),
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                payload = PIPELINE.infer_task(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/context/optimize":
            observation = UIObservation(
                device_id=body.get("device_id", ""),
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                payload = PIPELINE.infer_task(observation)
            self._send(200, {"ok": True, "context_summary": payload["context_summary"], "adapter": payload["adapter"]})
            return

        if parsed.path == "/api/v1/agent/analyze":
            observation = UIObservation(
                device_id=body.get("device_id", ""),
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                payload = PIPELINE.analyze_task(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/preview":
            observation = UIObservation(
                device_id=body.get("device_id", ""),
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                payload = PIPELINE.preview_task(observation)
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/preview_sequence":
            observation = UIObservation(
                device_id=body.get("device_id", ""),
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                payload = PIPELINE.preview_decision_sequence(observation, budget=int(body.get("budget", 3)))
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/preview_batch":
            with STATE_LOCK:
                payload = PIPELINE.preview_batch(
                    body.get("device_id", ""),
                    body.get("tasks", []),
                    budget=int(body.get("budget", 3)),
                )
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/regression_matrix":
            with STATE_LOCK:
                payload = PIPELINE.scenario_regression_matrix(
                    body.get("device_id", ""),
                    budget=int(body.get("budget", 2)),
                )
            self._send(200, {"ok": True, **payload})
            return

        if parsed.path == "/api/v1/agent/regression_report":
            with STATE_LOCK:
                payload = PIPELINE.scenario_regression_matrix(
                    body.get("device_id", ""),
                    budget=int(body.get("budget", 2)),
                )
                path = export_report(payload)
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "report_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/optimization_report":
            path = export_optimization_report()
            preview = path.read_text(encoding="utf-8").splitlines()[:8]
            self._send(200, {"ok": True, "report_path": str(path), "preview_lines": preview})
            return

        if parsed.path == "/api/v1/agent/run/decide":
            observation = UIObservation(
                device_id=body["device_id"],
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                decision = PIPELINE.decide_next_action(body["run_id"], observation)
                export_state()
            self._send(200, {"ok": True, "decision": decision.to_dict()})
            return

        if parsed.path == "/api/v1/agent/run/finish":
            with STATE_LOCK:
                PIPELINE.finish_run(body["run_id"], body["trace_id"])
                export_state()
            self._send(200, {"ok": True})
            return

        if parsed.path == "/api/v1/agent/orchestrate/start":
            with STATE_LOCK:
                orchestration = ORCHESTRATOR.submit_task(body["device_id"], body["task"])
                export_state()
            self._send(
                200,
                {
                    "ok": True,
                    "orchestration_id": orchestration.orchestration_id,
                    "run_id": orchestration.run_id,
                },
            )
            return

        if parsed.path == "/api/v1/agent/orchestrate/batch":
            with STATE_LOCK:
                tasks = ORCHESTRATOR.submit_batch(body["device_id"], body["tasks"])
                export_state()
            self._send(
                200,
                {
                    "ok": True,
                    "orchestrations": [
                        {
                            "orchestration_id": item.orchestration_id,
                            "run_id": item.run_id,
                            "task": item.task,
                        }
                        for item in tasks
                    ],
                },
            )
            return

        if parsed.path == "/api/v1/agent/orchestrate/decide":
            observation = UIObservation(
                device_id=body["device_id"],
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                actions = ORCHESTRATOR.plan_next_actions(
                    body["orchestration_id"],
                    observation,
                    budget=int(body.get("budget", 3)),
                )
                export_state()
            self._send(200, {"ok": True, "actions": actions})
            return

        if parsed.path == "/api/v1/agent/orchestrate/finish":
            with STATE_LOCK:
                ORCHESTRATOR.finish(body["orchestration_id"], body["trace_id"])
                export_state()
            self._send(200, {"ok": True})
            return

        if parsed.path == "/api/v1/agent/orchestrate/enqueue":
            observation = UIObservation(
                device_id=body["device_id"],
                task=body["task"],
                screenshot_path=body.get("screenshot_path", ""),
                window_dump=body.get("window_dump", ""),
                extras=body.get("extras", {}),
            )
            with STATE_LOCK:
                orchestration = ORCHESTRATOR.submit_task(body["device_id"], body["task"])
                actions = ORCHESTRATOR.plan_next_actions(
                    orchestration.orchestration_id,
                    observation,
                    budget=int(body.get("budget", 3)),
                )
                queued_ids = []
                for item in actions:
                    if item.get("terminal"):
                        continue
                    action = ActionRecord(
                        action_id=str(uuid.uuid4()),
                        device_id=body["device_id"],
                        action_type=item["action_type"],
                        params=item.get("params", {}),
                    )
                    ACTIONS.setdefault(body["device_id"], []).append(action)
                    queued_ids.append(action.action_id)
                export_state()
            self._send(
                200,
                {
                    "ok": True,
                    "orchestration_id": orchestration.orchestration_id,
                    "queued_action_ids": queued_ids,
                    "actions": actions,
                },
            )
            return

        if parsed.path.startswith("/api/v1/agent/action/") and parsed.path.endswith("/complete"):
            action_id = parsed.path.split("/")[-2]
            with STATE_LOCK:
                found = False
                for queue in ACTIONS.values():
                    for action in queue:
                        if action.action_id == action_id:
                            action.completed = True
                            action.result = body
                            found = True
                            break
                    if found:
                        break
                export_state()
            self._send(200, {"ok": found})
            return

        self._send(404, {"error": "not found"})

    def log_message(self, fmt: str, *args):
        return


def main():
    server = ThreadingHTTPServer(("0.0.0.0", 9000), Handler)
    print("CSDI_HW OpenHarmony agent server listening on http://0.0.0.0:9000")
    server.serve_forever()


if __name__ == "__main__":
    main()
