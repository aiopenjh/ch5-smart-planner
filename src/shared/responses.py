from pydantic import BaseModel


class APIResponse[T](BaseModel):
    """공통 응답의 초기 형식. TODO: 성공 및 실패 응답 생성 메서드 추가."""

    success: bool
    data: T | None = None
    message: str | None = None
