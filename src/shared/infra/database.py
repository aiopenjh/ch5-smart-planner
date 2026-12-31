from contextlib import asynccontextmanager
from typing import AsyncGenerator

from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg_pool import AsyncConnectionPool, PoolTimeout

from shared.core.config import settings
from shared.core.exceptions import SharedException
from shared.core.logger import get_logger

logger = get_logger(__file__)


class DatabaseManager:
    """세 도메인이 하나의 연결 풀을 사용하고 실행별로 체크포인터를 만든다."""

    def __init__(self):
        self.db_url = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
        self.pool: AsyncConnectionPool | None = None

    async def initialize(self) -> None:
        if not self.db_url:
            logger.info("[DB] DATABASE_URL 미설정. DB 없이 API 실습을 시작합니다.")
            return

        self.pool = AsyncConnectionPool(
            conninfo=self.db_url,
            open=False,
            min_size=0,
            max_size=20,
            kwargs={"autocommit": True},
        )
        await self.pool.open()
        # 교안의 saver.setup()은 DB 구조를 변경하므로 최초 DB 준비 단계에서 별도 진행한다.
        logger.info("[DB] 공용 연결 풀 초기화 완료")

    async def close(self) -> None:
        if self.pool is not None:
            await self.pool.close()
            self.pool = None
            logger.info("[DB] 공용 연결 풀 종료 완료")

    def get_checkpointer(self, conn) -> AsyncPostgresSaver:
        return AsyncPostgresSaver(conn)

    @asynccontextmanager
    async def open_checkpointer(self) -> AsyncGenerator[AsyncPostgresSaver, None]:
        """풀에서 연결을 하나 빌려 체크포인터로 쓰고, 끝나면 돌려준다."""
        if self.pool is None:
            raise SharedException(
                "DB가 설정되지 않았습니다. DATABASE_URL을 확인하세요.",
                status_code=503,
                error_code="DB_NOT_CONFIGURED",
            )
        try:
            async with self.pool.connection(timeout=5) as conn:
                yield self.get_checkpointer(conn)
        except PoolTimeout as exc:
            raise SharedException(
                "DB에 연결하지 못했습니다. PostgreSQL이 켜져 있는지 확인하세요.",
                status_code=503,
                error_code="DB_CONNECTION_ERROR",
            ) from exc


db_manager = DatabaseManager()
