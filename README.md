# Smart Planner

**[첫날 실습 열기 · 요청 한 건 따라가기](docs/study-plan.md)**  
여행 플래너, 바이럴 마케팅팀, 신사업 추진본부가 FastAPI 앱 하나를 공유합니다. 튜터님의 [실습 3 통합 예제](https://app.notion.com/p/427578ecea318018994dde9912566999)를 바탕으로 공통 모듈과 API 입출력을 준비했습니다. 각 과제에서 직접 작성할 부분에는 `TODO`를 표시했습니다.

## 실행

`03-smart-planner` 폴더에서 실행합니다.

```powershell
uv sync --locked
uv run uvicorn main:app --app-dir src --reload --port 8000
```

[Swagger UI](http://127.0.0.1:8000/docs)에서 `POST /v1/planner/plans`를 엽니다. 첫날에는 API 키나 DB 없이 진행합니다. 빈 JSON 객체를 보내면 입력 검증 오류(422), 필요한 값을 채우면 아직 구현하지 않은 서비스의 응답(501)이 예상됩니다.

외부 연동을 시작할 때 [.env.example](.env.example)을 참고해 `.env`를 채웁니다. `DATABASE_URL`이 비어 있으면 DB 연결을 생략합니다. 체크포인트 테이블을 만드는 `saver.setup()`은 자동 실행하지 않습니다. [공용 MCP 서버](https://github.com/aiopenjh/ch5-mcp-server)의 주소는 `REMOTE_MCP_SSE_URL`로 지정하고, Slack 발송용 Webhook URL은 MCP 서버 쪽에만 둡니다.

## 코드 위치

| 확인할 내용 | 먼저 볼 파일 |
| --- | --- |
| 어떤 값을 보내야 하는가? | [여행 요청 형식](src/planner/presentation/schemas.py) → [라우터](src/planner/presentation/routers/v1/router.py) |
| 어디서 처리하는가? | [여행 서비스](src/planner/application/service.py) → [실행 엔진](src/planner/infrastructure/langgraph/engine.py) |
| 이전 기록은 어디에 남는가? | [여행 상태](src/planner/domain/state.py) · [DB 연결](src/shared/infra/database.py) |
| 응답이나 오류는 어디서 만드는가? | [공통 응답](src/shared/core/schemas.py) · [예외 처리기](src/shared/core/exception_handlers.py) |
| 서버가 어떤 서비스를 연결하는가? | [앱 시작](src/main.py) · [도메인별 의존성 연결](src/wiring/) |

아래 항목은 구현 후 증빙을 첨부할 자리입니다. 캡처에서 API 키, 접속 정보와 개인 정보를 가려 주세요.

## 03 여행 플래너

[작업 폴더](src/planner/) · [라우터](src/planner/presentation/routers/v1/router.py) · [캡처 폴더](docs/screenshots/planner/)

- [ ] MCP 서버 8001과 통합 앱 8000의 동시 기동 로그
- [ ] `POST /v1/planner/plans`의 `WAITING_APPROVAL` 및 `is_interrupted` 값
- [ ] Slack 승인 카드 수신과 `POST /v1/slack/interactions`로 재개한 `CONFIRMED` 결과
- [ ] `POST /v1/planner/plans/{thread_id}/approval`의 승인·수정·반려 처리
- [ ] `POST /v1/planner/plans/{thread_id}/rollback`의 체크포인트 복원 결과와 Langfuse 트레이스

## 04 마케팅팀

[작업 폴더](src/marketing/) · [라우터](src/marketing/presentation/routers/v1/router.py) · [캡처 폴더](docs/screenshots/marketing/)

- [ ] `POST /v1/marketing/campaigns`의 201 응답, `final_output`, `execution_history`
- [ ] 팀장이 트렌드 조사, 카피 작성, 종료를 선택한 이유와 순서를 보여주는 라우팅 로그

## 05 신사업 추진본부

[작업 폴더](src/business/) · [라우터](src/business/presentation/routers/v1/router.py) · [F&B 서브그래프](src/business/infrastructure/langgraph/subgraphs/fnb_team.py) · [캡처 폴더](docs/screenshots/business/)

- [ ] `POST /v1/business/projects`의 201 응답, `LAUNCH_READY`, 디저트 사양과 원가율
- [ ] 본부에서 하위 F&B 팀으로 위임하고 결과를 돌려받는 흐름이 보이는 서버 로그
