from marketing.domain.service.workflow_service import SupervisorExecutionResult, SupervisorWorkflowEngine
from shared.infra.database import DatabaseManager


class LangGraphMarketingSupervisorEngine(SupervisorWorkflowEngine):
    def __init__(self, db_manager: DatabaseManager):
        self._db_manager = db_manager

    async def execute_campaign(
        self,
        thread_id: str,
        concept_theme: str,
    ) -> SupervisorExecutionResult:
        # TODO: 팀장 그래프를 실행하고 최종 결과와 작업 이력을 구분하세요.
        raise NotImplementedError("execute_campaign")
