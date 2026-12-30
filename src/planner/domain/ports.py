from typing import Protocol, runtime_checkable

from .state import PlannerState


@runtime_checkable
class PlannerWorkflowEngine(Protocol):
    """스마트 여행 플래너 워크플로우의 기본 인터페이스."""

    async def ainvoke(self, state: PlannerState) -> PlannerState: ...
