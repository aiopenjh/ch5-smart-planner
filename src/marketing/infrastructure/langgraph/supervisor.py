from typing import Literal
from pydantic import BaseModel, Field
from marketing.domain.state import MarketingTeamState


class MarketingSupervisorDecisionSchema(BaseModel):
    next_worker: Literal["trend_researcher", "copywriter", "FINISH"] = Field(
        description="다음에 작업을 수행할 팀원 이름이거나, 모든 산출물이 만족되면 'FINISH'를 선택합니다."
    )
    reasoning: str = Field(description="팀장으로서 해당 결정을 내린 근거")


def marketing_supervisor_node(state: MarketingTeamState) -> dict:
    # TODO: 이전 작업을 바탕으로 다음 작업자와 그 이유를 정하세요.
    raise NotImplementedError("marketing_supervisor_node")
