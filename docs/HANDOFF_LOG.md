# LOL AI COACH MCP — 세션 인수인계 기록

최신 기록을 위에 추가한다. 이미 반영된 기록은 지우지 않고 상태만 표시한다. 비밀값, 전체 로그, 실제 플레이어 정보는 남기지 않는다.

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
