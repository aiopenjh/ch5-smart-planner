from planner.domain.state import PlannerWorkflowState


def planner_agent_node(state: PlannerWorkflowState) -> dict:
    # TODO: 도시·예산·메시지로 계획을 요청하고 변경된 상태만 반환하세요.
    raise NotImplementedError("planner_agent_node")


def human_approval_node(state: PlannerWorkflowState) -> dict:
    # TODO: 일정을 보여 주고 결정을 기다린 뒤 피드백을 상태에 반영하세요.
    raise NotImplementedError("human_approval_node")
