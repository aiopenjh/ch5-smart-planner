from business.domain.service.workflow_service import HierarchicalExecutionResult, HierarchicalWorkflowEngine
from shared.core.exceptions import SharedException


class BusinessApplicationService:
    def __init__(self, workflow_engine: HierarchicalWorkflowEngine):
        self._workflow_engine = workflow_engine

    async def execute_popup_project(self, project_id: str, project_vision: str) -> HierarchicalExecutionResult:
        # TODO: 사업 목표와 프로젝트 ID를 엔진에 전달하고 결과를 반환하세요.
        raise SharedException("신사업 기획 실습 전입니다.", status_code=501, error_code="NOT_IMPLEMENTED")
