from planner.domain.plan import ApprovalDecision
from planner.domain.service.notification_service import NotificationDomainService
from planner.domain.service.workflow_service import PlannerWorkflowEngine, WorkflowExecutionResult
from shared.core.exceptions import SharedException


class PlannerApplicationService:
    def __init__(
        self,
        workflow_engine: PlannerWorkflowEngine,
        notification_service: NotificationDomainService,
    ):
        self._workflow_engine = workflow_engine
        self._notification_service = notification_service

    async def create_initial_plan(
        self,
        thread_id: str,
        city: str,
        max_budget: float,
        prompt: str,
    ) -> WorkflowExecutionResult:
        # TODO: 일정 생성 결과가 승인 대기일 때만 알림을 요청하세요.
        raise SharedException("여행 일정 생성 실습 전입니다.", status_code=501, error_code="NOT_IMPLEMENTED")

    async def resume_hitl_approval(
        self,
        thread_id: str,
        decision: ApprovalDecision,
    ) -> WorkflowExecutionResult:
        # TODO: 사용자의 결정을 같은 스레드의 실행에 전달하세요.
        raise SharedException("여행 승인 재개 실습 전입니다.", status_code=501, error_code="NOT_IMPLEMENTED")

    async def rollback_and_fork(
        self,
        thread_id: str,
        steps_back: int,
        override_instruction: str,
    ) -> WorkflowExecutionResult:
        # TODO: 되돌릴 단계 수와 새 요청을 엔진에 전달하세요.
        raise SharedException("여행 롤백 실습 전입니다.", status_code=501, error_code="NOT_IMPLEMENTED")
