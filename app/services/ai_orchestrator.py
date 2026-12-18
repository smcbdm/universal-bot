from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class TaskPlan:
    task_type: str
    inputs: dict
    proposed_actions: list[dict]

class Planner(Protocol):
    async def plan(self, instruction: str, context: dict) -> TaskPlan: ...

class SafeOrchestrator:
    """AI output is a proposal. Every external write must pass deterministic policy."""
    def __init__(self, planner: Planner):
        self.planner = planner

    async def prepare(self, instruction: str, context: dict) -> TaskPlan:
        plan = await self.planner.plan(instruction, context)
        if not isinstance(plan, TaskPlan):
            raise TypeError("Planner must return TaskPlan")
        for action in plan.proposed_actions:
            if action.get("kind") in {"publish", "comment", "reaction", "message"}:
                action["requires_policy_gate"] = True
                action["auto_execute"] = False
        return plan
