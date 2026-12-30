from fastapi import APIRouter, Depends, Form, status

from planner.application.service import PlannerApplicationService
from planner.presentation.dependencies import provide_planner_service
from shared.core.exceptions import SharedException

router = APIRouter(prefix="/v1/slack", tags=["Slack Webhook"])


@router.post("/interactions", status_code=status.HTTP_200_OK)
async def handle_slack_interaction(
    payload: str = Form(),
    service: PlannerApplicationService = Depends(provide_planner_service),
) -> dict:
    # TODO: Slack 폼에서 대상 스레드와 결정을 읽고 승인 재개 서비스로 넘기세요.
    raise SharedException("Slack 응답 처리 실습 전입니다.", status_code=501, error_code="NOT_IMPLEMENTED")
