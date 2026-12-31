from langgraph.graph import END, StateGraph
from langgraph.prebuilt import ToolNode

from planner.domain.state import PlannerWorkflowState
from planner.infrastructure.langgraph.nodes import human_approval_node, planner_agent_node
from planner.infrastructure.langgraph.tools import PLANNER_MCP_TOOLS

# 처음 일정을 포함해 한 스레드에서 작성할 수 있는 최대 일정 수. 수정은 세 번까지 가능하다.
MAX_PLAN_COUNT = 4


def route_after_planner(state: PlannerWorkflowState) -> str:
    """LLM이 도구를 요청했으면 도구로, 승인이 필요한 일정이면 승인으로 보낸다."""
    if state["messages"][-1].tool_calls:
        return "tools"
    return "human_approval" if state["requires_human_review"] else END


def route_after_approval(state: PlannerWorkflowState) -> str:
    """수정 요청일 때만 다시 계획한다. 승인·반려이거나 수정 한도를 넘으면 끝낸다."""
    if state["requires_human_review"] and state["iteration_count"] < MAX_PLAN_COUNT:
        return "planner"
    return END


def build_workflow_graph() -> StateGraph:
    workflow = StateGraph(PlannerWorkflowState)
    workflow.add_node("planner", planner_agent_node)
    workflow.add_node("tools", ToolNode(PLANNER_MCP_TOOLS))
    workflow.add_node("human_approval", human_approval_node)

    workflow.set_entry_point("planner")
    workflow.add_conditional_edges("planner", route_after_planner, ["tools", "human_approval", END])
    workflow.add_edge("tools", "planner")
    workflow.add_conditional_edges("human_approval", route_after_approval, ["planner", END])
    return workflow
