# Smart Planner

여행 플래너, 바이럴 마케팅팀, 신사업 추진본부가 FastAPI 앱 하나를 공유합니다. 튜터님의 [실습 3 통합 예제](https://app.notion.com/p/427578ecea318018994dde9912566999)를 바탕으로 공통 모듈과 API 입출력을 준비했습니다.

## 실행

`03-smart-planner` 폴더에서 실행합니다.

```powershell
uv sync --locked
uv run uvicorn main:app --app-dir src --reload --port 8000
```

[Swagger UI](http://127.0.0.1:8000/docs)에서 `POST /v1/planner/plans`를 엽니다. 빈 JSON 객체를 보내면 입력 검증 오류(422)가 나옵니다. 여행 플래너는 OpenAI API 키, PostgreSQL, 8001 포트의 MCP 서버가 있어야 실행되며, DB가 없으면 503을 반환합니다. 마케팅팀과 신사업 추진본부는 OpenAI API 키와 PostgreSQL만 있으면 됩니다.

Windows에서 `--reload` 없이 실행할 때는 `--loop asyncio:SelectorEventLoop`를 붙입니다. 기본 이벤트 루프에서는 psycopg가 DB에 연결하지 못합니다.

외부 연동을 시작할 때 [.env.example](.env.example)을 참고해 `.env`를 채웁니다. 체크포인트 테이블은 앱이 자동으로 만들지 않으므로, DB를 처음 준비할 때 `uv run python src/setup_db.py`를 한 번 실행합니다. [공용 MCP 서버](https://github.com/aiopenjh/ch5-mcp-server)의 주소는 `REMOTE_MCP_SSE_URL`로 지정하고, Slack 발송용 Webhook URL은 MCP 서버 쪽에만 둡니다.

## 코드 위치

| 확인할 내용 | 먼저 볼 파일 |
| --- | --- |
| 어떤 값을 보내야 하는가? | [여행 요청 형식](src/planner/presentation/schemas.py) → [라우터](src/planner/presentation/routers/v1/router.py) |
| 어디서 처리하는가? | [여행 서비스](src/planner/application/service.py) → [실행 엔진](src/planner/infrastructure/langgraph/engine.py) |
| 이전 기록은 어디에 남는가? | [여행 상태](src/planner/domain/state.py) · [DB 연결](src/shared/infra/database.py) |
| 응답이나 오류는 어디서 만드는가? | [공통 응답](src/shared/core/schemas.py) · [예외 처리기](src/shared/core/exception_handlers.py) |
| 서버가 어떤 서비스를 연결하는가? | [앱 시작](src/main.py) · [도메인별 의존성 연결](src/wiring/) |

아래는 2026-12-31에 두 서버를 켜고 실행한 결과입니다. Swagger UI에서 보낸 요청(curl)과 응답을 캡처했고, 로그는 관련 줄만 추려 MCP 세션 번호를 가렸습니다. Langfuse 화면은 같은 요청을 한 번 더 실행한 기록이라, 생성된 문장이 응답 캡처와 다릅니다. 체크하지 않은 항목은 아직 증빙을 첨부하지 않았습니다.

## 03 여행 플래너

[작업 폴더](src/planner/) · [라우터](src/planner/presentation/routers/v1/router.py) · [캡처 폴더](docs/screenshots/planner/)

- [x] MCP 서버 8001과 통합 앱 8000의 동시 기동 로그 ([텍스트](docs/screenshots/planner/server-log.txt))

  ![두 서버의 기동 로그와 플래너 요청 로그](docs/screenshots/planner/server-log.png)

- [x] `POST /v1/planner/plans`의 `WAITING_APPROVAL` 및 `is_interrupted` 값

  ![강릉 일정 생성 응답, WAITING_APPROVAL](docs/screenshots/planner/01-create.png)

- [x] `POST /v1/slack/interactions`로 재개한 `CONFIRMED` 결과

  Slack 버튼이 보내는 것과 같은 형식의 모의 요청입니다. 화면에서 잘린 `payload`의 내용은 다음과 같습니다.

  ```json
  {"type": "block_actions", "user": {"id": "U1", "name": "director_kim"}, "actions": [{"value": "{\"thread_id\": \"gangneung_trip_01\", \"action\": \"APPROVE\"}"}]}
  ```

  ![Slack 버튼 모의 요청으로 승인, CONFIRMED](docs/screenshots/planner/02-slack-approve.png)

- [ ] Slack 승인 카드 수신 화면
- [x] `POST /v1/planner/plans/{thread_id}/approval`의 승인·수정·반려 처리

  수정(`MODIFY`): 의견과 새 예산을 반영해 다시 계획하고 승인을 기다립니다. 수정 전 일정은 [생성 응답](docs/screenshots/planner/05-create-second.png)에 있습니다.

  ![수정 요청 뒤 다시 승인 대기](docs/screenshots/planner/06-modify.png)

  승인(`APPROVE`): 수정한 일정이 확정됩니다.

  ![승인 결과, CONFIRMED](docs/screenshots/planner/07-approve.png)

  반려(`REJECT`): 아래 롤백으로 다시 만든 일정을 반려했습니다.

  ![반려 결과, REJECTED](docs/screenshots/planner/04-reject.png)

- [x] `POST /v1/planner/plans/{thread_id}/rollback`의 체크포인트 복원 결과

  ![롤백 뒤 다시 만든 일정과 복원한 체크포인트](docs/screenshots/planner/03-rollback.png)

- [x] Langfuse 트레이스

  일정 생성, 승인 재개, 롤백이 `thread_id`와 같은 이름의 세션 하나로 묶입니다.

  ![강릉 일정 세션의 실행 순서와 도구 호출 결과](docs/screenshots/planner/09-langfuse-session.jpg)

  실행마다 붙인 태그입니다. 위에서부터 롤백, 승인 재개, 신사업 추진본부, 마케팅팀, 일정 생성입니다.

  ![다섯 실행의 태그 목록](docs/screenshots/planner/10-langfuse-tags.jpg)

## 04 마케팅팀

[작업 폴더](src/marketing/) · [라우터](src/marketing/presentation/routers/v1/router.py) · [캡처 폴더](docs/screenshots/marketing/)

- [x] `POST /v1/marketing/campaigns`의 201 응답, `final_output`, `execution_history`

  ![마케팅 캠페인 응답, COMPLETED](docs/screenshots/marketing/01-campaign.png)

- [x] 팀장이 트렌드 조사, 카피 작성, 종료를 선택한 이유와 순서를 보여주는 라우팅 로그 ([텍스트](docs/screenshots/marketing/server-log.txt))

  ![팀장의 라우팅 로그](docs/screenshots/marketing/server-log.png)

- [x] 작업자가 일을 마칠 때마다 팀장에게 돌아오는 Langfuse 트레이스

  ![마케팅팀의 Langfuse 트레이스](docs/screenshots/marketing/02-langfuse-trace.jpg)

## 05 신사업 추진본부

[작업 폴더](src/business/) · [라우터](src/business/presentation/routers/v1/router.py) · [F&B 서브그래프](src/business/infrastructure/langgraph/subgraphs/fnb_team.py) · [캡처 폴더](docs/screenshots/business/)

- [x] `POST /v1/business/projects`의 201 응답, `LAUNCH_READY`, 디저트 사양과 원가율

  ![신사업 프로젝트 응답, LAUNCH_READY](docs/screenshots/business/01-project.png)

- [x] 본부에서 하위 F&B 팀으로 위임하고 결과를 돌려받는 흐름이 보이는 서버 로그 ([텍스트](docs/screenshots/business/server-log.txt))

  ![본부와 F&B 팀의 위임 로그](docs/screenshots/business/server-log.png)

- [x] 본부 실행 안에 F&B 팀 서브그래프가 함께 기록된 Langfuse 트레이스

  ![신사업 추진본부의 Langfuse 트레이스](docs/screenshots/business/02-langfuse-trace.jpg)
