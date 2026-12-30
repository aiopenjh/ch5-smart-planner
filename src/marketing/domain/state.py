from typing import TypedDict


class MarketingTeamState(TypedDict, total=False):
    """TODO: MarketingRole, CampaignStatus, merge_campaign_records를 적용한다."""

    iteration_count: int
    execution_history: list[str]
