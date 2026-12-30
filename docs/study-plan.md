# CH5 스마트 플래너 학습 계획

## 학습 목표

- 여행 일정 요청이 FastAPI의 입력 검증을 거쳐 LangGraph에서 처리되는 과정을 설명한다.
- 승인·수정·반려에 따른 상태 변화를 추적하고, 저장된 체크포인트에서 이전 일정을 복원한다.
- 마케팅팀과 신사업 추진본부의 사례를 통해 작업을 위임하고 결과를 합치는 두 가지 방식을 비교한다.

## 여행 일정 요청과 응답

실습 3의 통합 예제를 기준으로 공통 설정, 요청 형식, 라우터와 서비스 연결을 구성했다. 아래 표는 현재 단계와 일정 생성 기능을 구현한 뒤의 예상 응답을 구분한다.

- [ ] [환경변수 예시](../.env.example)와 [설정](../src/shared/core/config.py)을 확인한다. 입력 검증 단계에서는 `DATABASE_URL`을 비워 두고 모델·MCP·Slack 연결 없이 진행한다.
- [ ] 저장소 루트에서 아래 명령으로 서버를 시작하고 [Swagger UI](http://127.0.0.1:8000/docs)에서 `POST /v1/planner/plans` → **Try it out**을 선택한다.
- [ ] 요청 본문에 먼저 `{}`를 넣어 **Execute**를 누른다. 이어서 아래 강릉 요청을 보내고 두 응답의 `message`와 `errors`를 비교한다.

```powershell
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

| 예상 응답 | 처리 단계 | 확인 항목 |
| --- | --- | --- |
| 빈 입력 → 422 | 필수값이 빠져 입력 검증에서 멈췄다. | [요청 형식](../src/planner/presentation/schemas.py)에서 필수값을 찾는다. |
| 강릉 요청 → 501 | 입력은 통과했고 아직 작성하지 않은 서비스에 도달했다. | [라우터](../src/planner/presentation/routers/v1/router.py)의 `create_plan` → [서비스](../src/planner/application/service.py)의 `create_initial_plan`을 따라간다. |
| 구현 후 → 201 | 일정이 생성돼 사람의 승인을 기다린다. | 응답에 `WAITING_APPROVAL`, `current_plan`, `is_interrupted=true`가 있는지 본다. |

`max_budget`을 생략하면 기본값 250,000원을 적용하고, `0`을 보내면 양수 조건을 충족하지 않아 입력 검증에 실패한다.

## 일정 수정 시 피드백 누적

[여행 상태](../src/planner/domain/state.py)의 `merge_feedback`은 기존 의견과 새 의견을 합치는 리듀서다. 기존 기록이 `["해변 산책"]`일 때 다음 세 경우를 확인한다.

| 새 의견 | 예상 누적 결과 |
| --- | --- |
| `"점심 2만 원 이하"` | `["해변 산책", "점심 2만 원 이하"]` |
| `["카페 방문", "오후 6시 귀가"]` | `["해변 산책", "카페 방문", "오후 6시 귀가"]` |
| `[]` | `["해변 산책"]` |

## 단계별 구현 계획

| 구현 순서 | 관련 모듈 | 완료 기준 |
| --- | --- | --- |
| 1. [여행](https://app.notion.com/p/427578ecea318013a66fe1678de45c9a) 도구 | [도구](../src/planner/infrastructure/langgraph/tools.py) · [MCP 교안](https://app.notion.com/p/427578ecea3180e09fb6e7eb0956d3e2) | 날씨는 `city`, 예산은 `expenses`와 `limit`을 보낸다. 두 결과가 일정에 반영되는지 본다. |
| 2. 일정 생성 | [노드](../src/planner/infrastructure/langgraph/nodes.py) → [경로](../src/planner/infrastructure/langgraph/workflow.py) → [엔진](../src/planner/infrastructure/langgraph/engine.py) → [서비스](../src/planner/application/service.py) | 강릉 요청이 도구 사용 후 승인 대기에서 멈춘다. [Slack 알림](../src/planner/infrastructure/slack/slack_sse_adapter.py)은 대기할 때 한 번만 발송한다. |
| 3. 승인·수정 | [수동 승인](../src/planner/presentation/routers/v1/router.py) · [Slack 응답](../src/planner/presentation/routers/v1/slack_router.py) | 같은 `thread_id`로 승인하면 `CONFIRMED`, 수정하면 피드백을 반영해 재계획한다. 반려와 중복 승인도 구분한다. |
| 4. 롤백 | [엔진](../src/planner/infrastructure/langgraph/engine.py)의 `rollback_to_checkpoint` | `thread_id`는 여행 한 건, `checkpoint_id`는 그 안의 저장 시점이다. 수정 전으로 돌아갈 수 있고 이력이 부족하면 400이 나와야 한다. |
| 5. [마케팅](https://app.notion.com/p/427578ecea3180c99531f7a8cda2dd54) | [상태](../src/marketing/domain/state.py) → [작업자](../src/marketing/infrastructure/langgraph/workers.py) → [팀장](../src/marketing/infrastructure/langgraph/supervisor.py) → [경로](../src/marketing/infrastructure/langgraph/workflow.py) | 앞선 트렌드가 카피에 반영되고 `execution_history`에 두 작업이 남는다. 팀장 판단이 5회에 도달하면 추가 위임을 멈춘다. |
| 6. [신사업](https://app.notion.com/p/427578ecea318018994dde9912566999) | [본부와 팀 상태](../src/business/domain/state.py) → [F&B 팀](../src/business/infrastructure/langgraph/subgraphs/fnb_team.py) → [위임과 복귀](../src/business/infrastructure/langgraph/workflow.py) | 본부 기획을 팀 과제로 바꾸고 메뉴와 원가 결과만 본부에 돌려준다. 최종 응답의 `LAUNCH_READY`와 판매가·원가율을 확인한다. |

**연동 전** — [DB 설정](../src/shared/infra/database.py)은 주소가 비면 연결을 건너뛴다. 테이블을 만드는 `saver.setup()`은 자동 실행하지 않는다. 모델 호출, Slack 발송, DB 변경은 각각 실습할 때 따로 진행한다.

각 단계에서 [채점 기준 2~4번](https://app.notion.com/p/436578ecea3180619bc8dcf2763c2e42)에 맞춰 실제 요청과 응답, 실행 로그를 [README 증빙 목록](../README.md)에 정리한다.
