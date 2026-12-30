from fastapi import FastAPI

from ..planner.presentation.router import router


def register(app: FastAPI) -> None:
    # TODO: 스마트 여행 플래너 서비스에 그래프와 공통 인프라를 주입한다.
    app.include_router(router, prefix="/v1")
