from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["팝업스토어 마케팅팀"])


@router.post("/marketing/campaigns", status_code=201, summary="캠페인 생성")
async def create_campaign():
    raise HTTPException(status_code=501, detail="마케팅 워크플로우를 구현할 예정입니다.")
