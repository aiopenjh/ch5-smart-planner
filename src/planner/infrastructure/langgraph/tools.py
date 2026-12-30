from langchain_core.tools import tool
from pydantic import BaseModel, Field


class BudgetToolInput(BaseModel):
    expenses: list[dict] = Field(description="여행 항목별 이름(name)과 비용(cost) 목록")
    limit: float = Field(description="예산 한도")


@tool("evaluate_budget_tool", args_schema=BudgetToolInput)
async def evaluate_budget_tool(expenses: list[dict], limit: float) -> dict:
    """예산 한도와 지출 항목을 공용 서버에서 정산한다."""
    # TODO: 원격 evaluate_budget의 입력과 결과 형식을 연결하세요.
    raise NotImplementedError("evaluate_budget_tool")


class WeatherToolInput(BaseModel):
    city: str = Field(description="기상 정보를 조회할 도시명")


@tool("get_weather_mcp_tool", args_schema=WeatherToolInput)
async def get_weather_mcp_tool(city: str) -> dict:
    """공용 서버에서 여행지의 날씨를 조회한다."""
    # TODO: 원격 get_weather를 호출한 뒤 필요한 값을 읽으세요.
    raise NotImplementedError("get_weather_mcp_tool")


PLANNER_MCP_TOOLS = [evaluate_budget_tool, get_weather_mcp_tool]
