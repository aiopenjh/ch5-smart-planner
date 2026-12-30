from langgraph.graph import StateGraph
from planner.domain.state import PlannerWorkflowState


def route_after_planner(state: PlannerWorkflowState) -> str:
    # TODO: 다음 단계가 도구 호출인지 사람 승인인지 결정하세요.
    raise NotImplementedError("route_after_planner")


def route_after_approval(state: PlannerWorkflowState) -> str:
    # TODO: 승인·수정·반려 결과와 반복 횟수로 경로를 선택하세요.
    raise NotImplementedError("route_after_approval")


def build_workflow_graph() -> StateGraph:
    # TODO: 계획, 도구, 승인 노드를 연결하고 조건별 이동 경로를 정하세요.
    raise NotImplementedError("build_workflow_graph")
