from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["팝업 신사업 추진본부"])


@router.post("/business/projects", status_code=201, summary="팝업 신사업 기획")
async def create_project():
    raise HTTPException(status_code=501, detail="본부와 하위 팀의 워크플로우를 구현할 예정입니다.")
