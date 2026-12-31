from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

def merge_feedback(current: list[str], update: list[str] | str) -> list[str]:
    """기존 피드백을 유지하면서 새 피드백을 뒤에 붙이는 리듀서. 빈 의견은 버린다."""
    new_items = [update] if isinstance(update, str) else update
    return current + [item for item in new_items if item]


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
