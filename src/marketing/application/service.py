from marketing.domain.service.workflow_service import SupervisorExecutionResult, SupervisorWorkflowEngine
from shared.core.logger import get_logger

logger = get_logger(__file__)


class MarketingApplicationService:
    def __init__(self, workflow_engine: SupervisorWorkflowEngine):
        self._workflow_engine = workflow_engine

    async def run_popup_campaign(self, thread_id: str, concept_theme: str) -> SupervisorExecutionResult:
        logger.info("[Marketing] 캠페인 기획 요청: thread=%s", thread_id)
        result = await self._workflow_engine.execute_campaign(thread_id, concept_theme)
        logger.info("[Marketing] 캠페인 기획 종료: thread=%s, status=%s", thread_id, result.status.value)
        return result
