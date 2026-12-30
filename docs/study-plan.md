# CH5 스마트 플래너 · 바이브 코딩에 필요한 것만

**목표**는 AI에게 바꿀 파일과 동작을 정확히 요청하고, 결과를 보고 다음 수정 위치를 고를 수 있는 것이다. 매번 **입력 → 바꿀 곳 → 기대 결과 → 실패할 경우** 네 가지만 먼저 적는다.

튜터님 실습 3의 통합 예제를 기준으로 공통 설정, 요청 형식, 라우터와 서비스 연결을 준비했다. 아래 응답은 실습에서 확인할 예상 결과다.

## 첫날 · 여행 요청 한 건 따라가기

- [ ] [환경변수 예시](../.env.example)와 [설정](../src/shared/core/config.py)을 열어 설정값을 어디서 바꾸는지 찾는다. 첫날은 `DATABASE_URL`을 비워 두고 모델·MCP·Slack 연결 없이 진행한다.
- [ ] 아래 명령으로 앱을 열고 [Swagger UI](http://127.0.0.1:8000/docs)에서 `POST /v1/planner/plans` → **Try it out**을 선택한다.
- [ ] 요청 본문에 먼저 `{}`를 넣어 **Execute**를 누른다. 이어서 아래 강릉 요청을 보내고 두 응답의 `message`와 `errors`를 비교한다.

```powershell
Set-Location 'C:\5ch-projeckt\03-smart-planner'
uv run uvicorn main:app --app-dir src --reload --port 8000
```

```json
{
  "thread_id": "gangneung_01",
  "city": "Gangneung",
  "max_budget": 250000,
  "prompt": "날씨와 예산을 고려해 강릉 당일치기 일정을 짜 줘."
}
```

| 예상 결과 | 어디까지 갔나? | 다음에 볼 곳 |
| --- | --- | --- |
| 빈 입력 → 422 | 필수값이 빠져 입력 검증에서 멈췄다. | [요청 형식](../src/planner/presentation/schemas.py)에서 필수값을 찾는다. |
| 강릉 요청 → 501 | 입력은 통과했고 아직 작성하지 않은 서비스에 도달했다. | [라우터](../src/planner/presentation/routers/v1/router.py)의 `create_plan` → [서비스](../src/planner/application/service.py)의 `create_initial_plan`을 따라간다. |
| 구현 후 → 201 | 일정이 생성돼 사람의 승인을 기다린다. | 응답에 `WAITING_APPROVAL`, `current_plan`, `is_interrupted=true`가 있는지 본다. |

**직접 설명하기** — `max_budget`을 생략했을 때와 `0`을 보냈을 때 결과가 왜 다를까? [요청 형식](../src/planner/presentation/schemas.py)에서 기본값과 허용 범위를 찾아본다.

## 첫 코드 변경 · 피드백 한 건 누적하기

리듀서는 새 값과 기존 기록을 어떻게 합칠지 정하는 함수다. [여행 상태](../src/planner/domain/state.py)의 `merge_feedback` 하나부터 시작한다.

> `src/planner/domain/state.py`의 `merge_feedback`만 구현해 줘. 기존 의견이 [“해변 산책”]이고 새 의견이 “점심 2만 원 이하”라면 두 의견을 순서대로 남겨 줘. 새 의견이 목록이어도 처리하고, 빈 목록이면 기존 기록을 유지해 줘. 다른 파일은 건드리지 말고 각 입력의 예상 출력을 보여 줘.

AI가 제시한 결과와 내 예상을 비교한다. 다르면 **보낸 값, 기대한 값, 실제 값**을 함께 주고 먼저 원인만 묻는다.

## 그다음 · 한 번에 한 동작씩

| 순서 | 바꿀 곳 | 완료됐다고 판단할 근거 |
| --- | --- | --- |
| 1. [여행](https://app.notion.com/p/427578ecea318013a66fe1678de45c9a) 도구 | [도구](../src/planner/infrastructure/langgraph/tools.py) · [MCP 교안](https://app.notion.com/p/427578ecea3180e09fb6e7eb0956d3e2) | 날씨는 `city`, 예산은 `expenses`와 `limit`을 보낸다. 두 결과가 일정에 반영되는지 본다. |
| 2. 일정 생성 | [노드](../src/planner/infrastructure/langgraph/nodes.py) → [경로](../src/planner/infrastructure/langgraph/workflow.py) → [엔진](../src/planner/infrastructure/langgraph/engine.py) → [서비스](../src/planner/application/service.py) | 강릉 요청이 도구 사용 후 승인 대기에서 멈춘다. [Slack 알림](../src/planner/infrastructure/slack/slack_sse_adapter.py)은 대기할 때 한 번만 발송한다. |
| 3. 승인·수정 | [수동 승인](../src/planner/presentation/routers/v1/router.py) · [Slack 응답](../src/planner/presentation/routers/v1/slack_router.py) | 같은 `thread_id`로 승인하면 `CONFIRMED`, 수정하면 피드백을 반영해 재계획한다. 반려와 중복 승인도 구분한다. |
| 4. 롤백 | [엔진](../src/planner/infrastructure/langgraph/engine.py)의 `rollback_to_checkpoint` | `thread_id`는 여행 한 건, `checkpoint_id`는 그 안의 저장 시점이다. 수정 전으로 돌아갈 수 있고 이력이 부족하면 400이 나와야 한다. |
| 5. [마케팅](https://app.notion.com/p/427578ecea3180c99531f7a8cda2dd54) | [상태](../src/marketing/domain/state.py) → [작업자](../src/marketing/infrastructure/langgraph/workers.py) → [팀장](../src/marketing/infrastructure/langgraph/supervisor.py) → [경로](../src/marketing/infrastructure/langgraph/workflow.py) | 앞선 트렌드가 카피에 반영되고 `execution_history`에 두 작업이 남는다. 팀장 판단이 5회에 도달하면 추가 위임을 멈춘다. |
| 6. [신사업](https://app.notion.com/p/427578ecea318018994dde9912566999) | [본부와 팀 상태](../src/business/domain/state.py) → [F&B 팀](../src/business/infrastructure/langgraph/subgraphs/fnb_team.py) → [위임과 복귀](../src/business/infrastructure/langgraph/workflow.py) | 본부 기획을 팀 과제로 바꾸고 메뉴와 원가 결과만 본부에 돌려준다. 최종 응답의 `LAUNCH_READY`와 판매가·원가율을 확인한다. |

**연동 전** — [DB 설정](../src/shared/infra/database.py)은 주소가 비면 연결을 건너뛴다. 테이블을 만드는 `saver.setup()`은 자동 실행하지 않는다. 모델 호출, Slack 발송, DB 변경은 각각 실습할 때 따로 진행한다.

**각 단계 끝에** — “무슨 값을 받아서 어디서 처리했고, 무엇을 보고 성공이라고 판단했지?”에 답해 본다. [채점 기준 2~4번](https://app.notion.com/p/436578ecea3180619bc8dcf2763c2e42)과 [README 증빙 목록](../README.md)을 대조해 직접 확인한 결과만 남긴다.
