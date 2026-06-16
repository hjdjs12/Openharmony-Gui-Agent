from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class PromptBundle:
    system_prompt: str
    user_prompt: str
    metadata: Dict[str, Any]


class PromptBuilder:
    """Builds structured prompts for external model inference services."""

    def build(self, task: str, screenshot_path: str = "", window_dump: str = "", extras: Dict[str, Any] | None = None) -> PromptBundle:
        extras = extras or {}
        system_prompt = (
            "You are an OpenHarmony GUI-Agent planner. "
            "Infer the target app and the next GUI action sequence from the user task and UI context. "
            "Return compact structured JSON."
        )
        user_prompt = (
            f"Task: {task}\n"
            f"Screenshot: {screenshot_path or '<none>'}\n"
            f"Window dump: {window_dump or '<none>'}\n"
            f"Extras: {extras}"
        )
        return PromptBundle(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            metadata={"task": task, "has_screenshot": bool(screenshot_path), "has_window_dump": bool(window_dump)},
        )
