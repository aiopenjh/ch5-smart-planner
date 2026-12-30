# Smart Planner

여행 플래너, 바이럴 마케팅팀, 신사업 추진본부가 FastAPI 앱 하나를 공유합니다. 현재 6개 POST 경로를 등록해 두었습니다. 업무 로직을 작성하기 전에는 각 경로가 HTTP 501을 반환합니다.

## 실행

`03-smart-planner` 폴더에서 실행합니다.

```powershell
uv sync --locked
uv run uvicorn src.main:app --reload --port 8000
```

[Swagger UI](http://127.0.0.1:8000/docs)에서 등록한 경로를 볼 수 있습니다. 실제 연동 단계에서 `.env.example`을 참고해 로컬 `.env`를 채우세요. MCP 도구는 별도 서버의 `http://127.0.0.1:8001/sse`를 사용합니다. Slack 발송용 Webhook URL은 MCP 서버 쪽에만 둡니다.

## 코드 위치

- [src/shared](src/shared/)에 공통 설정과 로거, 응답, 예외, DB, 모델, 원격 MCP, Langfuse 모듈을 둡니다. 연결 풀과 관제 연동은 구현 전입니다.
- 각 도메인의 `domain/`은 상태와 인터페이스, `application/`은 서비스, `infrastructure/`는 그래프와 외부 연동, `presentation/`은 라우터를 담당합니다.
- [src/wiring](src/wiring/)에서 도메인별 라우터를 [src/main.py](src/main.py)의 앱에 등록합니다. 이곳에서 서비스 의존성도 연결할 예정입니다.

아래 항목은 구현 후 증빙을 첨부할 자리입니다. 캡처에서 API 키, 접속 정보와 개인 정보를 가려 주세요.

## 03 여행 플래너

[작업 폴더](src/planner/) · [라우터](src/planner/presentation/router.py) · [캡처 폴더](docs/screenshots/planner/)

- [ ] MCP 서버 8001과 통합 앱 8000의 동시 기동 로그
- [ ] `POST /v1/planner/plans`의 `WAITING_APPROVAL` 및 `is_interrupted` 값
- [ ] Slack 승인 카드 수신과 `POST /v1/slack/interactions`로 재개한 `CONFIRMED` 결과
- [ ] `POST /v1/planner/plans/{thread_id}/approval`의 승인·수정·반려 처리
- [ ] `POST /v1/planner/plans/{thread_id}/rollback`의 체크포인트 복원 결과와 Langfuse 트레이스

## 04 마케팅팀

[작업 폴더](src/marketing/) · [라우터](src/marketing/presentation/router.py) · [캡처 폴더](docs/screenshots/marketing/)

- [ ] `POST /v1/marketing/campaigns`의 201 응답, `final_output`, `execution_history`
- [ ] 팀장이 트렌드 조사, 카피 작성, 종료를 선택한 이유와 순서를 보여주는 라우팅 로그

## 05 신사업 추진본부

[작업 폴더](src/business/) · [라우터](src/business/presentation/router.py) · [F&B 서브그래프](src/business/infrastructure/subgraphs/fnb_team.py) · [캡처 폴더](docs/screenshots/business/)

- [ ] `POST /v1/business/projects`의 201 응답, `LAUNCH_READY`, 디저트 사양과 원가율
- [ ] 본부에서 하위 F&B 팀으로 위임하고 결과를 돌려받는 흐름이 보이는 서버 로그
