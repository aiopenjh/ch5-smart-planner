from typing import TypedDict


class PopupHeadquarterState(TypedDict, total=False):
    """본부 상태. TODO: DivisionRole과 ProjectStatus를 추가한다."""

    project_vision: str
    final_launch_spec: str


class FnbProductTeamState(TypedDict, total=False):
    """F&B 팀 전용 상태."""

    menu_task: str
    recipe_and_costing: str
