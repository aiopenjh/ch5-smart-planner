from business.domain.service.workflow_service import HierarchicalExecutionResult, HierarchicalWorkflowEngine
from shared.infra.database import DatabaseManager


class LangGraphHierarchicalBusinessEngine(HierarchicalWorkflowEngine):
    def __init__(self, db_manager: DatabaseManager):
        self._db_manager = db_manager

    async def run_popup_project(
        self,
        project_id: str,
        project_vision: str,
    ) -> HierarchicalExecutionResult:
        # TODO: 본부 그래프를 실행하고 하위 팀 결과를 최종 응답에 연결하세요.
        raise NotImplementedError("run_popup_project")
