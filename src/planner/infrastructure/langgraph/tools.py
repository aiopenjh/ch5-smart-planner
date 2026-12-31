from langchain_core.tools import tool
from pydantic import BaseModel, Field

from shared.infra.remote_mcp import call_mcp_tool


class ExpenseItem(BaseModel):
    name: str = Field(description="지출 항목 이름 (예: 점심 식사)")
    cost: float = Field(description="원화 비용. 단위 없이 숫자만 입력 (예: 15000)")


class BudgetToolInput(BaseModel):
    expenses: list[ExpenseItem] = Field(description="여행 항목별 이름(name)과 비용(cost) 목록")
    limit: float = Field(description="예산 한도(원)")


@tool("evaluate_budget_tool", args_schema=BudgetToolInput)
async def evaluate_budget_tool(expenses: list[ExpenseItem], limit: float) -> dict:
    """일정 항목별 비용을 합산해 총비용, 남은 예산, 예산 초과 여부를 확인한다."""
    return await call_mcp_tool(
        "evaluate_budget",
        {"expenses": [item.model_dump() for item in expenses], "limit": limit},
    )


class WeatherToolInput(BaseModel):
    city: str = Field(description="기상 정보를 조회할 도시의 영문명 (예: Seoul, Gangneung)")


@tool("get_weather_mcp_tool", args_schema=WeatherToolInput)
async def get_weather_mcp_tool(city: str) -> dict:
    """여행지의 강수 확률과 비가 오는지 여부를 조회한다."""
    return await call_mcp_tool("get_weather", {"city": city})


PLANNER_MCP_TOOLS = [evaluate_budget_tool, get_weather_mcp_tool]
