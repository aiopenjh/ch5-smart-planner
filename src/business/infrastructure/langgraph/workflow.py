from langgraph.graph import StateGraph
from business.domain.state import PopupHeadquarterState


async def call_fnb_team_subgraph(state: PopupHeadquarterState) -> dict:
    # TODO: 본부 입력을 팀 입력으로 변환하고 팀 결과에서 필요한 값만 가져오세요.
    raise NotImplementedError("call_fnb_team_subgraph")


def route_division(state: PopupHeadquarterState) -> str:
    # TODO: 하위 팀 위임과 종료 중 다음 경로를 고르세요.
    raise NotImplementedError("route_division")


def build_hierarchical_popup_graph() -> StateGraph:
    # TODO: 본부장과 하위 팀 위임 노드를 연결하세요.
    raise NotImplementedError("build_hierarchical_popup_graph")
