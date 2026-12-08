# LOL AI COACH MCP — 개발 현황

- 작성 기준: 2026-12-08 (KST)
- 저장소: https://github.com/kirakiraBeom/lol-ai-coach
- 브랜치: `main`
- 확인한 코드 HEAD: `af38814891a681b28b3bdd6e4be423ecb6a1fab1`
- 로컬 Git 상태: 사용자 보고 기준 `origin/main`과 동기화, working tree clean (문서 작성 전)
- 현재 단계: DAY 8 PART 4-1 코드 구현·커밋 완료, 실행 검증 잔여 항목 확인 후 PART 4-2 진입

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
| DAY 8 PART 4-1 서버 안정화 | 코드/커밋 완료, 일부 실행 검증 미기록 |
| DAY 8 PART 4-2 MCP 최종 통합 테스트 | 다음 단계 |
| DAY 9 ChatGPT 연동 | 예정 |
| DAY 10 최종 완성 | 예정 |

## 2. 기술 환경

- Windows / VSCode / PowerShell / Python `.venv`, `D:\lol-ai-coach`.
- Riot Personal API 승인 완료(사용자 보고).
- GitHub `requirements.txt` 확인: `mcp==2.3.0`, `mcp-types==2.3.0`, `httpx==0.28.1`, `python-dotenv==1.2.4` 등 고정.
- MCP 2.3.0 `MCPServer` 및 stdio 구조 유지. Inspector 연결/호출 성공 이력은 기존 인계에 있으나 이번 코드 기준 재검증 결과는 별도 확인 필요.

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

`python -m unittest discover -s tests -v` → `Ran 45 tests in 0.250s`, `OK`. 이 실행은 최종 HEAD 확정 전 이루어졌으며 이후 Logging 커밋 후 전체 재실행 결과는 아직 전달되지 않았다.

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

- [ ] 최종 커밋 기준 전체 단위 테스트/`python -m pip check` 확인(이전 실행 통과 이력은 있음).
- [ ] stdout/stderr 분리 실측 결과 확인. 기존 테스트 로그는 지정한 포맷과 다른 Rich 스타일로 출력됨. `basicConfig()`의 기존 핸들러 영향 여부는 미확인.
- [ ] 최종 코드 기준 Inspector 회귀 테스트(11개 등록 및 대표 5개 호출) 결과 확인. 이미 실행했다면 요약만 기록하면 됨.
- [ ] `riot_api.py` 주석의 '최대 재시도 2회'를 실제 상수 3회와 일치시키기(동작 변경 불필요).
- [ ] `server.py`의 중복 `coach_service` import 정리.
- [ ] README에서 SQLite/MCP 개발 상태 등 오래된 설명 갱신.

위 항목은 코드에서 확인한 개선점 또는 미전달 검증 결과이며 모두 실제 결함이라고 단정하지 않는다.

## 7. 다음 작업: DAY 8 PART 4-2

1. PART 4-1 미기록 검증 결과를 정리하고 완료 확정(중복 실행이 불필요하면 기존 결과를 기록).
2. MCP Tool 11개 통합 테스트(정상 입력, 잘못된 입력, 경계값, 응답 구조, 부작용).
3. MCP SDK 2.3.0에서 지원하는 Tool Annotations 인터페이스를 확인하고 실제 동작에 맞게 적용.
4. 예외 처리, 입력 검증, 민감정보 노출 및 로그 보안 검토.
5. 잔여 주석/import 정리 및 README 갱신.
6. 전체 회귀 테스트, Inspector 검증, Git Commit & Push.
7. DAY 9 ChatGPT 연동으로 이동.

## 8. 문서 운영

`HANDOFF_LOG.md`의 새 기록을 확인하고 이 문서를 갱신한다. 아직 로컬에서 실행하지 않은 테스트는 통과로 표시하지 않는다. 문서 작성 이후 발생한 커밋은 다음 작업에서 확인한다.
