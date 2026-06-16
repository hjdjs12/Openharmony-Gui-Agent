from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict

try:
    from .prompt_builder import PromptBuilder
except ImportError:
    from prompt_builder import PromptBuilder


@dataclass
class InferenceRequest:
    task: str
    screenshot_path: str = ""
    window_dump: str = ""
    extras: Dict[str, Any] | None = None


@dataclass
class InferenceResponse:
    summary: str
    app_name_hint: str
    confidence: float
    metadata: Dict[str, Any]


class InferenceAdapter:
    """Abstract interface for future LLM/VLM adapters."""

    def infer(self, request: InferenceRequest) -> InferenceResponse:
        raise NotImplementedError

    def info(self) -> Dict[str, Any]:
        raise NotImplementedError


class RuleBasedInferenceAdapter(InferenceAdapter):
    """Owned fallback adapter used when no external model is connected."""

    def infer(self, request: InferenceRequest) -> InferenceResponse:
        lowered = request.task.lower()
        app_name = "Notes"
        if any(keyword in request.task or keyword in lowered for keyword in ["设置", "亮度", "显示", "settings"]):
            app_name = "Settings"
        elif any(keyword in request.task or keyword in lowered for keyword in ["计算器", "1+2", "calculator", "calc"]):
            app_name = "Calculator"
        elif any(keyword in request.task or keyword in lowered for keyword in ["时钟", "闹钟", "clock"]):
            app_name = "Clock"
        elif any(keyword in request.task or keyword in lowered for keyword in ["agent", "代理", "csdi"]):
            app_name = "CSDI Agent"
        return InferenceResponse(
            summary=f"Rule-based inference selected {app_name} from task text.",
            app_name_hint=app_name,
            confidence=0.55,
            metadata={"mode": "rule_based"},
        )

    def info(self) -> Dict[str, Any]:
        return {"adapter": "rule_based", "model": "builtin_rules", "remote": False}


class HttpInferenceAdapter(InferenceAdapter):
    """Simple custom HTTP adapter for structured JSON inference endpoints."""

    def __init__(self, endpoint: str, api_key: str = ""):
        self.endpoint = endpoint
        self.api_key = api_key

    def infer(self, request: InferenceRequest) -> InferenceResponse:
        body = {
            "task": request.task,
            "screenshot_path": request.screenshot_path,
            "window_dump": request.window_dump,
            "extras": request.extras or {},
        }
        req = urllib.request.Request(
            self.endpoint,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                **({"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}),
            },
        )
        with urllib.request.urlopen(req, timeout=15) as response:
            payload = json.loads(response.read().decode("utf-8"))
        return InferenceResponse(
            summary=payload.get("summary", "HTTP inference completed."),
            app_name_hint=payload.get("app_name_hint", "Unknown"),
            confidence=float(payload.get("confidence", 0.5)),
            metadata=payload.get("metadata", {"mode": "http"}),
        )

    def info(self) -> Dict[str, Any]:
        return {"adapter": "http", "endpoint": self.endpoint, "remote": True}


class OpenAICompatibleInferenceAdapter(InferenceAdapter):
    """OpenAI-compatible adapter for `/v1/chat/completions` style endpoints."""

    def __init__(self, endpoint: str, api_key: str = "", model: str = "gpt-4.1-mini"):
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.prompt_builder = PromptBuilder()

    def infer(self, request: InferenceRequest) -> InferenceResponse:
        prompts = self.prompt_builder.build(
            request.task,
            request.screenshot_path,
            request.window_dump,
            request.extras or {},
        )
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": prompts.system_prompt},
                {"role": "user", "content": prompts.user_prompt},
            ],
            "temperature": 0.1,
        }
        req = urllib.request.Request(
            f"{self.endpoint}/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                **({"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}),
            },
        )
        with urllib.request.urlopen(req, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        try:
            parsed = json.loads(content)
        except Exception:
            parsed = {
                "summary": content,
                "app_name_hint": "Unknown",
                "confidence": 0.5,
                "metadata": {"mode": "openai_compatible_raw"},
            }
        return InferenceResponse(
            summary=parsed.get("summary", "OpenAI-compatible inference completed."),
            app_name_hint=parsed.get("app_name_hint", "Unknown"),
            confidence=float(parsed.get("confidence", 0.5)),
            metadata=parsed.get("metadata", {"mode": "openai_compatible"}),
        )

    def info(self) -> Dict[str, Any]:
        return {
            "adapter": "openai_compatible",
            "endpoint": self.endpoint,
            "model": self.model,
            "remote": True,
        }


def create_inference_adapter() -> InferenceAdapter:
    endpoint = os.getenv("CSDI_MODEL_ENDPOINT", "").strip()
    api_key = os.getenv("CSDI_MODEL_API_KEY", "").strip()
    mode = os.getenv("CSDI_MODEL_MODE", "").strip().lower()
    model = os.getenv("CSDI_MODEL_NAME", "gpt-4.1-mini").strip()
    if endpoint and mode == "openai_compatible":
        return OpenAICompatibleInferenceAdapter(endpoint, api_key, model)
    if endpoint:
        return HttpInferenceAdapter(endpoint, api_key)
    return RuleBasedInferenceAdapter()
