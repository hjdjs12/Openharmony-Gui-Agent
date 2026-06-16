from __future__ import annotations

import json
import threading
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

try:
    from .agent_pipeline import AgentPipeline
    from .agent_server import Handler, ThreadingHTTPServer
    from .inference import OpenAICompatibleInferenceAdapter, InferenceRequest, RuleBasedInferenceAdapter
    from .models import UIObservation
    from .orchestrator import TaskOrchestrator
    from .prompt_builder import PromptBuilder
except ImportError:
    from agent_pipeline import AgentPipeline
    from agent_server import Handler, ThreadingHTTPServer
    from inference import OpenAICompatibleInferenceAdapter, InferenceRequest, RuleBasedInferenceAdapter
    from models import UIObservation
    from orchestrator import TaskOrchestrator
    from prompt_builder import PromptBuilder


ROOT = Path(__file__).resolve().parents[1]


def post_json(url: str, body: dict) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


class TestRuleBasedInference(unittest.TestCase):
    def test_inference_selects_settings(self):
        adapter = RuleBasedInferenceAdapter()
        result = adapter.infer(InferenceRequest(task="open settings and enter display and brightness"))
        self.assertEqual(result.app_name_hint, "Settings")
        self.assertGreater(result.confidence, 0)


class TestPromptBuilder(unittest.TestCase):
    def test_prompt_builder_contains_task(self):
        bundle = PromptBuilder().build(
            "open settings and enter display and brightness",
            "mock://screen.png",
            "Focus window: 65",
            {"phase": "test"},
        )
        self.assertIn("open settings and enter display and brightness", bundle.user_prompt)
        self.assertIn("OpenHarmony GUI-Agent planner", bundle.system_prompt)


class TestHttpCompatibleInference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class StubHandler(Handler):
            def do_POST(self_inner):
                payload = {
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps(
                                    {
                                        "summary": "Stub selected Notes",
                                        "app_name_hint": "Notes",
                                        "confidence": 0.88,
                                        "metadata": {"mode": "openai_compatible_stub"},
                                    }
                                )
                            }
                        }
                    ]
                }
                body = json.dumps(payload).encode("utf-8")
                self_inner.send_response(200)
                self_inner.send_header("Content-Type", "application/json")
                self_inner.send_header("Content-Length", str(len(body)))
                self_inner.end_headers()
                self_inner.wfile.write(body)

            def log_message(self_inner, fmt: str, *args):
                return

        cls.server = ThreadingHTTPServer(("127.0.0.1", 9018), StubHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.2)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_openai_compatible_adapter(self):
        adapter = OpenAICompatibleInferenceAdapter("http://127.0.0.1:9018", model="stub-model")
        result = None
        last_error = None
        for _ in range(2):
            try:
                result = adapter.infer(InferenceRequest(task="open notes and inspect one note"))
                break
            except (urllib.error.URLError, ConnectionAbortedError, ConnectionResetError) as exc:
                last_error = exc
                time.sleep(0.2)
        if result is None:
            raise last_error
        self.assertEqual(result.app_name_hint, "Notes")
        self.assertGreater(result.confidence, 0.5)


class TestAgentPipeline(unittest.TestCase):
    def test_pipeline_plan_decide_and_memory(self):
        memory_path = ROOT / "backend" / "unit_test_memory.json"
        if memory_path.exists():
            memory_path.unlink()
        pipeline = AgentPipeline(memory_path)
        run = pipeline.start_run("test-device", "open notes and inspect one note")
        self.assertEqual(run.app_name, "Notes")
        observation = UIObservation(device_id="test-device", task=run.task, extras={"step": 0})
        decision = pipeline.decide_next_action(run.run_id, observation)
        self.assertEqual(decision.action_type, "start_ability")
        pipeline.finish_run(run.run_id, "trace-001")
        self.assertIsNone(pipeline.runs.get(run.run_id))


class TestAgentServerApis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 9013), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_run_start_and_decide(self):
        base = "http://127.0.0.1:9013"
        start = post_json(
            f"{base}/api/v1/agent/run/start",
            {"device_id": "api-device", "task": "open settings and enter display and brightness"},
        )
        self.assertTrue(start["ok"])
        run_id = start["run_id"]
        decision = post_json(
            f"{base}/api/v1/agent/run/decide",
            {
                "run_id": run_id,
                "device_id": "api-device",
                "task": "open settings and enter display and brightness",
                "screenshot_path": "",
                "window_dump": "",
                "extras": {"step_index": 0},
            },
        )
        self.assertTrue(decision["ok"])
        self.assertIn("action_type", decision["decision"])
        runs = get_json(f"{base}/api/v1/agent/runs")
        self.assertIn(run_id, runs["runs"])
        audits = get_json(f"{base}/api/v1/agent/audits")
        self.assertIn(run_id, audits["audits"])

    def test_run_simulate(self):
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/run/simulate?task=open%20clock")
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["simulation"]["app_name"], "Clock")

    def test_metrics_endpoint(self):
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/metrics")
        self.assertIn("metrics", payload)

    def test_model_info_endpoint(self):
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/model/info")
        self.assertIn("model", payload)

    def test_routes_endpoint(self):
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/routes")
        self.assertTrue(payload["ok"])
        self.assertIn("/api/v1/agent/prompt_preview", payload["routes"])
        self.assertIn("/api/v1/agent/regression_report", payload["routes"])

    def test_routes_catalog_endpoint(self):
        catalog_path = ROOT / "backend_api_catalog.md"
        if catalog_path.exists():
            catalog_path.unlink()
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/routes/catalog")
        self.assertTrue(payload["ok"])
        self.assertTrue(catalog_path.exists())
        text = catalog_path.read_text(encoding="utf-8")
        self.assertIn("Backend API Catalog", text)
        self.assertIn("/api/v1/agent/prompt_preview", text)

    def test_routes_spec_endpoint(self):
        spec_path = ROOT / "backend_api_spec.json"
        if spec_path.exists():
            spec_path.unlink()
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/routes/spec")
        self.assertTrue(payload["ok"])
        self.assertTrue(spec_path.exists())
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        self.assertGreaterEqual(spec["route_count"], 10)
        paths = {item["path"] for item in spec["routes"]}
        self.assertIn("/api/v1/agent/prompt_preview", paths)

    def test_capabilities_endpoint(self):
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/capabilities")
        self.assertTrue(payload["ok"])
        self.assertIn("task_planner", payload["summary"])
        self.assertIn("passed", payload["automated_test_status"])
        self.assertIn("backend/agent_server.py", payload["backend_modules"])

    def test_tasks_endpoint(self):
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/tasks")
        self.assertTrue(payload["ok"])
        self.assertGreaterEqual(payload["task_count"], 6)
        task_ids = {item["id"] for item in payload["tasks"]}
        self.assertIn("settings_brightness", task_ids)
        self.assertIn("clock_launch", task_ids)

    def test_tasks_catalog_endpoint(self):
        catalog_path = ROOT / "backend_task_catalog.md"
        if catalog_path.exists():
            catalog_path.unlink()
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/tasks/catalog")
        self.assertTrue(payload["ok"])
        self.assertTrue(catalog_path.exists())
        text = catalog_path.read_text(encoding="utf-8")
        self.assertIn("Backend Task Catalog", text)
        self.assertIn("settings_brightness", text)

    def test_prompt_preview_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/prompt_preview",
            {
                "device_id": "prompt-device",
                "task": "open settings and enter display and brightness",
                "screenshot_path": "mock://screen.png",
                "window_dump": "Focus window: SettingsMainAbility",
                "extras": {"phase": "prompt_test"},
            },
        )
        self.assertTrue(payload["ok"])
        self.assertIn("system_prompt", payload["prompt"])
        self.assertIn("OpenHarmony GUI-Agent planner", payload["prompt"]["system_prompt"])
        self.assertIn("Task: open settings and enter display and brightness", payload["prompt"]["user_prompt"])

    def test_infer_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/infer",
            {
                "device_id": "infer-device",
                "task": "open settings and enter display and brightness",
                "window_dump": "Focus window: SettingsMainAbility",
                "extras": {"phase": "application_test"},
            },
        )
        self.assertTrue(payload["ok"])
        self.assertIn("inference", payload)
        self.assertIn("adapter", payload)
        self.assertEqual(payload["inference"]["app_name_hint"], "Settings")
        self.assertIn("window_summary", payload["context_summary"])

    def test_context_optimize_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/context/optimize",
            {
                "device_id": "opt-device",
                "task": "open settings and enter display and brightness",
                "screenshot_path": "mock://screen.png",
                "window_dump": "\n".join(
                    [
                        "WindowName DisplayId Pid WinId Type Mode",
                        "settings0 0 1234 65 1 1",
                        "SystemUi_StatusBar 0 981 6 2108 102",
                        "Focus window: 65",
                        "Decor overlay line 1",
                        "Decor overlay line 2",
                    ]
                ),
                "extras": {"network": "cloud-assisted"},
            },
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["context_summary"]["focus_window"], "Focus window: 65")
        self.assertTrue(payload["context_summary"]["screenshot_attached"])
        self.assertGreaterEqual(
            payload["context_summary"]["line_count_before"],
            payload["context_summary"]["line_count_after"],
        )
        self.assertLessEqual(payload["context_summary"]["compression_ratio"], 1.0)

    def test_analyze_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/analyze",
            {
                "device_id": "analyze-device",
                "task": "open clock and tap bottom area",
                "screenshot_path": "mock://clock.png",
                "window_dump": "WindowName DisplayId Pid WinId Type Mode\nclock0 0 1234 65 1 1\nFocus window: 65",
                "extras": {"phase": "analysis_test"},
            },
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["inference"]["app_name_hint"], "Clock")
        self.assertEqual(payload["plan"]["app_name"], "Clock")
        self.assertGreaterEqual(len(payload["simulated_queue"]), 1)
        self.assertEqual(payload["simulated_queue"][0]["action_type"], "start_ability")

    def test_preview_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/preview",
            {
                "device_id": "preview-device",
                "task": "open settings and enter display and brightness",
                "screenshot_path": "mock://settings.png",
                "window_dump": "WindowName DisplayId Pid WinId Type Mode\nsettings0 0 1234 65 1 1\nFocus window: 65",
                "extras": {"phase": "preview_test"},
            },
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["inference"]["app_name_hint"], "Settings")
        self.assertEqual(payload["plan"]["app_name"], "Settings")
        self.assertEqual(payload["preview_decision"]["action_type"], "start_ability")
        self.assertGreaterEqual(len(payload["simulated_queue"]), 1)

    def test_preview_sequence_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/preview_sequence",
            {
                "device_id": "preview-seq-device",
                "task": "open clock and tap bottom area",
                "screenshot_path": "mock://clock.png",
                "window_dump": "WindowName DisplayId Pid WinId Type Mode\nclock0 0 1234 65 1 1\nFocus window: 65",
                "extras": {"phase": "preview_sequence_test"},
                "budget": 3,
            },
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["plan"]["app_name"], "Clock")
        self.assertGreaterEqual(len(payload["preview_decisions"]), 2)
        self.assertEqual(payload["preview_decisions"][0]["action_type"], "start_ability")
        self.assertEqual(payload["preview_decisions"][1]["action_type"], "click")
        self.assertTrue(payload["preview_finished"])

    def test_preview_batch_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/preview_batch",
            {
                "device_id": "preview-batch-device",
                "tasks": [
                    "open settings and enter display and brightness",
                    "open notes and inspect one note",
                    "open clock and tap bottom area",
                ],
                "budget": 2,
            },
        )
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["count"], 3)
        app_names = [item["plan"]["app_name"] for item in payload["results"]]
        self.assertEqual(app_names, ["Settings", "Notes", "Clock"])
        self.assertEqual(payload["results"][0]["preview_decisions"][0]["action_type"], "start_ability")

    def test_regression_matrix_endpoint(self):
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/regression_matrix",
            {
                "device_id": "matrix-device",
                "budget": 2,
            },
        )
        self.assertTrue(payload["ok"])
        self.assertGreaterEqual(payload["task_count"], 6)
        row_ids = {row["task_id"] for row in payload["rows"]}
        self.assertIn("settings_brightness", row_ids)
        self.assertIn("calculator_compute", row_ids)
        self.assertIn("clock_launch", row_ids)

    def test_regression_report_export(self):
        report_path = ROOT / "backend_regression_report.md"
        if report_path.exists():
            report_path.unlink()
        payload = post_json(
            "http://127.0.0.1:9013/api/v1/agent/regression_report",
            {
                "device_id": "matrix-export-device",
                "budget": 2,
            },
        )
        self.assertTrue(payload["ok"])
        self.assertTrue(report_path.exists())
        text = report_path.read_text(encoding="utf-8")
        self.assertIn("Backend Regression Report", text)
        self.assertIn("settings_brightness", text)
        self.assertTrue(payload["preview_lines"])

    def test_optimization_report_endpoint(self):
        report_path = ROOT / "backend_optimization_report.md"
        if report_path.exists():
            report_path.unlink()
        payload = get_json("http://127.0.0.1:9013/api/v1/agent/optimization_report")
        self.assertTrue(payload["ok"])
        self.assertTrue(report_path.exists())
        text = report_path.read_text(encoding="utf-8")
        self.assertIn("Backend Optimization Report", text)
        self.assertIn("Compression ratio", text)

    def test_batch_orchestration(self):
        base = "http://127.0.0.1:9013"
        batch = post_json(
            f"{base}/api/v1/agent/orchestrate/batch",
            {
                "device_id": "batch-device",
                "tasks": [
                    "open settings and enter display and brightness",
                    "open notes and inspect one note",
                ],
            },
        )
        self.assertTrue(batch["ok"])
        self.assertEqual(len(batch["orchestrations"]), 2)


class TestOrchestrator(unittest.TestCase):
    def test_orchestrator_builds_action_list(self):
        pipeline = AgentPipeline(ROOT / "backend" / "orchestrator_test_memory.json")
        orchestrator = TaskOrchestrator(pipeline)
        orchestration = orchestrator.submit_task("orc-device", "open clock and tap bottom area")
        actions = orchestrator.plan_next_actions(
            orchestration.orchestration_id,
            UIObservation(device_id="orc-device", task="open clock and tap bottom area", extras={"step": 0}),
            budget=3,
        )
        self.assertGreaterEqual(len(actions), 1)
        self.assertEqual(actions[0]["action_type"], "start_ability")


if __name__ == "__main__":
    unittest.main()
