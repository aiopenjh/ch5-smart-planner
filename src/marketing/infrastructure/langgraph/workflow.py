from langgraph.graph import END, START, StateGraph

from marketing.domain.enums import MarketingRole
from marketing.domain.state import MarketingTeamState
from marketing.infrastructure.langgraph.supervisor import marketing_supervisor_node
from marketing.infrastructure.langgraph.workers import copywriter_node, trend_researcher_node
from shared.core.logger import get_logger

logger = get_logger(__file__)

# 팀장이 판단할 수 있는 최대 횟수. 작업을 끝없이 다시 시키는 것을 막는다.
MAX_SUPERVISOR_TURNS = 5


def route_marketing_step(state: MarketingTeamState) -> str:
    """팀장이 고른 담당자에게 보내고, 판단 횟수를 다 쓰면 마감한다."""
    next_worker = state["next_worker"]
    if next_worker != MarketingRole.FINISH and state["iteration_count"] >= MAX_SUPERVISOR_TURNS:
        logger.warning("[Marketing] 팀장 판단 %d회 도달, %s 없이 마감", MAX_SUPERVISOR_TURNS, next_worker)
        return MarketingRole.FINISH
    return next_worker


def build_marketing_supervisor_graph() -> StateGraph:
    """팀장을 가운데 두고, 모든 작업자가 일을 마치면 팀장에게 돌아오게 한다."""
    builder = StateGraph(MarketingTeamState)
    builder.add_node("marketing_supervisor", marketing_supervisor_node)
    builder.add_node(MarketingRole.TREND_RESEARCHER, trend_researcher_node)
    builder.add_node(MarketingRole.COPYWRITER, copywriter_node)

    builder.add_edge(START, "marketing_supervisor")
    builder.add_conditional_edges(
        "marketing_supervisor",
        route_marketing_step,
        {
            MarketingRole.TREND_RESEARCHER: MarketingRole.TREND_RESEARCHER,
            MarketingRole.COPYWRITER: MarketingRole.COPYWRITER,
            MarketingRole.FINISH: END,
        },
    )
    builder.add_edge(MarketingRole.TREND_RESEARCHER, "marketing_supervisor")
    builder.add_edge(MarketingRole.COPYWRITER, "marketing_supervisor")
    return builder
