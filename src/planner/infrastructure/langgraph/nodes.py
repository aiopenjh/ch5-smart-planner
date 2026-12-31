import json

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.types import interrupt

from planner.domain.enums import ApprovalAction
from planner.domain.state import PlannerWorkflowState
from planner.infrastructure.langgraph.tools import PLANNER_MCP_TOOLS, get_weather_mcp_tool
from shared.infra.llm import get_llm

# 이 금액 이상의 여행은 사람의 승인을 받는다.
REVIEW_BUDGET_THRESHOLD = 200_000

SYSTEM_PROMPT = """당신은 여행 플래너입니다.

[여행 조건]
- 목적지: {city}
- 총예산: {max_budget:,.0f}원

[작업 순서]
1) get_weather_mcp_tool로 목적지의 날씨를 확인하세요. 비 예보이면 실내 위주로 일정을 짜세요.
2) 항목별 예상 비용을 정하고 evaluate_budget_tool로 정산하세요. 예산을 넘으면 줄여서 다시 정산하세요.
3) 두 결과를 확인한 뒤 시간대별 일정, 항목별 비용, 총비용을 담아 최종 일정을 작성하세요.
날씨 결과에 error가 있으면 날씨를 확인하지 못했다고 일정에 밝히세요."""


def _build_system_prompt(state: PlannerWorkflowState) -> str:
    prompt = SYSTEM_PROMPT.format(city=state["city"], max_budget=state["max_budget"])
    comments = state.get("review_comments")
    if comments:
        listed = "\n".join(f"- {comment}" for comment in comments)
        prompt += f"\n\n[심사관 수정 요구사항]\n{listed}\n모두 반영하고, 서로 다르면 아래쪽 의견을 따르세요."
    return prompt


def _is_rain_expected(messages: list[BaseMessage]) -> bool:
    """가장 최근 날씨 조회에서 비가 확인됐는지 판단한다."""
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage) and msg.name == get_weather_mcp_tool.name and msg.status == "success":
            return json.loads(msg.content)["is_rainy"] is True
    return False


def planner_agent_node(state: PlannerWorkflowState) -> dict:
    """LLM에 일정을 요청한다. LLM은 도구를 더 부르거나 최종 일정을 작성한다."""
    llm = get_llm().bind_tools(PLANNER_MCP_TOOLS)
    ai_msg = llm.invoke([SystemMessage(content=_build_system_prompt(state)), *state["messages"]])

    is_final_plan = not ai_msg.tool_calls
    weather_risk = _is_rain_expected(state["messages"])
    # 심사관이 수정을 요청했다면 고친 일정도 다시 확인받는다.
    needs_review = (
        state["max_budget"] >= REVIEW_BUDGET_THRESHOLD
        or weather_risk
        or bool(state.get("review_comments"))
    )

    return {
        "messages": [ai_msg],
        "weather_risk": weather_risk,
        "requires_human_review": is_final_plan and needs_review,
        # 도구 호출은 세지 않고 완성한 일정만 세어 수정 횟수를 제한하는 데 쓴다.
        "iteration_count": state.get("iteration_count", 0) + int(is_final_plan),
    }


def human_approval_node(state: PlannerWorkflowState) -> dict:
    """일정을 보여 주고 실행을 멈춘다. 결정이 도착하면 그 내용을 상태에 반영한다."""
    # 재개하면 이 함수가 처음부터 다시 실행되므로 interrupt 앞에는 발송·저장 작업을 두지 않는다.
    decision = interrupt({
        "task": "PLAN_APPROVAL_REQUIRED",
        "current_plan": state["messages"][-1].text,
        "city": state["city"],
        "max_budget": state["max_budget"],
    })
    action = decision.get("action")
    comment = decision.get("comment")

    if action == ApprovalAction.APPROVE:
        return {
            "human_approved": True,
            "requires_human_review": False,
            "messages": [AIMessage(content=f"[승인 완료]: {comment or '원안 승인'}")],
        }
    if action == ApprovalAction.MODIFY:
        instruction = comment or "변경된 조건에 맞게 일정을 다시 작성해 주세요."
        return {
            "human_approved": False,
            "requires_human_review": True,
            "max_budget": decision.get("override_budget") or state["max_budget"],
            "review_comments": instruction,
            "messages": [HumanMessage(content=f"심사관 지시사항: {instruction}")],
        }
    return {
        "human_approved": False,
        "requires_human_review": False,
        "messages": [AIMessage(content=f"[반려 처리]: {comment or '거절됨'}")],
    }
