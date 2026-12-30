from typing import Protocol, runtime_checkable

from .state import MarketingTeamState


@runtime_checkable
class SupervisorWorkflowEngine(Protocol):
    """팝업스토어 바이럴 마케팅팀 워크플로우의 기본 인터페이스."""

    async def ainvoke(self, state: MarketingTeamState) -> MarketingTeamState: ...
