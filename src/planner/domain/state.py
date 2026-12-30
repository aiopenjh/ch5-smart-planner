from typing import TypedDict


class PlannerState(TypedDict, total=False):
    """TODO: 대화 메시지와 승인 피드백을 추가하고 merge_feedback 규칙 정의."""

    status: str
