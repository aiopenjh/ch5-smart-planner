import json
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from mcp import ClientSession
from mcp.client.sse import sse_client
from shared.core.config import settings
from shared.core.exceptions import SharedException
from shared.core.logger import get_logger

logger = get_logger(__file__)

class RemoteMCPSessionFactory:
    """공용 FastMCP 원격 SSE 엔드포인트 세션 생성 매니저"""

    @staticmethod
    @asynccontextmanager
    async def connect_sse(endpoint_url: str) -> AsyncGenerator[ClientSession, None]:
        logger.debug("[Remote MCP] SSE 엔드포인트 연결 시도: %s", endpoint_url)
        async with sse_client(url=endpoint_url) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                logger.debug("[Remote MCP] SSE 세션 핸드셰이크 완료: %s", endpoint_url)
                yield session


async def call_mcp_tool(name: str, arguments: dict) -> dict:
    """공용 MCP 서버의 도구를 호출하고 JSON 텍스트 응답을 dict로 바꾼다."""
    try:
        async with RemoteMCPSessionFactory.connect_sse(settings.REMOTE_MCP_SSE_URL) as session:
            result = await session.call_tool(name=name, arguments=arguments)
    except Exception as exc:
        raise SharedException(
            "공용 MCP 서버를 호출하지 못했습니다. 서버가 켜져 있는지 확인하세요.",
            status_code=502,
            error_code="MCP_CONNECTION_ERROR",
        ) from exc

    text = result.content[0].text if result.content else ""
    # 도구가 실패하면 JSON이 아닌 오류 문장이 오므로 변환하기 전에 확인한다.
    if result.is_error:
        raise SharedException(
            f"MCP 도구 {name} 실행에 실패했습니다: {text}",
            status_code=502,
            error_code="MCP_TOOL_ERROR",
        )
    return json.loads(text)
