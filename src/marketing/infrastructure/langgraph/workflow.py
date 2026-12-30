from langgraph.graph import StateGraph
from marketing.domain.state import MarketingTeamState


def route_marketing_step(state: MarketingTeamState) -> str:
    # TODO: 팀장의 선택과 반복 횟수를 보고 다음 경로를 정하세요.
    raise NotImplementedError("route_marketing_step")


def build_marketing_supervisor_graph() -> StateGraph:
    # TODO: 팀장과 두 작업자를 연결하고 각 작업 뒤 팀장에게 돌아오게 하세요.
    raise NotImplementedError("build_marketing_supervisor_graph")
