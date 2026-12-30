from typing import Any
from marketing.domain.state import MarketingTeamState


def _extract_text(content: Any) -> str:
    # TODO: 문자열과 텍스트 블록 목록에서 필요한 내용을 추출하세요.
    raise NotImplementedError("_extract_text")


def trend_researcher_node(state: MarketingTeamState) -> dict:
    # TODO: 캠페인 주제에 맞는 트렌드 두 가지를 조사하세요.
    raise NotImplementedError("trend_researcher_node")


def copywriter_node(state: MarketingTeamState) -> dict:
    # TODO: 조사 결과를 반영해 카피, 슬로건, 해시태그를 작성하세요.
    raise NotImplementedError("copywriter_node")
