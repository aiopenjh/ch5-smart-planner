from typing import Any

from langchain_core.messages import HumanMessage
from langgraph.errors import GraphRecursionError
from langgraph.graph.state import CompiledStateGraph
from langgraph.types import Command, StateSnapshot

from planner.domain.enums import ApprovalAction, PlanStatus
from planner.domain.plan import ApprovalDecision
from planner.domain.service.workflow_service import PlannerWorkflowEngine, WorkflowExecutionResult
from planner.infrastructure.langgraph.workflow import MAX_PLAN_COUNT, build_workflow_graph
from shared.core.config import settings
from shared.core.exceptions import BadRequestException, SharedException
from shared.core.logger import get_logger
from shared.infra.database import DatabaseManager
from shared.infra.observability import ObservabilityManager

logger = get_logger(__file__)

# 한 번의 실행에서 거칠 수 있는 노드 수. LLM이 도구를 끝없이 부르는 것을 막는다.
RECURSION_LIMIT = 25


def _extract_text_content(content: Any) -> str:
    """추론 모델이 내용을 블록 목록으로 돌려줘도 텍스트만 모아 합친다."""
    if isinstance(content, str):
        return content
    texts = [block if isinstance(block, str) else block.get("text", "") for block in content]
    return "\n".join(text for text in texts if text)


def _thread_config(thread_id: str) -> dict:
    return {"configurable": {"thread_id": thread_id}}


def _get_approval_request(snapshot: StateSnapshot) -> dict | None:
    """승인을 기다리는 중이면 interrupt로 내보낸 내용을, 아니면 None을 돌려준다."""
    return snapshot.interrupts[0].value if snapshot.interrupts else None


def _can_restart_from(snapshot: StateSnapshot) -> bool:
    """도구 요청만 있고 결과가 없는 지점은 LLM이 이어받을 수 없으므로 롤백 대상에서 뺀다."""
    messages = snapshot.values.get("messages")
    return bool(messages) and not getattr(messages[-1], "tool_calls", None)


class LangGraphPlannerEngine(PlannerWorkflowEngine):
    def __init__(self, db_manager: DatabaseManager):
        self._db_manager = db_manager
        self._graph = build_workflow_graph()

    async def _run(
        self,
        app: CompiledStateGraph,
        graph_input: dict | Command,
        thread_id: str,
        tags: list[str],
        checkpoint_id: str | None = None,
    ) -> StateSnapshot:
        """그래프를 멈추거나 끝날 때까지 실행하고 마지막 상태를 돌려준다."""
        config = _thread_config(thread_id)
        if checkpoint_id:
            config["configurable"]["checkpoint_id"] = checkpoint_id
        config |= {
            "recursion_limit": RECURSION_LIMIT,
            "callbacks": [ObservabilityManager.get_langfuse_handler()],
            "metadata": {"langfuse_session_id": thread_id, "langfuse_tags": tags},
        }
        try:
            await app.ainvoke(graph_input, config=config)
        except GraphRecursionError as exc:
            raise SharedException(
                "정해진 단계 안에 일정을 완성하지 못했습니다. 요청을 더 구체적으로 바꿔 주세요.",
                status_code=502,
                error_code="WORKFLOW_LIMIT_EXCEEDED",
            ) from exc
        return await app.aget_state(_thread_config(thread_id))

    async def run_initial_plan(
        self,
        thread_id: str,
        city: str,
        max_budget: float,
        prompt: str,
    ) -> WorkflowExecutionResult:
        async with self._db_manager.open_checkpointer() as checkpointer:
            app = self._graph.compile(checkpointer=checkpointer)
            # 같은 thread_id로 다시 시작하면 이전 여행의 대화와 피드백이 섞인다.
            if (await app.aget_state(_thread_config(thread_id))).values:
                raise BadRequestException(
                    "이미 사용한 thread_id입니다. 새 값을 사용하세요.",
                    error_code="THREAD_ALREADY_EXISTS",
                )

            initial_state = {
                "messages": [HumanMessage(content=prompt)],
                "city": city,
                "max_budget": max_budget,
                "weather_risk": False,
                "plan_b_triggered": False,
                "requires_human_review": False,
                "human_approved": False,
                "review_comments": [],
                "iteration_count": 0,
            }
            snapshot = await self._run(
                app, initial_state, thread_id, ["initial_plan", city, settings.LLM_MODEL]
            )

        request = _get_approval_request(snapshot)
        return WorkflowExecutionResult(
            thread_id=thread_id,
            status=PlanStatus.WAITING_APPROVAL if request else PlanStatus.CONFIRMED,
            plan_content=_extract_text_content(snapshot.values["messages"][-1].content),
            is_interrupted=request is not None,
            interrupt_payload=request,
        )

    async def resume_with_decision(
        self,
        thread_id: str,
        decision: ApprovalDecision,
    ) -> WorkflowExecutionResult:
        async with self._db_manager.open_checkpointer() as checkpointer:
            app = self._graph.compile(checkpointer=checkpointer)
            before = await app.aget_state(_thread_config(thread_id))
            reviewed = _get_approval_request(before)
            if reviewed is None:
                raise BadRequestException(
                    "현재 승인 대기 중인 세션이 아닙니다.", error_code="NOT_WAITING_APPROVAL"
                )
            if (
                decision.action == ApprovalAction.MODIFY
                and before.values["iteration_count"] >= MAX_PLAN_COUNT
            ):
                raise BadRequestException(
                    f"수정은 {MAX_PLAN_COUNT - 1}번까지 요청할 수 있습니다. 승인 또는 반려를 선택하세요.",
                    error_code="MODIFY_LIMIT_EXCEEDED",
                )

            command = Command(resume={
                "action": decision.action.value,
                "comment": decision.comment,
                "override_budget": decision.override_budget,
            })
            after = await self._run(
                app, command, thread_id, ["hitl_resume", decision.action.value, settings.LLM_MODEL]
            )

        request = _get_approval_request(after)
        if request:
            status = PlanStatus.WAITING_APPROVAL
        elif after.values["human_approved"]:
            status = PlanStatus.CONFIRMED
        else:
            status = PlanStatus.REJECTED
        return WorkflowExecutionResult(
            thread_id=thread_id,
            status=status,
            # 마지막 메시지는 승인·반려 기록이므로 심사한 일정을 돌려준다.
            plan_content=(request or reviewed)["current_plan"],
            is_interrupted=request is not None,
            interrupt_payload=request,
        )

    async def rollback_to_checkpoint(
        self,
        thread_id: str,
        steps_back: int,
        override_instruction: str,
    ) -> WorkflowExecutionResult:
        async with self._db_manager.open_checkpointer() as checkpointer:
            app = self._graph.compile(checkpointer=checkpointer)
            # 최신순으로 정렬되며 0번이 현재 지점이다.
            history = [
                snapshot
                async for snapshot in app.aget_state_history(_thread_config(thread_id))
                if _can_restart_from(snapshot)
            ]
            if len(history) <= steps_back:
                raise BadRequestException(
                    f"되돌릴 체크포인트가 부족합니다. (되돌릴 수 있는 단계: {max(len(history) - 1, 0)}개)",
                    error_code="CHECKPOINT_NOT_ENOUGH",
                )

            checkpoint_id = history[steps_back].config["configurable"]["checkpoint_id"]
            logger.info("[TimeTravel] thread=%s 복원 지점=%s", thread_id, checkpoint_id)
            snapshot = await self._run(
                app,
                {
                    "messages": [HumanMessage(content=override_instruction)],
                    "requires_human_review": False,
                    "human_approved": False,
                },
                thread_id,
                ["time_travel_rollback", settings.LLM_MODEL],
                checkpoint_id=checkpoint_id,
            )

        request = _get_approval_request(snapshot)
        return WorkflowExecutionResult(
            thread_id=thread_id,
            status=PlanStatus.WAITING_APPROVAL if request else PlanStatus.CONFIRMED,
            plan_content=_extract_text_content(snapshot.values["messages"][-1].content),
            is_interrupted=request is not None,
            interrupt_payload={
                "restored_checkpoint_id": checkpoint_id,
                "city": snapshot.values["city"],
                "max_budget": snapshot.values["max_budget"],
            },
        )
