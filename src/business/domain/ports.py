from typing import Protocol, runtime_checkable

from .state import PopupHeadquarterState


@runtime_checkable
class HierarchicalWorkflowEngine(Protocol):
    """팝업 신사업 추진본부 워크플로우의 기본 인터페이스."""

    async def ainvoke(self, state: PopupHeadquarterState) -> PopupHeadquarterState: ...
