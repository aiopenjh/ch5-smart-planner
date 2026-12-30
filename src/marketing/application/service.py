from marketing.domain.service.workflow_service import SupervisorExecutionResult, SupervisorWorkflowEngine
from shared.core.exceptions import SharedException


class MarketingApplicationService:
    def __init__(self, workflow_engine: SupervisorWorkflowEngine):
        self._workflow_engine = workflow_engine

    async def run_popup_campaign(self, thread_id: str, concept_theme: str) -> SupervisorExecutionResult:
        # TODO: 캠페인 주제와 스레드를 엔진에 전달하고 결과를 반환하세요.
        raise SharedException("마케팅 캠페인 실습 전입니다.", status_code=501, error_code="NOT_IMPLEMENTED")
