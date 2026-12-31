from planner.domain.service.notification_service import NotificationDomainService
from shared.core.logger import get_logger
from shared.infra.remote_mcp import call_mcp_tool

logger = get_logger(__file__)


class SlackSSEMCPNotificationAdapter(NotificationDomainService):
    """공용 MCP 서버의 send_slack_approval 도구로 승인 카드를 보낸다."""

    async def send_approval_request(
        self,
        thread_id: str,
        city: str,
        max_budget: float,
        plan_summary: str,
    ) -> bool:
        result = await call_mcp_tool(
            "send_slack_approval",
            {
                "task_title": "여행 일정 승인 요청",
                "thread_id": thread_id,
                "metadata_fields": {"여행 도시": city, "총예산": f"{max_budget:,.0f}원"},
                "summary_text": plan_summary,
            },
        )
        if not result["success"]:
            logger.warning("[Slack] 승인 카드 발송 실패: %s", result)
        return result["success"]
