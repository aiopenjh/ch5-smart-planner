from fastapi import FastAPI

from .shared.settings import settings
from .wiring import register_routers

# TODO: lifespan에서 세 도메인이 공유하는 DB 풀과 관제 리소스를 관리한다.
app = FastAPI(title="CH5 Smart Planner")
app.state.settings = settings
register_routers(app)
