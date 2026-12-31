from typing import Any

from marketing.domain.state import MarketingTeamState
from shared.core.logger import get_logger
from shared.infra.llm import get_llm

logger = get_logger(__file__)

# 팀장은 이 제목으로 어떤 작업이 끝났는지 구분한다.
TREND_TITLE = "[성수동 트렌드 분석]"
COPY_TITLE = "[바이럴 카피 기획]"

TREND_PROMPT = """당신은 성수동 트렌드 분석 전문가입니다.
팝업 컨셉: {concept_theme}

성수동을 찾는 2030 세대가 좋아하는 F&B·굿즈 트렌드를 정확히 2가지 고르세요.
트렌드마다 인기 있는 이유와 이 팝업에 접목할 핵심 요소를 간결하게 정리하세요."""

COPY_PROMPT = """당신은 바이럴 마케팅 카피라이터입니다.
팝업 컨셉: {concept_theme}

[지금까지의 작업 기록]
{history}

위 트렌드 분석을 반영해 아래 세 가지를 모두 작성하세요.
1. 인스타그램 릴스 후킹 카피 3개
2. 팝업스토어 메인 슬로건 1줄
3. 방문 인증샷 해시태그"""


def _extract_text(content: Any) -> str:
    """추론 모델이 내용을 블록 목록으로 돌려줘도 텍스트만 모아 합친다."""
    if isinstance(content, str):
        return content
    texts = [block if isinstance(block, str) else block.get("text", "") for block in content]
    return "\n".join(text for text in texts if text)


def trend_researcher_node(state: MarketingTeamState) -> dict:
    """성수동 2030 트렌드 2가지를 분석해 작업 기록에 남긴다."""
    prompt = TREND_PROMPT.format(concept_theme=state["concept_theme"])
    result = _extract_text(get_llm().invoke(prompt).content)
    logger.info("[Worker: Trend Researcher] 트렌드 분석 완료 (%d자)", len(result))
    return {"history": f"{TREND_TITLE}\n{result}"}


def copywriter_node(state: MarketingTeamState) -> dict:
    """앞선 트렌드 분석을 반영해 카피·슬로건·해시태그를 작성한다."""
    prompt = COPY_PROMPT.format(
        concept_theme=state["concept_theme"],
        history="\n\n".join(state["history"]),
    )
    result = _extract_text(get_llm().invoke(prompt).content)
    logger.info("[Worker: Copywriter] 바이럴 카피 작성 완료 (%d자)", len(result))
    return {"history": f"{COPY_TITLE}\n{result}", "final_output": result}
