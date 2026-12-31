from business.domain.service.workflow_service import HierarchicalExecutionResult, HierarchicalWorkflowEngine
from shared.core.logger import get_logger

logger = get_logger(__file__)


class BusinessApplicationService:
    def __init__(self, workflow_engine: HierarchicalWorkflowEngine):
        self._workflow_engine = workflow_engine

    async def execute_popup_project(self, project_id: str, project_vision: str) -> HierarchicalExecutionResult:
        logger.info("[Business] 신사업 프로젝트 요청: project_id=%s", project_id)
        result = await self._workflow_engine.run_popup_project(project_id, project_vision)
        logger.info("[Business] 신사업 프로젝트 종료: project_id=%s, status=%s", project_id, result.status.value)
        return result
