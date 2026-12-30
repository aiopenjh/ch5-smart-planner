from fastapi import FastAPI

from ..business.presentation.router import router


def register(app: FastAPI) -> None:
    # TODO: 팝업 신사업 추진본부 서비스에 그래프와 공통 인프라를 주입한다.
    app.include_router(router, prefix="/v1")
