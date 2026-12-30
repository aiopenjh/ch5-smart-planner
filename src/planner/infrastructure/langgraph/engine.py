from typing import Any

from planner.domain.plan import ApprovalDecision
from planner.domain.service.workflow_service import PlannerWorkflowEngine, WorkflowExecutionResult
from shared.infra.database import DatabaseManager


def _extract_text_content(content: Any) -> str:
    # TODO: 문자열과 여러 텍스트 블록을 모두 처리하세요.
    raise NotImplementedError("_extract_text_content")


class LangGraphPlannerEngine(PlannerWorkflowEngine):
    def __init__(self, db_manager: DatabaseManager):
        self._db_manager = db_manager

    async def run_initial_plan(
        self,
        thread_id: str,
        city: str,
        max_budget: float,
        prompt: str,
    ) -> WorkflowExecutionResult:
        # TODO: 초기 상태와 실행 설정을 만들고 중단 여부를 포함한 결과를 반환하세요.
        raise NotImplementedError("run_initial_plan")

    async def resume_with_decision(
        self,
        thread_id: str,
        decision: ApprovalDecision,
    ) -> WorkflowExecutionResult:
        # TODO: 승인 대기 여부를 확인하고 기존 스레드를 재개하세요.
        raise NotImplementedError("resume_with_decision")

    async def rollback_to_checkpoint(
        self,
        thread_id: str,
        steps_back: int,
        override_instruction: str,
    ) -> WorkflowExecutionResult:
        # TODO: 이력을 확인하고 선택한 체크포인트에서 새 경로를 시작하세요.
        raise NotImplementedError("rollback_to_checkpoint")
