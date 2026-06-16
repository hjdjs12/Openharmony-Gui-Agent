from __future__ import annotations

from typing import Dict, List

try:
    from .models import PlanStep, TaskPlan
except ImportError:
    from models import PlanStep, TaskPlan


class RuleBasedPlanner:
    """Owned planner that converts a task string into a structured task plan."""

    def __init__(self):
        self._templates: Dict[str, Dict] = {
            "settings": {
                "app_name": "Settings",
                "keywords": ["设置", "亮度", "显示", "settings"],
                "steps": [
                    ("launch_settings", "Launch Settings", "start_ability", {"bundle": "com.ohos.settings", "ability": "com.ohos.settings.MainAbility"}),
                    ("open_display", "Open display and brightness", "click", {"x": 349, "y": 588}),
                    ("return", "Return to previous page", "back", {}),
                ],
            },
            "notes": {
                "app_name": "Notes",
                "keywords": ["备忘录", "笔记", "note", "notes"],
                "steps": [
                    ("launch_notes", "Launch Notes", "start_ability", {"bundle": "com.ohos.note", "ability": "MainAbility"}),
                    ("open_note", "Open a note detail", "click", {"x": 252, "y": 547}),
                    ("return", "Return to list", "back", {}),
                ],
            },
            "calculator": {
                "app_name": "Calculator",
                "keywords": ["计算器", "1+2", "calculator", "calc"],
                "steps": [
                    ("launch_calc", "Launch Calculator", "start_ability", {"bundle": "ohos.samples.distributedcalc", "ability": "MainAbility"}),
                    ("tap_one", "Tap one", "click", {"x": 79, "y": 919}),
                    ("tap_plus", "Tap plus", "click", {"x": 498, "y": 1110}),
                    ("tap_two", "Tap two", "click", {"x": 214, "y": 919}),
                    ("tap_equal", "Tap equal", "click", {"x": 640, "y": 966}),
                ],
            },
            "clock": {
                "app_name": "Clock",
                "keywords": ["时钟", "闹钟", "clock"],
                "steps": [
                    ("launch_clock", "Launch Clock", "start_ability", {"bundle": "ohos.samples.etsclock", "ability": "MainAbility"}),
                    ("tap_center", "Tap clock center", "click", {"x": 360, "y": 587}),
                    ("tap_bottom", "Tap bottom area", "click", {"x": 372, "y": 901}),
                ],
            },
            "csdi_agent": {
                "app_name": "CSDI Agent",
                "keywords": ["agent", "代理", "csdi"],
                "steps": [
                    ("launch_agent", "Launch local agent app", "start_ability", {"bundle": "com.example.csdi_hw", "ability": "EntryAbility"}),
                    ("tap_stop", "Tap stop button area", "click", {"x": 456, "y": 543}),
                    ("back", "Return from app", "back", {}),
                ],
            },
        }

    def create_plan(self, task: str) -> TaskPlan:
        lowered = task.lower()
        selected = self._templates["notes"]
        for template in self._templates.values():
            if any(keyword in task or keyword in lowered for keyword in template["keywords"]):
                selected = template
                break

        steps: List[PlanStep] = []
        for index, (step_id, description, action_hint, params) in enumerate(selected["steps"]):
            steps.append(
                PlanStep(
                    step_id=f"{step_id}_{index}",
                    description=description,
                    action_hint=action_hint,
                    params=params,
                )
            )

        return TaskPlan(
            task=task,
            app_name=selected["app_name"],
            steps=steps,
            reasoning=f"Rule-based planner selected {selected['app_name']} template with {len(steps)} steps.",
        )
