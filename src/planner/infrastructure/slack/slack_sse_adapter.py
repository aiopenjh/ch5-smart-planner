from planner.domain.service.notification_service import NotificationDomainService
from shared.core.config import settings


class SlackSSEMCPNotificationAdapter(NotificationDomainService):
    def __init__(self):
        self.endpoint_url = settings.REMOTE_MCP_SSE_URL

    async def send_approval_request(
        self,
        thread_id: str,
        city: str,
        max_budget: float,
        plan_summary: str,
    ) -> bool:
        # TODO: MCP의 send_slack_approval 요청을 만들고 발송 결과를 해석하세요.
        raise NotImplementedError("send_approval_request")
