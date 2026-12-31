import json

from fastapi import APIRouter, Depends, Form, status

from planner.application.service import PlannerApplicationService
from planner.domain.enums import ApprovalAction, PlanStatus
from planner.domain.plan import ApprovalDecision
from planner.presentation.dependencies import provide_planner_service
from shared.core.exceptions import BadRequestException

router = APIRouter(prefix="/v1/slack", tags=["Slack Webhook"])

RESULT_LABELS = {
    PlanStatus.CONFIRMED: "✅ 승인 완료",
    PlanStatus.REJECTED: "❌ 반려 처리",
    PlanStatus.WAITING_APPROVAL: "✏️ 수정 후 다시 승인 대기",
}


def _parse_interaction(payload: str) -> tuple[str, ApprovalAction, str]:
    """Slack이 보낸 폼에서 thread_id, 결정, 처리자를 꺼낸다."""
    try:
        data = json.loads(payload)
        # 버튼의 value는 카드를 보낼 때 01 서버가 넣어 둔 JSON 문자열이다.
        button = json.loads(data["actions"][0]["value"])
        user = data["user"]
        return button["thread_id"], ApprovalAction(button["action"]), user.get("name") or user["id"]
    except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        raise BadRequestException(
            "Slack 요청 형식이 올바르지 않습니다.", error_code="INVALID_SLACK_PAYLOAD"
        ) from exc


@router.post("/interactions", status_code=status.HTTP_200_OK)
async def handle_slack_interaction(
    payload: str = Form(),
    service: PlannerApplicationService = Depends(provide_planner_service),
) -> dict:
    thread_id, action, user = _parse_interaction(payload)
    result = await service.resume_hitl_approval(
        thread_id, ApprovalDecision(action=action, comment=f"Slack @{user}")
    )
    return {
        "replace_original": True,
        "text": f"{RESULT_LABELS[result.status]} (처리자: @{user})\n\n*최종 일정 상태:* {result.status.value}",
    }
