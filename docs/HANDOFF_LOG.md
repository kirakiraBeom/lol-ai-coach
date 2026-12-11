# LOL AI COACH MCP — 세션 인수인계 기록

최신 기록을 위에 추가한다. 이미 반영된 기록은 지우지 않고 상태만 표시한다. 비밀값, 전체 로그, 실제 플레이어 정보는 남기지 않는다.

## H-20261211-08 — STEP 6-3 완료 결정과 숫자 입력 테스트 재현 결과

- 확인 일시: 2026-12-11 15:43 KST
- 확인 코드: `b10bd4ac2641db498b8a158cc1cb2bdd1cbd42fd`의 `server.py`, `tests/test_server.py`. 작업 시작 시 미커밋 변경 없었고 로컬은 `origin/main`(`4012d4b`)보다 1커밋 앞섰다.
- 사용자 전달: 01-2 세션에서 STEP 6-3 완료를 확정했고 다음은 STEP 6-4 Pydantic과 MCP Input Schema다. 사용자 테스트 보고는 신규 7개, 서버 35개, 전체 75개 통과다.
- Codex 직접 확인: 현재 커밋은 공통 경기 수 검사를 도구 3개에 적용하고 KDA 정수 검사와 신규 자동 테스트 7개를 추가했다. 챔피언 조합 도구는 공통 검사 호출이 빠져 있다.
- Codex 직접 실행: 신규·서버·전체 단위 테스트에서 동일한 챔피언 조합 테스트 항목이 실패했다. 전체 75개 실행(0.387초), 실패 5건·오류 2건. `pip check` 통과. 비밀값 자동 읽기를 끄고 가짜 조회 함수와 임시 DB로 검증했다.
- 01-2 세션 확인 사항: 사용자 실행의 코드 버전과 현재 커밋의 차이, 챔피언 조합 도구 공통 검사 적용 여부를 확인한다.

## H-20261211-07 — STEP 6-1·6-2 완료와 관리 문서 작성 담당 변경

- 확인 일시: 2026-12-11 10:42 KST
- 단계 확정(사용자 전달): 01-2 메인 개발 세션에서 STEP 6-1 Riot ID 정규화 및 STEP 6-2 선택적 경기 ID 검증 완료를 확정했다. 다음은 STEP 6-3 숫자 입력과 경계값 검증이다.
- 확인 코드: `df0a28a`에서 `normalize_riot_id()`를 프로필·최근 경기 조회에 적용하고 테스트 4개를 추가했다. HEAD `c61e50dfb4e7ede5e724791f89597bc48649c12c`에서 `normalize_match_id()`를 타임라인 분석에 적용하고 경기 ID 테스트 5개를 추가했다.
- 사용자 실행 보고: 서버 28개, 전체 68개 통과. 실행 시각과 소요 시간은 미확인이다.
- Codex 직접 실행: 프로젝트 `.venv`에서 서버 28개(0.120초), 전체 68개(0.313초) 통과. `pip check` 정상. 실제 Riot 요청의 실행과 운영 DB 변경 없이 검증했다.
- 문서 운영 변경: Codex가 로컬 관리 문서를 작성하고 ChatGPT 01~05 세션은 GitHub 문서 조회와 인수인계 전달을 담당한다. 과거 원격 직접 편집 위임 기록은 이력으로 보존하며, 현재 규칙은 `AGENTS.md`와 `PROJECT_GUIDE.md`를 따른다.

## H-20261211-06 — STEP 5 완료 및 STEP 6 인계

- 확인 일시: 2026-12-11 09:59 KST
- 대상: 01-2 메인 개발 / 04 코드 리뷰
- 단계 확정(사용자 전달): 01-2 메인 개발 세션에서 STEP 5 완료 및 STEP 6 입력값·경계값 검증 진입을 확정했다.
- 검증 코드에 해당하는 커밋: `28ecb204005bf69f0d394a45ef2a2810238db259`. 이전 검증 당시의 `server.py`와 `tests/test_server.py` 내용이 이 커밋과 일치한다. 신규 자동 테스트 10개의 사용자 실행 결과와 Codex 재실행 결과는 H-20261211-05에 기록돼 있다.
- Inspector 검증 완료(사용자 보고): 오류 응답이 표시됐고 이후 서버 연결도 유지됐다. 사용 입력값, 정확한 실행 시각, 실행 당시 Git HEAD는 미확인이다.
- 문서 운영: Codex 연동 완료 및 기존 운영 위임은 H-20261211-04와 H-20261211-02를 참조한다. 이번에는 사용자 보고와 Codex 직접 확인을 구분하여 상태 문서와 인수인계 기록만 로컬에 갱신했다.

## H-20261211-05 — STEP 5 신규 오류 테스트 10개 확인

- 확인 일시: 2026-12-11 09:56:37 KST(Codex 실행 시작)
- 대상: 01 메인 개발 / 04 코드 리뷰
- 상태: 로컬 `PROJECT_STATUS.md`에 반영
- 검증 대상: 로컬 HEAD `b51e80ecdde9396e5432094576f1124d51cd3f29`와 기존 미커밋 `server.py`, `tests/test_server.py`.
- 직접 확인: `handle_tool_errors()`의 SQLite·JSON·권한 오류 처리와 `get_database_status()` 적용, 사용자가 추가한 `TestToolErrorHandling` 테스트 10개를 확인했다. 앞선 09:42 검증 때보다 서버와 전체 테스트가 각각 10개 늘었다.
- 사용자 실행 보고(2026-12-11 KST): `python -m unittest discover -s tests -v`에서 전체 59개(서버 19개, 신규 10개 포함) 통과, 0.297초, `OK`.
- Codex 직접 실행: 프로젝트 `.venv`에서 서버 19개(신규 10개 포함, 0.065초), 전체 59개(0.325초) 통과. 두 실행 모두 `OK`. 비밀 설정 파일 자동 읽기를 끄고, 가상 오류와 임시 SQLite DB로 확인했다.
- 남은 확인: Inspector 화면에서 오류 응답을 확인하는 검증은 미확인이다.

## H-20261211-04 — STEP 5 서버·전체 테스트 재검증 및 Codex 연동

- 확인 일시: 2026-12-11 09:42:15 KST(검증 시작)
- 대상: 01 메인 개발 / 04 코드 리뷰
- 상태: 로컬 `PROJECT_STATUS.md`에 반영
- 검증 대상: 로컬 HEAD `b51e80ecdde9396e5432094576f1124d51cd3f29` 및 기존 미커밋 `server.py`. Python 소스와 테스트 파일은 이 작업에서 수정하지 않았다.
- 직접 확인: 기존 `ToolError` 재발생, SQLite·JSON·권한 예외 변환, `get_database_status()` 공통 데코레이터 적용. `tests/test_server.py`에 `TestToolErrorHandling`과 신규 테스트 10개는 없다.
- 직접 검증: 프로젝트 `.venv` 서버 9개(0.077초), 전체 49개(0.376초) 통과, `pip check` 정상. 목표인 서버 19개·전체 59개보다 각각 10개 적게 실행됐다. dotenv 로딩을 비활성화하고 HTTP Mock과 임시 SQLite DB를 사용했다.
- Codex 연동 완료: 이 작업에서 로컬 코드 확인, `.venv` 테스트 실행, 관리 문서 갱신을 수행했다.
- 01 세션 확인 사항: 신규 테스트가 포함된 작업 트리 또는 커밋 확인. 현재 Inspector 오류 응답은 미확인이며 신규 예외 분기별 자동 검증은 미검증이다.

## H-20261211-03 — 로컬 프로젝트 상태 및 단위 테스트 검증

- 확인 일시: 2026-12-11 09:37:42 KST(테스트 시작)
- 대상: 01 메인 개발 / 04 코드 리뷰
- 상태: 로컬 `PROJECT_STATUS.md`에 반영
- 확인 코드: 로컬 HEAD `b51e80ecdde9396e5432094576f1124d51cd3f29` 및 기존 미커밋 `server.py`. GitHub `main`의 추가 1커밋 `fbcadc7`은 문서 전용이다.
- 직접 확인: `server.py::handle_tool_errors()`에서 `ToolError` 재발생, SQLite·JSON·권한 오류 변환, `get_database_status()`의 데코레이터 적용을 확인했다. 이번 변경 파일은 상태 문서와 인수인계 문서이며 Python 함수 수정은 없었다.
- 직접 검증: 프로젝트 `.venv`에서 전체 단위 테스트 49개(서버 9개) 통과, 2.258초. `python -m pip check` 정상. dotenv 로딩 비활성화, HTTP Mock, 임시 SQLite DB로 실행했다.
- 미검증: STEP 5 신규 예외 분기별 자동 검증과 현재 작업 트리의 Inspector 오류 응답, stdout/stderr 분리 실측, 실제 Riot API 및 운영 DB 동작.
- 01 세션 확인 사항: 기존 계획의 예외 분기 테스트 및 Inspector 오류 응답 확인 후 STEP 5 완료 여부를 판단한다.

## H-20261211-02 — 프로젝트 관리 문서 자동 갱신 운영

- 작성일: 2026-12-11 (KST)
- 출발 → 대상: 01 메인 개발 → 전체 세션
- 상태: PROJECT_STATUS.md 및 PROJECT_GUIDE.md에 반영
- 확인 코드 커밋: `b51e80ecdde9396e5432094576f1124d51cd3f29`
- 결정: 사용자 요청에 따라 관리 문서(PROJECT_STATUS.md, HANDOFF_LOG.md, PROJECT_GUIDE.md)의 직접 갱신을 위임받음. 의미 있는 작업 완료 및 검증 보고 시 최신 GitHub 문서를 읽고 기존 기록을 보존하여 문서 전용 커밋으로 갱신한다.
- 범위 제한: 소스 수정, 코드 커밋/Push, 로드맵 변경은 별도 승인 필요. README 변경은 기능/사용법 변경 단계에서 검토한다. 로컬 미푸시 코드 및 실행은 직접 확인한 것으로 기록하지 않는다.
- 동기화: 원격 문서 커밋 이후 사용자는 로컬 코드 변경을 보존하며 Git 동기화한다. 충돌 또는 권한 오류 시 자동 덮어쓰기 금지.
- 다음 작업: STEP 5 예외 처리 자동 테스트.

## H-20261211-01 — MCP 통합 검증, Tool Annotations 및 예외 처리 1차 구현

- 작성일: 2026-12-11 (KST)
- 출발 → 대상: 01 메인 개발 → 01 다음 작업 / 04 코드 리뷰
- 상태: PROJECT_STATUS.md에 반영
- 단계: DAY 8 PART 4-2 STEP 1~4 완료, STEP 5 진행 중
- 확인 코드 커밋: `82ddab6` (Logging), `b51e80e` (Annotation 및 테스트)
- GitHub 직접 확인: Annotation 관련 server.py, tests/test_server.py 및 신규 비동기 테스트 4개. STEP 5 변경은 아직 원격 미반영.
- 사용자 검증 보고: Logging force=True 적용 후 형식 및 stdout/stderr 분리 정상, pip check 정상, Inspector Tool 11개 정상 호출. Annotation 11개 및 대표 Tool 4개 정상, 서버 테스트 9개 및 전체 49개 통과. 정확한 최종 실행 시간 미전달.
- STEP 5 사용자 보고: 예외 처리 1차 구현 및 기존 테스트 검증 완료. ToolError 재발생, SQLite/JSON/권한 예외 분기, get_database_status 데코레이터 추가는 로컬 구현 보고 기준이며 실제 diff 미확인.
- 미확인 사항: STEP 5 신규 자동 테스트, Inspector 오류 응답, 로컬 변경의 최종 코드 커밋.
- 다음 작업: Mock side_effect 기반 예외 처리 테스트 작성.

## H-20261210-01 — MCP 통합 검증 및 Tool Annotations 구현

- 작성일: 2026-12-10 (KST)
- 출발 → 대상: 01 메인 개발 → 01 다음 작업
- 상태: PROJECT_STATUS.md 반영 대기
- 단계: DAY 8 PART 4-2 STEP 1~4 완료
- 확인 코드 커밋: Logging 수정 `82ddab6`, Annotation 구현 및 테스트 커밋은 확인 대기
- 변경 파일: `logging_config.py`, `server.py`, `tests/test_server.py`
- 수정 내용:
  - `force=True`를 적용하여 기존 Logging Handler의 영향을 제거.
  - MCP SDK 2.3.0의 ToolAnnotations 인터페이스 및 Alias 직렬화 확인.
  - 전체 MCP Tool 11개에 실제 동작 특성에 맞는 Annotation 적용.
  - IsolatedAsyncioTestCase 기반 메타데이터 테스트 4개 추가.
- 사용자 검증 보고:
  - Logging 형식 및 stdout/stderr 분리 정상.
  - pip check 정상.
  - MCP Inspector 연결 및 전체 Tool 11개 정상 호출.
  - Annotation 적용 후 전체 메타데이터 및 대표 Tool 4개 정상 호출.
  - 서버 테스트 9개, 전체 단위 테스트 49개 통과.
- GitHub 직접 확인: Logging 수정 커밋 및 기존 소스 확인.
- 미확인 사항: Annotation 관련 최종 커밋 해시, Push 상태 및 정확한 테스트 실행 시간.
- 다음 작업: STEP 5 예외 처리 개선 및 자동 테스트.

## H-20261208-02 — PART 4-1 코드 안정화 및 Git 동기화

- 작성일: 2026-12-08 (KST)
- 출발 → 대상: 01 메인 개발 → 01 다음 작업 / 04 코드 리뷰
- 상태: `PROJECT_STATUS.md` 초기 문서에 반영됨
- 단계: DAY 8 PART 4-1 → PART 4-2 준비
- 확인 코드 HEAD: `af38814891a681b28b3bdd6e4be423ecb6a1fab1`
- 주요 변경: `riot_api.py`, `server.py`, `tests/test_riot_api.py`, `requirements.txt`, `logging_config.py`
- 결과: 최대 재시도 3회(최초 포함 최대 4회 요청), 429 Retry-After 정수 0~10초 정책, 서버 실행 위치 이동, 요구 패키지 버전 고정, 로그 포맷 개선.
- 사용자 검증 보고: 전체 unittest 45개 통과, 0.250초. 최종 Git 상태 `origin/main` 동기화 및 working tree clean.
- GitHub 직접 확인: HEAD, 위 코드의 주요 변경, Tool 정의 11개. 실제 Inspector 최종 검증을 의미하지는 않음.
- 잔여 사항: 최종 HEAD 기준 테스트와 pip check, stdout/stderr 실측, Inspector 회귀 결과 확인; 중복 import 및 잘못된 재시도 주석 정리. 자세한 내용은 상태 문서 참조.
- 다음 작업: PART 4-1 검증 결과 정리 후 PART 4-2 통합 테스트.

## H-20261208-01 — Riot API 재시도 단위 테스트 디버깅

- 작성일: 2026-12-08 (KST)
- 출발 → 대상: 02 디버깅 → 01 메인 개발
- 상태: `PROJECT_STATUS.md` 초기 문서에 반영됨
- 단계: DAY 8 PART 4-1
- 오류: `test_retry_exhausted()`의 `AssertionError: 4 != 3`
- 원인: 최초 호출을 포함하는 전체 요청 횟수와 추가 재시도 횟수의 혼동. 실제 구현은 최대 재시도 3회.
- 변경 파일: `tests/test_riot_api.py`
- 변경 내용: `mock_get.call_count` 기대값 4, `mock_sleep.call_count` 기대값 3. 해당 디버깅에서 Riot API 구현 변경 없음.
- 사용자 검증 보고: 신규 테스트 6개 모두 통과(0.007초).
- 학습: Retry, Mock, Patch, call_count, 최초 요청과 재시도 횟수 구분.
- 다음 작업: 전체 회귀 테스트(후속 기록에서 45개 통과 보고 완료).

---

## 신규 기록 템플릿

아래 템플릿을 복사해 문서 상단에 추가한다. 확인할 수 없는 항목은 미확인 또는 해당 없음으로 적는다.

```markdown
## H-YYYYMMDD-NN — 작업 제목

- 작성일: YYYY-MM-DD (KST)
- 출발 → 대상: 세션 이름 → 세션 이름
- 상태: 미반영 / 반영됨 / 보류
- 단계:
- 확인 코드 커밋(또는 로컬 미커밋):
- 작업 목적:
- 변경 파일 및 함수:
- 원인 및 결정:
- 수정 내용:
- 검증 명령 및 결과(직접 확인/사용자 보고/미검증):
- 미해결 문제 및 주의 사항:
- 다음 작업:
```
