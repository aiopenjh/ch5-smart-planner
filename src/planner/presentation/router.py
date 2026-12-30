from fastapi import APIRouter, HTTPException

router = APIRouter(tags=["여행 플래너"])


@router.post("/planner/plans", summary="여행 일정 생성")
async def create_plan():
    raise HTTPException(status_code=501, detail="일정 생성을 구현할 예정입니다.")


@router.post("/planner/plans/{thread_id}/approval", summary="승인·수정·반려")
async def approve_plan(thread_id: str):
    raise HTTPException(status_code=501, detail="승인 후 재개를 구현할 예정입니다.")


@router.post("/planner/plans/{thread_id}/rollback", summary="체크포인트로 롤백")
async def rollback_plan(thread_id: str):
    raise HTTPException(status_code=501, detail="롤백을 구현할 예정입니다.")


@router.post("/slack/interactions", summary="Slack 승인 카드 응답")
async def slack_interactions():
    raise HTTPException(status_code=501, detail="Slack 응답 처리를 구현할 예정입니다.")
