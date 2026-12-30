from fastapi import FastAPI

from ..marketing.presentation.router import router


def register(app: FastAPI) -> None:
    # TODO: 팝업스토어 바이럴 마케팅팀 서비스에 그래프와 공통 인프라를 주입한다.
    app.include_router(router, prefix="/v1")
