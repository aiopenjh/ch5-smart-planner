from typing import Literal
from pydantic import BaseModel, Field
from business.domain.state import PopupHeadquarterState


class HeadquarterDecisionSchema(BaseModel):
    next_division: Literal["fnb_product_team", "FINISH"] = Field(
        description="F&B 상품 개발 및 원가 산정이 필요하면 'fnb_product_team', 최종 스펙이 승인되었으면 'FINISH'를 선택합니다."
    )
    rationale: str = Field(description="총괄 본부장의 의사결정 근거")


def headquarter_supervisor_node(state: PopupHeadquarterState) -> dict:
    # TODO: 사업 목표와 팀 결과를 바탕으로 다음 부서를 결정하세요.
    raise NotImplementedError("headquarter_supervisor_node")
