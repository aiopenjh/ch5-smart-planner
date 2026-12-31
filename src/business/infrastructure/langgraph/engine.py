from business.domain.enums import DivisionRole, ProjectStatus
from business.domain.service.workflow_service import HierarchicalExecutionResult, HierarchicalWorkflowEngine
from business.infrastructure.langgraph.workflow import build_hierarchical_popup_graph
from shared.core.config import settings
from shared.core.exceptions import BadRequestException, SharedException
from shared.infra.database import DatabaseManager
from shared.infra.observability import ObservabilityManager


class LangGraphHierarchicalBusinessEngine(HierarchicalWorkflowEngine):
    def __init__(self, db_manager: DatabaseManager):
        self._db_manager = db_manager
        self._graph = build_hierarchical_popup_graph()

    async def run_popup_project(
        self,
        project_id: str,
        project_vision: str,
    ) -> HierarchicalExecutionResult:
        config = {
            "configurable": {"thread_id": project_id},
            "callbacks": [ObservabilityManager.get_langfuse_handler()],
            "metadata": {
                "langfuse_session_id": project_id,
                "langfuse_tags": ["seongsu_popup", "hierarchical_team", "subgraph", settings.LLM_MODEL],
            },
        }
        initial_state = {
            "project_vision": project_vision,
            "assigned_division": "",
            "final_launch_spec": "",
            "iteration_count": 0,
        }
        async with self._db_manager.open_checkpointer() as checkpointer:
            # 세 도메인이 같은 테이블을 쓰므로 다른 도메인이 쓴 thread_id도 함께 막는다.
            if await checkpointer.aget_tuple(config):
                raise BadRequestException(
                    "이미 사용한 project_id입니다. 새 값을 사용하세요.",
                    error_code="PROJECT_ALREADY_EXISTS",
                )
            app = self._graph.compile(checkpointer=checkpointer)
            output = await app.ainvoke(initial_state, config=config)

        if not output["final_launch_spec"]:
            raise SharedException(
                "상품 기획안을 만들지 못한 채 작업이 끝났습니다. 새 project_id로 다시 요청해 주세요.",
                status_code=502,
                error_code="PROJECT_NOT_COMPLETED",
            )
        # 판단 횟수를 다 써서 끝났다면 본부장이 승인한 것이 아니므로 출시 준비로 표시하지 않는다.
        approved = output["assigned_division"] == DivisionRole.FINISH
        return HierarchicalExecutionResult(
            project_id=project_id,
            status=ProjectStatus.LAUNCH_READY if approved else ProjectStatus.PLANNING,
            final_output=output["final_launch_spec"],
        )
