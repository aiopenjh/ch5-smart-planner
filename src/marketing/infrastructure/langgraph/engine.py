from marketing.domain.enums import CampaignStatus, MarketingRole
from marketing.domain.service.workflow_service import SupervisorExecutionResult, SupervisorWorkflowEngine
from marketing.infrastructure.langgraph.workflow import build_marketing_supervisor_graph
from shared.core.config import settings
from shared.core.exceptions import BadRequestException, SharedException
from shared.infra.database import DatabaseManager
from shared.infra.observability import ObservabilityManager


class LangGraphMarketingSupervisorEngine(SupervisorWorkflowEngine):
    def __init__(self, db_manager: DatabaseManager):
        self._db_manager = db_manager
        self._graph = build_marketing_supervisor_graph()

    async def execute_campaign(
        self,
        thread_id: str,
        concept_theme: str,
    ) -> SupervisorExecutionResult:
        config = {
            "configurable": {"thread_id": thread_id},
            "callbacks": [ObservabilityManager.get_langfuse_handler()],
            "metadata": {
                "langfuse_session_id": thread_id,
                "langfuse_tags": ["seongsu_popup", "supervisor_pattern", settings.LLM_MODEL],
            },
        }
        initial_state = {
            "concept_theme": concept_theme,
            "history": [],
            "next_worker": "",
            "final_output": "",
            "iteration_count": 0,
        }
        async with self._db_manager.open_checkpointer() as checkpointer:
            # 같은 thread_id를 다시 쓰면 이전 캠페인 기록이 남아 팀장이 바로 마감해 버린다.
            # 플래너와 같은 테이블을 쓰므로 다른 도메인이 쓴 thread_id도 함께 막는다.
            if await checkpointer.aget_tuple(config):
                raise BadRequestException(
                    "이미 사용한 thread_id입니다. 새 값을 사용하세요.",
                    error_code="THREAD_ALREADY_EXISTS",
                )
            app = self._graph.compile(checkpointer=checkpointer)
            output = await app.ainvoke(initial_state, config=config)

        if not output["final_output"]:
            raise SharedException(
                "카피를 작성하지 못한 채 작업이 끝났습니다. 새 thread_id로 다시 요청해 주세요.",
                status_code=502,
                error_code="CAMPAIGN_NOT_COMPLETED",
            )
        # 판단 횟수를 다 써서 끝났다면 팀장이 마감한 것이 아니므로 완료로 표시하지 않는다.
        finished = output["next_worker"] == MarketingRole.FINISH
        return SupervisorExecutionResult(
            thread_id=thread_id,
            status=CampaignStatus.COMPLETED if finished else CampaignStatus.PLANNING,
            final_output=output["final_output"],
            execution_history=output["history"],
        )
