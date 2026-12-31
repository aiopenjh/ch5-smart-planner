from typing import Any

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from business.domain.state import FnbProductTeamState
from shared.core.logger import get_logger
from shared.infra.llm import get_llm

logger = get_logger(__file__)

FNB_PROMPT = """당신은 성수동 팝업스토어의 F&B 메뉴 개발 수석 연구원입니다.
본부에서 받은 과제: {menu_task}

2030 세대가 사진으로 공유하고 싶어 할 시그니처 디저트를 1종만 기획하세요.
아래 항목을 모두 작성하세요.
1. 메뉴명과 플레이팅 비주얼
2. 맛과 재료 조합
3. 권장 판매가(원)
4. 목표 원가율(%)과 1인분 식재료 원가(원). 원가는 '판매가 × 원가율'과 맞아야 합니다."""


def _extract_text(content: Any) -> str:
    """추론 모델이 내용을 블록 목록으로 돌려줘도 텍스트만 모아 합친다."""
    if isinstance(content, str):
        return content
    texts = [block if isinstance(block, str) else block.get("text", "") for block in content]
    return "\n".join(text for text in texts if text)


def fnb_developer_node(state: FnbProductTeamState) -> dict:
    """본부에서 받은 과제로 시그니처 메뉴와 원가 기획안을 만든다."""
    prompt = FNB_PROMPT.format(menu_task=state["menu_task"])
    result = _extract_text(get_llm().invoke(prompt).content)
    logger.info("[Sub-Team: F&B Product] 메뉴 기획 및 원가 산정 완료 (%d자)", len(result))
    return {"recipe_and_costing": result}


def build_fnb_team_subgraph() -> CompiledStateGraph:
    """본부 상태를 모르는 F&B 팀 전용 그래프를 만든다."""
    builder = StateGraph(FnbProductTeamState)
    builder.add_node("fnb_developer", fnb_developer_node)
    builder.add_edge(START, "fnb_developer")
    builder.add_edge("fnb_developer", END)
    return builder.compile()


fnb_team_app = build_fnb_team_subgraph()
