# LOL AI COACH MCP — 개발 현황

- 확인 기준: 2026-12-11 15:43 KST
- 저장소: https://github.com/kirakiraBeom/lol-ai-coach
- 브랜치: `main`
- 리베이스된 검증 대상 코드 커밋: `5d120b338989421058eae45da76f235b4ef3c6c1`
- 현재 검증 대상 코드: `b10bd4ac2641db498b8a158cc1cb2bdd1cbd42fd`. 원격 `main`과 로컬 `origin/main`은 `4012d4b`로 일치하고 로컬 코드가 1커밋 앞선다. 작업 시작 시 미커밋 변경은 없었다.
- 현재 단계: 01-2에서 STEP 6-3 완료 확정, 다음은 STEP 6-4 Pydantic과 MCP Input Schema. 현재 커밋의 테스트 재실행에서 실패 1개 항목을 확인했다.

## 1. 개발 로드맵

| 단계 | 상태 |
|---|---|
| DAY 1 Python 환경 구축 | 완료(기존 인계) |
| DAY 2 Git/GitHub 연동 | 완료(기존 인계) |
| DAY 3 Riot 계정 API | 완료(기존 인계) |
| DAY 4 랭크 및 최근 경기 조회 | 완료(기존 인계) |
| DAY 5 듀오 경기 분석 | 완료(기존 인계) |
| DAY 6 경기 타임라인 분석 | 완료(기존 인계) |
| DAY 7 SQLite | 완료(기존 인계) |
| DAY 8 PART 1 MCP 기본 서버 | 완료(기존 인계) |
| DAY 8 PART 2 Riot API 및 듀오 서비스 | 완료(기존 인계) |
| DAY 8 PART 3-1 타임라인 서비스 | 완료(기존 인계) |
| DAY 8 PART 3-2 누적 분석 및 CLI 리팩토링 | 완료(기존 인계) |
| DAY 8 PART 4-1 서버 안정화 | 완료(코드 확인 및 사용자 실행 보고) |
| DAY 8 PART 4-2 MCP 최종 통합 테스트 | 진행 중. STEP 1~5 완료, STEP 6 진입 |
| DAY 9 ChatGPT 연동 | 예정 |
| DAY 10 최종 완성 | 예정 |

## 2. 기술 환경

- Windows / VSCode / PowerShell / Python `.venv`, `D:\lol-ai-coach`.
- Riot Personal API 승인 완료(사용자 보고).
- GitHub `requirements.txt` 확인: `mcp==2.3.0`, `mcp-types==2.3.0`, `httpx==0.28.1`, `python-dotenv==1.2.4` 등 고정.
- MCP 2.3.0 `MCPServer` 및 stdio 구조 유지. Inspector 연결 및 Tool 11개 호출, Annotation 적용 후 메타데이터 11개 및 대표 Tool 4개 재호출 성공(사용자 보고).

## 3. 코드 지도

| 파일 | 역할 |
|---|---|
| `riot_api.py` | Riot API 공통 요청, 계정·랭크·경기·타임라인 조회, 캐시, 제한적 429 재시도 |
| `logging_config.py` | 로그 수준, 날짜·모듈·메시지 형식, stderr 설정 |
| `server.py` | MCP 도구 등록, 입력 검증 일부, 예상 가능한 예외 변환, stdio 실행 |
| `coach_service.py` | MCP/CLI에서 재사용하는 코칭 서비스 |
| `database.py` | SQLite 저장/조회 및 캐시 관리 |
| `analyzer.py` | 경기 및 듀오 분석 |
| `timeline.py` | 경기 이벤트 및 타임라인 분석 |
| `history.py` | 누적 듀오 경기 통계 분석 |
| `main.py`, `duo.py`, `timeline_report.py`, `history_report.py`, `cache_manager.py` | CLI 및 보고서/캐시 관리 |
| `tests/` | unittest 테스트 |
| `requirements.txt` | 패키지 버전 고정 |
| `README.md` | 프로젝트 설명(일부 예전 진행 상태가 남아 있어 갱신 예정) |

위 지도는 개략적이다. 작업 전 해당 최신 소스를 읽고 함수 시그니처와 동작을 확인한다.

## 4. DAY 8 PART 4-1 결과

### GitHub 코드에서 직접 확인(2026-12-08)

- `riot_api.py`: `MAX_RETRIES = 3`, `MAX_RETRY_DELAY = 10`, 최초 요청 포함 총 최대 4회, 유효한 정수 Retry-After 0~10초만 대기 후 재시도. 429 이외 상태는 기존 `raise_for_status()` 처리. API 호출별 정책이며 공유 rate-limit 대기 상태는 별도 구현하지 않음.
- `logging_config.py`: `configure_logging(level=logging.INFO)`, 날짜 및 시간 출력 형식, `stream=sys.stderr`.
- `server.py`: 모든 도구 정의 뒤에 `main()` 및 `if __name__ == "__main__":` 위치. MCPServer/stdio 구조 유지. HTTP/Timeout/RequestError/FileNotFoundError/ValueError 처리 데코레이터 존재.
- `requirements.txt`: 실제 패키지 버전 목록으로 수정됨.
- `tests/test_riot_api.py`: 6개 테스트 존재. 연속 429는 API 호출 4회, sleep 호출 3회 기대값으로 검증.

### 사용자 실행 보고(2026-12-08)

`python -m unittest discover -s tests -v` → `Ran 45 tests in 0.250s`, `OK`. 이 실행은 당시 최종 HEAD 확정 전 이루어졌다. 이후 2026-12-08 전체 45개(0.233초) 및 pip check 정상, `force=True` 적용 후 전체 45개 및 로그 형식·stdout/stderr 분리 정상(사용자 보고, 후자 실행 시간 미전달). 아래 표는 당시 기준이다.

| 파일 | 통과 |
|---|---:|
| `test_analyzer.py` | 5 |
| `test_coach_service.py` | 14 |
| `test_database.py` | 5 |
| `test_history.py` | 3 |
| `test_riot_api.py` | 6 |
| `test_server.py` | 5 |
| `test_timeline.py` | 7 |
| 합계 | 45 |

### Git 커밋

- `82ddab6` — `fix: enforce consistent stderr logging configuration`
- `af38814` — `refactor: improve logging configuration`
- `af697f6` — `fix: stabilize MCP startup and handle Riot API rate limits`
- `98eb08c` — `test: add cumulative history service tests`
- `e764c3b` — `refactor: reuse history analysis service in CLI`
- `f38be4e` — `feat: add cumulative duo history analysis tool`

## 5. MCP Tool 목록(서버 소스 기준 11개)

| Tool | 역할 |
|---|---|
| `test_connection` | 연결 확인 |
| `calculate_kda` | KDA 계산 |
| `get_database_status` | SQLite 상태 조회 |
| `get_player_profile` | 개인 랭크 조회 |
| `get_duo_profile` | 등록 듀오 정보 조회 |
| `get_recent_matches` | 최근 경기 조회 |
| `analyze_duo_matches` | 듀오 경기 분석 |
| `get_champion_combinations` | 조합 분석 |
| `analyze_match_timeline` | 타임라인 분석 |
| `collect_duo_history` | SQLite 경기 데이터 수집 및 저장 |
| `analyze_duo_history` | 누적 듀오 분석 |

도구 정의 11개 확인은 실제 Inspector 등록/호출 11개 확인과 구분한다.

## 6. 잔여 확인 및 개선 사항

- [x] PART 4-1 잔여 단위 테스트 및 pip check 확인(사용자 보고; 최종 PART 4-2 변경 후 재검증 예정).
- [x] 기존 RichHandler로 인해 basicConfig 설정이 적용되지 않는 현상 확인 및 `force=True` 수정, stdout/stderr 분리와 로그 형식 검증(사용자 보고, 수정 커밋 확인).
- [x] Inspector Tool 11개 등록 및 정상 호출, Annotation 적용 후 대표 Tool 4개 재호출(사용자 보고).
- [x] STEP 5 예외 처리 자동 테스트와 Inspector 오류 응답·연결 유지 확인(Inspector는 사용자 보고).
- [ ] 최종 PART 4-2 코드 기준 전체 테스트, pip check, Inspector 회귀 검증.
- [ ] `riot_api.py` 주석의 '최대 재시도 2회'를 실제 상수 3회와 일치시키기(동작 변경 불필요).
- [ ] `server.py`의 중복 `coach_service` import 정리.
- [ ] README에서 SQLite/MCP 개발 상태 등 오래된 설명 갱신.

위 항목은 코드에서 확인한 개선점 또는 미전달 검증 결과이며 모두 실제 결함이라고 단정하지 않는다.

## 7. DAY 8 PART 4-2 진행 상태

| STEP | 작업 | 상태 |
|---|---|---|
| 1 | PART 4-1 잔여 실행 검증 | 완료 |
| 2 | MCP Tool 11개 정상 호출 통합 테스트 | 완료(사용자 보고) |
| 3 | Tool Annotations 개념 및 SDK 인터페이스 확인 | 완료 |
| 4 | Tool Annotations 구현 및 자동 테스트 | 완료 |
| 5 | 예외 처리 개선 | 완료(01-2 메인 개발 세션 확정) |
| 6 | 입력값 및 경계값 검증 | 진행 중. STEP 6-1~6-3 완료 확정, 다음은 STEP 6-4. STEP 6-3 재검증 이슈 확인 필요 |
| 7 | API Key 및 개인정보 보안 검토 | 예정 |
| 8 | 기존 코드 리팩토링 | 예정 |
| 9 | README.md 최신화 | 예정 |
| 10 | 최종 단위 테스트 및 Inspector 검증 | 예정 |
| 11 | 프로젝트 관리 문서 갱신 | 예정(중간 갱신 병행) |
| 12 | Git Commit & Push | 예정 |

### STEP 4 검증 근거

- GitHub 직접 확인: `b51e80e` (`feat: add MCP tool annotations and metadata tests`), `server.py` 및 `tests/test_server.py` 변경. 메타데이터 테스트 4개 추가.
- SDK 사용자 실행 결과: `mcp.list_tools()`는 인자 없는 비동기 메서드, Tool 객체 11개 반환. Annotation Python 필드는 snake_case, MCP Alias는 camelCase.
- 사용자 실행 보고: Annotation 11개, Inspector 대표 Tool 4개, 서버 테스트 9개 및 전체 테스트 49개 통과. 정확한 실행 시간 미전달. 직접 테스트 실행은 하지 않음.
- 테스트 구성: analyzer 5, coach_service 14, database 5, history 3, riot_api 6, server 9, timeline 7 (합계 49).

### STEP 6-3 완료 확정 및 현재 코드 검증

- 01-2 메인 개발 세션은 STEP 6-3 완료와 STEP 6-4 Pydantic과 MCP Input Schema 진입을 확정했다(사용자 전달). 현재 커밋에서 재현된 테스트 실패는 아래에 별도로 기록한다.
- `server.py`의 `validate_match_count()`는 경기 수가 1~20 사이 정수인지 검사한다. 현재 코드에서는 `get_recent_matches()`, `analyze_duo_matches()`, `collect_duo_history()` 3개가 이 함수를 호출한다. `calculate_kda()`는 킬·데스·어시스트가 정수인지 확인한다.
- `tests/test_server.py`에 `TestNumericInputValidation` 테스트 7개가 추가됐다. 사용자 실행 보고는 신규 7개, 서버 35개, 전체 75개 통과다. 사용자 실행 당시 커밋과 실행 시간은 미확인이다.
- Codex 직접 실행(2026-12-11 15:43:12 KST 시작, `b10bd4a`): 신규 테스트, 서버 테스트, 전체 테스트에서 모두 `test_champion_combinations_count_validation`이 실패했다. 전체 75개 실행(0.387초), 실패 5건·오류 2건은 모두 이 테스트의 입력별 검사와 마지막 호출 확인에서 발생했다. `pip check`는 통과했다.
- 원인: `get_champion_combinations()`는 공통 함수 없이 범위만 비교한다. 그래서 소수와 `True`가 검사에서 빠져나가고, 문자열과 `None`은 안내 메시지 대신 Python 자료형 오류를 일으킨다. 실제 Riot 요청과 운영 DB 변경 없이, 가짜 조회 함수와 임시 테스트 DB로 확인했다.
- 다음 단계는 STEP 6-4다. 넘어가기 전 01-2 세션에서 챔피언 조합 도구의 공통 검사 누락과 사용자 실행 결과가 나온 코드 버전을 확인할 필요가 있다. PART 4-2 최종 회귀 검증은 미완료다.

### 이전 단계 기록: STEP 6-1·6-2 완료

- STEP 6-1 `df0a28a`: `normalize_riot_id()`가 이름과 태그의 앞뒤 공백을 없애고 빈 값을 거부한다. `get_player_profile()`, `get_recent_matches()`에 적용했고 서버 테스트 4개를 추가했다.
- STEP 6-2 `c61e50d`: `normalize_match_id()`가 생략된 경기 ID를 허용하고, 값이 들어오면 앞뒤 공백을 제거한 뒤 형식을 검사한다. `analyze_match_timeline()`에 적용했다. 생략, 명시적 `None`, 정상 형식, 공백 정리, 잘못된 형식을 검증하는 테스트 5개를 추가했다.
- 사용자 실행 보고: 서버 28개, 전체 68개 통과. 정확한 실행 시각과 실행 시간은 미확인이다.
- Codex 직접 검증(2026-12-11 10:42:27 KST 시작, `c61e50d`): 프로젝트 `.venv`에서 서버 28개(0.120초), 전체 68개(0.313초) 통과. `pip check`도 정상이다. 비밀값 자동 읽기를 끄고, 요청을 가짜 함수로 바꿔 테스트했으며 DB 테스트는 임시 DB를 사용했다.
- 다음은 STEP 6-3이다. 숫자 입력이 허용 범위의 최솟값·최댓값과 바로 바깥에서 올바르게 처리되는지 검증한다. PART 4-2 최종 회귀 검증은 미완료다.

### 이전 단계 기록: STEP 5 완료와 STEP 6 진입

- 01-2 메인 개발 세션에서 STEP 5 완료와 STEP 6 진입을 확정했다(사용자 전달).
- `server.py`의 공통 오류 처리와 `get_database_status()` 적용, `tests/test_server.py`의 신규 자동 테스트 10개를 포함한 기존 코드 커밋 `28ecb204005bf69f0d394a45ef2a2810238db259`을 `5d120b338989421058eae45da76f235b4ef3c6c1`로 리베이스했다. 두 커밋의 Python 소스와 테스트 파일 내용은 동일하다.
- 사용자 보고(2026-12-11 10:02 KST): 리베이스 도중 전체 단위 테스트 59개 통과, 0.490초. 이전 사용자 및 Codex 실행 결과는 아래 이력에 남겼다.
- Inspector 오류 응답과 오류 발생 후 서버 연결 유지 확인 완료(사용자 보고). 정확한 실행 시각, 사용 입력 및 당시 HEAD는 미확인이다. PART 4-2 최종 회귀 검증은 남아 있다.
- 다음 작업은 STEP 6이다. MCP 도구에 정상 입력, 허용 범위 양 끝과 바로 바깥의 값을 넣어 예상한 응답을 확인한다.

### 이전 상태와 검증 이력

STEP 5 초기에는 사용자 보고로 예외 처리 1차 구현과 기존 서버 9개·전체 49개 통과를 확인했다. 당시 로컬 변경 내용과 실행 시간은 미확인이었고, 오류 분기를 자동으로 검사한 뒤 Inspector 응답을 확인하기로 했다.

### 이전 로컬 검증(09:56 KST)

- 로컬 HEAD는 `b51e80ecdde9396e5432094576f1124d51cd3f29`다. `origin/main`의 문서 전용 커밋 `fbcadc7`보다 1커밋 뒤다. 미커밋 파일은 `server.py`, `tests/test_server.py`, 관리 문서 두 개이며 `AGENTS.md`는 미추적이다. 스테이징한 변경은 없다.
- `server.py`의 공통 오류 처리 함수 `handle_tool_errors()`는 SQLite, JSON 형식, 파일 접근 권한 오류를 읽기 쉬운 `ToolError` 메시지로 바꾼다. 이미 만들어진 `ToolError`는 그대로 전달한다. 이 함수가 `get_database_status()`에 적용돼 있다.
- `tests/test_server.py`에서 사용자가 작성한 `TestToolErrorHandling` 테스트 10개를 확인했다. HTTP 상태 코드 7종, 응답 시간 초과, 연결 오류, 파일 없음, 잘못된 값, SQLite·JSON·권한 오류, 기존 `ToolError`와 예상치 못한 오류의 전달을 검사한다.
- 사용자 실행 보고(2026-12-11 KST): `python -m unittest discover -s tests -v`에서 전체 59개(서버 19개, 그중 신규 10개) 통과, 0.297초, `OK`.
- Codex 직접 실행(2026-12-11 09:56:37 KST 시작): 로컬 미커밋 `server.py`와 `tests/test_server.py`를 포함해 프로젝트 `.venv`에서 검증했다. `python -m unittest discover -s tests -p test_server.py -v`로 서버 19개(신규 10개 포함) 통과, 0.065초, `OK`. `python -m unittest discover -s tests -v`로 전체 59개 통과, 0.325초, `OK`.
- 비밀 설정 파일의 자동 읽기를 끄고 테스트용 가짜 키를 사용했다. 새 테스트는 가상 오류를 만들고 DB 함수를 가짜 함수로 바꿔 검사했다. 전체 테스트의 DB 검사는 임시 DB에서 실행됐다.
- Inspector 검증은 미확인이다. 다음 확인 후보는 Inspector에서 도구를 호출해 오류 메시지가 호출 화면까지 전달되는지 확인하는 것이다. STEP 5 전체 완료 확정은 사용자 또는 01 개발 세션에 따른다.

### 이전 로컬 검증(09:42 KST)

- 현재 단계는 DAY 8 PART 4-2 STEP 5(예외 처리 개선)다. Codex 연동 완료를 기록했다. 이 작업에서 Codex가 로컬 저장소 확인, 프로젝트 `.venv` 검증, 관리 문서 갱신을 수행했다.
- 로컬 HEAD는 `b51e80ecdde9396e5432094576f1124d51cd3f29`다. GitHub `main`은 로컬 `origin/main`과 동일한 문서 전용 커밋 `fbcadc7`까지 반영돼 있다. 작업 시작 시 `server.py`와 관리 문서 두 개는 미스테이징 수정, `AGENTS.md`는 미추적, 스테이징된 변경은 없었다. 최근 커밋 5개는 아래 목록과 동일하다.
- 로컬 `handle_tool_errors()`의 변경에서 기존 `ToolError` 재발생 및 `sqlite3.Error`, `json.JSONDecodeError`, `PermissionError`의 고정 문구 변환을 확인했다. `get_database_status()`에 공통 데코레이터를 적용한 것도 확인했다.
- 현재 `tests/test_server.py`에는 `TestMCPServer` 5개와 `TestMCPToolMetadata` 4개가 있다. 요청에 언급된 `TestToolErrorHandling` 클래스 및 신규 테스트 10개는 현재 작업 트리에 없다.
- 09:42:15 KST부터 프로젝트 `.venv`에서 `python -m unittest discover -s tests -p test_server.py -v` **9개 통과(0.077초)**, `python -m unittest discover -s tests -v` **49개 통과(0.376초)**, `python -m pip check` **No broken requirements found.** 세 명령 모두 종료 코드 0이었다. 테스트 목표인 서버 19개와 전체 59개보다 각각 10개 적게 실행됐다.
- dotenv 로딩을 비활성화하고 테스트용 가짜 키를 사용했다. HTTP 요청은 Mock으로 대체했고 SQLite 테스트는 임시 DB를 사용했다.
- 미확인: MCP Inspector 오류 응답. 신규 예외 분기별 자동 검증은 전용 테스트가 현재 작업 트리에 없어 미검증이다. 다음 확인 후보는 신규 테스트가 있는 코드 버전 및 Inspector 오류 응답이다. STEP 5는 진행 중이다.

### 이전 로컬 검증(09:37 KST)

### Git 및 코드 확인

- GitHub `main`과 로컬 원격 추적 참조 `origin/main`은 `fbcadc7875a5e3ddfb899eab863d2525e3d95f2c`로 확인했다. 로컬 `main`보다 1커밋 앞서며, 해당 커밋은 관리 문서 3개만 변경했다.
- 작업 시작 시 `server.py`와 `docs/HANDOFF_LOG.md`에 미스테이징 변경이 있었고 `AGENTS.md`는 미추적 상태였다. 스테이징된 변경은 없었다. 이번 동기화로 `docs/PROJECT_STATUS.md`가 추가로 수정됐다.
- `82ddab6`의 `logging_config.py::configure_logging()`은 `force=True`를 사용한다. `b51e80e`는 MCP 도구 11개의 Annotation과 비동기 메타데이터 테스트 4개를 추가했다.
- 로컬 `server.py::handle_tool_errors()`는 기존 `ToolError`를 다시 발생시키고 `sqlite3.Error`, `json.JSONDecodeError`, `PermissionError`를 고정 문구의 `ToolError`로 변환한다. 새 로그는 함수명과 고정 메시지를 사용한다. `get_database_status()`에도 데코레이터가 적용됐다.

### 직접 실행한 검증

- 2026-12-11 09:37:42 KST에 로컬 HEAD와 미커밋 `server.py`를 포함한 작업 트리에서 프로젝트 `.venv`의 `python -m unittest discover -s tests -v`를 실행했다. **49개 통과(2.258초)**. 서버 테스트 9개에는 도구 11개 등록과 Annotation 값·직렬화를 확인하는 테스트 4개가 포함된다.
- 프로젝트 `.venv`에서 `python -m pip check` 결과 **No broken requirements found.**
- 테스트 실행 시 dotenv 로딩을 비활성화하고 테스트용 가짜 키를 사용했다. HTTP 호출은 Mock으로 대체됐고 SQLite 테스트는 임시 DB에서 실행됐다.
- 미검증: STEP 5의 신규 예외 분기와 기존 `ToolError` 재발생 경로는 전용 테스트가 없다. 현재 작업 트리의 MCP Inspector 오류 응답·stdio 통합 동작, stdout/stderr 분리 실측, 실제 Riot API 및 운영 DB 동작도 이번에 검증하지 않았다. 이전 성공 보고는 인수인계 기록에 보존했다.
- 기존 다음 작업 후보는 Mock `side_effect` 기반 예외 테스트와 Inspector 오류 응답 확인이다. STEP 5 완료 확정은 사용자 또는 01 개발 세션에 따른다.

### 로컬 최근 커밋 5개

- `b51e80e` — `feat: add MCP tool annotations and metadata tests`
- `82ddab6` — `fix: enforce consistent stderr logging configuration`
- `e800d92` — `docs: establish project documentation and handoff workflow`
- `af38814` — `refactor: improve logging configuration`
- `af697f6` — `fix: stabilize MCP startup and handle Riot API rate limits`

## 8. 문서 운영

Codex 연동 완료. Codex가 로컬 관리 문서(AGENTS.md, docs/PROJECT_GUIDE.md, docs/PROJECT_STATUS.md, docs/HANDOFF_LOG.md)를 전담 작성한다. ChatGPT 01~05 세션은 GitHub 문서를 조회하고 결정과 검증 결과를 Codex에 전달한다. 로컬 개발이나 Codex 문서 작업 중 ChatGPT 세션은 원격 문서를 수정하거나 커밋하지 않는다. 예외적인 원격 편집은 사용자가 별도로 승인하고 작성 권한을 인계한 뒤에만 진행한다.

승인된 공유 절차는 코드 커밋 → Codex의 로컬 문서 갱신 → 문서 커밋 → 원격 상태 재확인 → Push 순서로 진행한다. 원격 변경, 예상하지 못한 로컬 변경, 충돌이 발견되면 변경을 보존하고 작업을 멈춰 보고한다.

단계와 다음 작업은 사용자 또는 01 메인 개발 세션이 확정한다. Codex는 사용자 보고와 직접 확인한 결과를 구분하고, 인수인계 기록을 보존한다.
