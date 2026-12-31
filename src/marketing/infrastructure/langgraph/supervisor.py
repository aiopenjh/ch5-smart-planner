from typing import Literal

from pydantic import BaseModel, Field

from marketing.domain.state import MarketingTeamState
from marketing.infrastructure.langgraph.workers import COPY_TITLE, TREND_TITLE
from shared.core.logger import get_logger
from shared.infra.llm import get_llm

logger = get_logger(__file__)

SUPERVISOR_PROMPT = """당신은 성수동 팝업스토어 마케팅팀의 팀장입니다. 직접 작업하지 말고 다음 담당자만 정하세요.
팝업 컨셉: {concept_theme}

[지금까지의 작업 기록]
{history}

[업무 지시 기준]
1. '{trend_title}' 기록이 없으면 trend_researcher를 선택하세요.
2. 트렌드 분석은 있지만 '{copy_title}' 기록이 없으면 copywriter를 선택하세요.
3. 카피 기획에 릴스 카피 3개, 슬로건, 해시태그 중 빠진 것이 있으면 copywriter를 다시 선택하세요.
4. 모두 갖췄으면 FINISH를 선택하세요. 표현을 더 다듬기 위해 작업을 반복시키지 마세요."""


class MarketingSupervisorDecisionSchema(BaseModel):
    next_worker: Literal["trend_researcher", "copywriter", "FINISH"] = Field(
        description="다음에 작업을 수행할 팀원 이름이거나, 모든 산출물이 만족되면 'FINISH'를 선택합니다."
    )
    reasoning: str = Field(description="팀장으로서 해당 결정을 내린 근거")


def marketing_supervisor_node(state: MarketingTeamState) -> dict:
    """작업 기록을 검토해 다음 담당자를 정하고 판단 근거를 로그로 남긴다."""
    prompt = SUPERVISOR_PROMPT.format(
        concept_theme=state["concept_theme"],
        history="\n\n".join(state["history"]) or "아직 진행된 작업 없음",
        trend_title=TREND_TITLE,
        copy_title=COPY_TITLE,
    )
    llm = get_llm().with_structured_output(MarketingSupervisorDecisionSchema)
    decision: MarketingSupervisorDecisionSchema = llm.invoke(prompt)
    logger.info(
        "[Marketing Supervisor] 팀장 판단: next_worker=%s (이유: %s)",
        decision.next_worker,
        decision.reasoning,
    )
    return {
        "next_worker": decision.next_worker,
        "iteration_count": state["iteration_count"] + 1,
    }
