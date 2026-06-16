from __future__ import annotations

try:
    from .models import ActionDecision, AgentRunState, UIObservation
except ImportError:
    from models import ActionDecision, AgentRunState, UIObservation


class RuleBasedDecider:
    """Owned action decider that walks through a prepared plan."""

    def decide(self, state: AgentRunState, observation: UIObservation) -> ActionDecision:
        state.last_observation = observation
        step = state.current_step()
        if step is None:
            state.finished = True
            return ActionDecision(action_type="finish", reasoning="No more steps left.", terminal=True)

        action = ActionDecision(
            action_type=step.action_hint,
            params=step.params,
            reasoning=f"Executing step {state.current_step_index + 1}/{len(state.plan.steps)}: {step.description}",
            terminal=False,
        )
        state.current_step_index += 1
        if state.current_step_index >= len(state.plan.steps):
            state.finished = True
        return action
