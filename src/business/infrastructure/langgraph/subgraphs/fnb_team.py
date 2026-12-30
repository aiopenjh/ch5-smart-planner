from typing import Any
from business.domain.state import FnbProductTeamState


def _extract_text(content: Any) -> str:
    # TODO: 문자열과 텍스트 블록 목록에서 필요한 내용을 추출하세요.
    raise NotImplementedError("_extract_text")


def fnb_developer_node(state: FnbProductTeamState) -> dict:
    # TODO: 팀이 받은 과제로 메뉴와 원가 기획안을 만드세요.
    raise NotImplementedError("fnb_developer_node")


def build_fnb_team_subgraph():
    # TODO: F&B 팀 전용 상태로 독립 그래프를 구성하고 컴파일하세요.
    raise NotImplementedError("build_fnb_team_subgraph")


# TODO: 빌더 작성 후 fnb_team_app에 컴파일 결과를 연결하세요.
fnb_team_app = None
