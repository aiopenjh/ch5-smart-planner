"""앱에서 사용할 라우터를 한 곳에서 연결한다."""

from fastapi import FastAPI

from . import business, marketing, planner


def register_routers(app: FastAPI) -> None:
    planner.register(app)
    marketing.register(app)
    business.register(app)
