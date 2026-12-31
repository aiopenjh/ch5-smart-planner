from typing import Literal

from pydantic import BaseModel, Field

from business.domain.state import PopupHeadquarterState
from shared.core.logger import get_logger
from shared.infra.llm import get_llm

logger = get_logger(__file__)

HEADQUARTER_PROMPT = """당신은 성수동 팝업스토어 신사업을 총괄하는 본부장입니다. 직접 기획하지 말고 다음 단계만 정하세요.
사업 비전: {project_vision}

[F&B 상품기획팀이 제출한 기획안]
{launch_spec}

[판단 기준]
1. 기획안이 없으면 fnb_product_team을 선택하세요.
2. 메뉴명, 재료 조합, 권장 판매가, 목표 원가율 중 빠진 것이 있거나 사업 비전과 맞지 않으면 fnb_product_team을 다시 선택하세요.
3. 모두 갖췄으면 FINISH를 선택하세요. 표현을 더 다듬기 위해 다시 맡기지 마세요."""


class HeadquarterDecisionSchema(BaseModel):
    next_division: Literal["fnb_product_team", "FINISH"] = Field(
        description="F&B 상품 개발 및 원가 산정이 필요하면 'fnb_product_team', 최종 스펙이 승인되었으면 'FINISH'를 선택합니다."
    )
    rationale: str = Field(description="총괄 본부장의 의사결정 근거")


def headquarter_supervisor_node(state: PopupHeadquarterState) -> dict:
    """팀이 낸 기획안을 검토해 위임할지 마감할지 정하고 근거를 로그로 남긴다."""
    prompt = HEADQUARTER_PROMPT.format(
        project_vision=state["project_vision"],
        launch_spec=state["final_launch_spec"] or "아직 제출된 기획안 없음",
    )
    llm = get_llm().with_structured_output(HeadquarterDecisionSchema)
    decision: HeadquarterDecisionSchema = llm.invoke(prompt)
    logger.info("[Top Headquarter] 본부장 지시: %s (근거: %s)", decision.next_division, decision.rationale)
    return {
        "assigned_division": decision.next_division,
        "iteration_count": state["iteration_count"] + 1,
    }
