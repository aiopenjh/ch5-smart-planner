from planner.domain.plan import ApprovalDecision
from planner.domain.service.notification_service import NotificationDomainService
from planner.domain.service.workflow_service import PlannerWorkflowEngine, WorkflowExecutionResult
from shared.core.logger import get_logger

logger = get_logger(__file__)


class PlannerApplicationService:
    def __init__(
        self,
        workflow_engine: PlannerWorkflowEngine,
        notification_service: NotificationDomainService,
    ):
        self._workflow_engine = workflow_engine
        self._notification_service = notification_service

    async def _notify_if_waiting(self, result: WorkflowExecutionResult) -> None:
        """승인을 기다리는 일정이 새로 생겼을 때만 알린다."""
        if not result.is_interrupted:
            return
        # 일정은 이미 저장됐으므로 알림이 실패해도 요청 전체를 실패로 만들지 않는다.
        try:
            sent = await self._notification_service.send_approval_request(
                thread_id=result.thread_id,
                city=result.interrupt_payload["city"],
                max_budget=result.interrupt_payload["max_budget"],
                plan_summary=result.plan_content,
            )
        except Exception:
            logger.exception("승인 알림 발송 중 오류 (thread: %s)", result.thread_id)
            return
        if not sent:
            logger.warning("승인 알림을 보내지 못했습니다. (thread: %s)", result.thread_id)

    async def create_initial_plan(
        self,
        thread_id: str,
        city: str,
        max_budget: float,
        prompt: str,
    ) -> WorkflowExecutionResult:
        result = await self._workflow_engine.run_initial_plan(thread_id, city, max_budget, prompt)
        await self._notify_if_waiting(result)
        return result

    async def resume_hitl_approval(
        self,
        thread_id: str,
        decision: ApprovalDecision,
    ) -> WorkflowExecutionResult:
        result = await self._workflow_engine.resume_with_decision(thread_id, decision)
        await self._notify_if_waiting(result)
        return result

    async def rollback_and_fork(
        self,
        thread_id: str,
        steps_back: int,
        override_instruction: str,
    ) -> WorkflowExecutionResult:
        result = await self._workflow_engine.rollback_to_checkpoint(
            thread_id, steps_back, override_instruction
        )
        await self._notify_if_waiting(result)
        return result
