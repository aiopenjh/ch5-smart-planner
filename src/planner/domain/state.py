from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

def merge_feedback(current: list[str], update: list[str] | str) -> list[str]:
    # TODO: 문자열이나 목록으로 들어오는 피드백을 기존 기록에 누적하세요.
    raise NotImplementedError("merge_feedback")


class PlannerWorkflowState(TypedDict):
    """PostgresSaver에 저장되는 영속 상태 스키마"""
    messages: Annotated[list[BaseMessage], add_messages]
    city: str
    max_budget: float
    weather_risk: bool
    plan_b_triggered: bool
    requires_human_review: bool
    human_approved: bool
    review_comments: Annotated[list[str], merge_feedback]
    iteration_count: int
