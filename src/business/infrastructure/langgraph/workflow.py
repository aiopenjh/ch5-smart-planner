from langgraph.graph import END, START, StateGraph

from business.domain.enums import DivisionRole
from business.domain.state import PopupHeadquarterState
from business.infrastructure.langgraph.headquarter_supervisor import headquarter_supervisor_node
from business.infrastructure.langgraph.subgraphs.fnb_team import fnb_team_app
from shared.core.logger import get_logger

logger = get_logger(__file__)

# 본부장이 판단할 수 있는 최대 횟수. 하위 팀에는 많아야 3번 위임한다.
MAX_HEADQUARTER_TURNS = 4


async def call_fnb_team_subgraph(state: PopupHeadquarterState) -> dict:
    """본부 상태를 팀 입력으로 바꿔 넘기고, 팀 결과에서 기획안만 받아 온다."""
    logger.info("[Hierarchy] 총괄 본부장 → F&B 상품기획팀 위임")
    team_output = await fnb_team_app.ainvoke(
        {"menu_task": state["project_vision"], "recipe_and_costing": ""}
    )
    logger.info("[Hierarchy] F&B 상품기획팀 → 총괄 본부장 결과 제출")
    return {"final_launch_spec": team_output["recipe_and_costing"]}


def route_division(state: PopupHeadquarterState) -> str:
    """본부장이 고른 부서로 보내고, 판단 횟수를 다 쓰면 마감한다."""
    division = state["assigned_division"]
    if division != DivisionRole.FINISH and state["iteration_count"] >= MAX_HEADQUARTER_TURNS:
        logger.warning("[Business] 본부장 판단 %d회 도달, 승인 없이 마감", MAX_HEADQUARTER_TURNS)
        return DivisionRole.FINISH
    return division


def build_hierarchical_popup_graph() -> StateGraph:
    """본부장이 하위 팀에 위임하고, 팀 결과를 받아 다시 판단하게 한다."""
    builder = StateGraph(PopupHeadquarterState)
    builder.add_node("headquarter_supervisor", headquarter_supervisor_node)
    builder.add_node("fnb_team_node", call_fnb_team_subgraph)

    builder.add_edge(START, "headquarter_supervisor")
    builder.add_conditional_edges(
        "headquarter_supervisor",
        route_division,
        {
            DivisionRole.FNB_PRODUCT_TEAM: "fnb_team_node",
            DivisionRole.FINISH: END,
        },
    )
    builder.add_edge("fnb_team_node", "headquarter_supervisor")
    return builder
