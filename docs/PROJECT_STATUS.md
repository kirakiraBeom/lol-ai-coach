# LOL AI COACH MCP — 개발 현황

- 작성 기준: 2026-12-11 (KST)
- 저장소: https://github.com/kirakiraBeom/lol-ai-coach
- 브랜치: `main`
- 확인한 코드 HEAD: `b51e80ecdde9396e5432094576f1124d51cd3f29`
- 로컬 Git 상태: STEP 5 예외 처리 1차 구현 및 기존 테스트 검증 사용자 보고; 미푸시 변경의 실제 diff 및 working tree 상태 미확인.
- 현재 단계: DAY 8 PART 4-2 STEP 1~4 완료, STEP 5 예외 처리 자동 테스트 진행 예정.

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
| DAY 8 PART 4-2 MCP 최종 통합 테스트 | 진행 중: STEP 1~4 완료, STEP 5 진행 중 |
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
- [ ] STEP 5 예외 처리 자동 테스트 및 Inspector 오류 응답 검증.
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
| 5 | 예외 처리 개선 | 1차 구현 및 기존 테스트 검증 사용자 보고, 신규 테스트 예정 |
| 6 | 입력값 및 경계값 검증 | 예정 |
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

### STEP 5 현재 상태 및 다음 작업

- 2026-12-11 사용자 보고: `server.py` 예외 처리 1차 구현 및 기존 회귀 검증 완료(서버 9개, 전체 49개 기준). GitHub 코드 HEAD에는 아직 해당 수정이 없으며 로컬 diff 및 실행 시간은 미확인.
- 예정/보고된 변경: ToolError 재발생, sqlite3.Error, JSONDecodeError, PermissionError 처리, get_database_status에 공통 데코레이터 적용. 신규 로그는 원본 예외 문자열 대신 함수명과 고정 메시지를 사용.
- 다음: `tests/test_server.py`에 Mock side_effect 기반 예외 처리 테스트 추가, 기존 HTTP/Timeout/RequestError/FileNotFoundError/ValueError 처리 및 신규 예외 분기 검증. 이후 Inspector 오류 응답 확인 및 코드 커밋.
- STEP 5 완료 전까지 신규 테스트 통과 및 예외 처리 코드 Push는 미확인 상태로 유지한다.

## 8. 문서 운영

`HANDOFF_LOG.md`의 새 기록을 확인하고 이 문서를 갱신한다. 아직 로컬에서 실행하지 않은 테스트는 통과로 표시하지 않는다. 문서 작성 이후 발생한 커밋은 다음 작업에서 확인한다. 사용자 승인 범위 내에서 관리 문서는 연결 도구로 직접 갱신하고 문서 전용 커밋으로 분리한다.
