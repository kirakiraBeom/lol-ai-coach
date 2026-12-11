import httpx
import logging
import json
import sqlite3
import re

from functools import wraps

from coach_service import fetch_player_profile

from coach_service import(
    fetch_player_profile,
    fetch_duo_profile
)

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from database import (
    initialize_database,
    get_cache_stats
)
from logging_config import configure_logging

from coach_service import (
    fetch_player_profile,
    fetch_duo_profile,
    fetch_recent_matches,
    fetch_duo_analysis,
    fetch_champion_combinations
)

from coach_service import fetch_match_timeline_analysis

from coach_service import collect_duo_history_data

from coach_service import fetch_duo_history_analysis

logger = logging.getLogger(__name__)

# MCP 서버 객체 생성
mcp = MCPServer(
    "LOL AI Coach",
    version = "0.1.0",
    instructions = (
        "리그 오브 레전드 경기 데이터를 조회하고 "
        "분석하기 위한 AI 코칭 서버입니다."
    )
)

def handle_tool_errors(func):
    """ MCP 도구에서 발생하는 예상 가능한 오류를 처리한다. """

    @wraps(func)
    def wrapper(*args, **kwargs):

        try:
            return func(*args, **kwargs)
        
        except ToolError:
            raise

        except httpx.HTTPStatusError as error:

            status = error.response.status_code

            message = {
                400: "잘못된 Riot API 요청입니다.",
                401: "Riot API 인증에 실패했습니다.",
                403: "Riot API 접근 권한이 없습니다.",
                404: "요청한 계정 또는 경기 정보를 찾을 수 없습니다.",
                429: "Riot API 요청 제한에 도달했습니다. 잠시 후 다시 시도해주세요.",
                500: "Riot API 서버 오류가 발생했습니다."
            }

            logger.warning(
                "Riot API 요청 실패: HTTP %s",
                status
            )

            raise ToolError(
                message.get(
                    status,
                    "Riot API 응답 오류가 발생했습니다. "
                )
            ) from None

        except httpx.TimeoutException:
            raise ToolError(
                "Riot API 응답시간이 초과되었습니다. "
            ) from None

        except httpx.RequestError:
            raise ToolError(
                "Riot API에 연결할 수 없습니다."
            ) from None

        except FileNotFoundError:
            raise ToolError(
                "필요한 설정 파일을 찾을 수 없습니다."
            ) from None

        except sqlite3.Error:

            logger.error(
                "데이터베이스 처리 실패: %s",
                func.__name__
            )

            raise ToolError(
                "데이터베이스 처리 중 오류가 발생했습니다."
            ) from None

        except json.JSONDecodeError:

            logger.error(
                "JSON 데이터 처리 실패: %s",
                func.__name__
            )

            raise ToolError(
                "JSON 데이터 형식이 올바르지 않습니다."
            ) from None

        except PermissionError:

            logger.error(
                "파일 접근 권한 오류: %s",
                func.__name__
            )

            raise ToolError(
                "필요한 파일에 접근할 권한이 없습니다."
            ) from None

        except ValueError:
            raise ToolError(
                "입력값 또는 프로젝트 설정을 확인해 주세요."
            ) from None

    return wrapper

def normalize_riot_id(
    game_name: str,
    tag_line: str
) -> tuple[str, str]:
    """Riot ID의 앞뒤 공백을 제거하고 빈 값을 검사한다."""

    game_name = game_name.strip()
    tag_line = tag_line.strip()

    if not game_name or not tag_line:

        raise ToolError(
            "게임 이름과 태그를 모두 입력해야 합니다."
        )

    return game_name, tag_line

def normalize_match_id(
    match_id: str | None
) -> str | None:
    """선택적 경기 ID의 공백을 제거하고 형식을 검사한다."""

    if match_id is None:
        return None

    match_id = match_id.strip()

    if not re.fullmatch(
        r"[A-Z][A-Z0-9]*_[0-9]+",
        match_id
    ):
        raise ToolError(
            "경기 ID는 KR_1234567890과 같은 형식이어야 합니다."
        )

    return match_id

def validate_match_count(count: int) -> None:
    """경기 조회 수의 자료형과 허용 범위를 검사한다."""

    if type(count) is not int:
        raise ToolError(
            "조회 경기 수는 정수여야 합니다."
        )

    if not 1 <= count <= 20:
        raise ToolError(
            "조회 경기 수는 1~20이어야 합니다."
        )

@mcp.tool(
    annotations=ToolAnnotations(
        title="듀오 랭크 정보 조회",
        read_only_hint=True,
        open_world_hint=True
    )
)
@handle_tool_errors
def get_duo_profile() -> dict:
    """
    설정 파일에 등록된 서포터와 원거리 딜러
    계정의 현재 솔로 랭크 및 승률을 조회한다.
    """

    return fetch_duo_profile()

@mcp.tool(
    annotations=ToolAnnotations(
        title="플레이어 랭크 정보 조회",
        read_only_hint=True,
        open_world_hint=True
    )
)
@handle_tool_errors
def get_player_profile(
    game_name: str,
    tag_line: str
) -> dict:
    """
    Riot ID의 게임 이름과 태그를 입력받아
    현재 솔로 랭크 및 승률을 조회한다.
    """

    game_name, tag_line = normalize_riot_id(
        game_name,
        tag_line
    )

    return fetch_player_profile(
        game_name,
        tag_line
    )

@mcp.tool(
    annotations=ToolAnnotations(
        title="MCP 서버 연결 확인",
        read_only_hint=True,
        open_world_hint=False
    )
)
def test_connection() -> dict:
    """ LOL AI Coach 서버의 연결 상태를 확인 """

    return {
        "status": "success",
        "message": "LOL AI Coach MCP 서버에 연결되었습니다."
    }

@mcp.tool(
    annotations=ToolAnnotations(
        title="KDA 계산",
        read_only_hint=True,
        open_world_hint=False
    )
)
def calculate_kda(
    kills: int,
    deaths: int,
    assists: int
) -> dict:
    """ 킬, 데스, 어시스트를 입력받아 KDA를 계산 """

    # 정수 자료형 검증
    for value in (kills, deaths, assists):

        if type(value) is not int:
            raise ToolError(
                "킬, 데스, 어시스트는 정수여야 합니다."
            )

    # 음수 입력 검증
    if min(kills, deaths, assists) < 0:
        raise ToolError(
            "킬, 데스, 어시스트는 음수가 될 수 없습니다."
        )

    # 데스가 0인 경우 분모를 1로 처리
    kda = (kills + assists) / max(deaths, 1)

    return {
        "kills": kills,
        "deaths": deaths,
        "assists": assists,
        "kda": round(kda, 2)
    }

@mcp.tool(
    annotations=ToolAnnotations(
        title="데이터베이스 상태 조회",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=False
    )
)
@handle_tool_errors
def get_database_status() -> dict:
    """
    데이터베이스에 저장된 경기 상세 정보,
    타임라인 및 분석 가능한 경기 개수를 조회한다.
    """

    initialize_database()

    return get_cache_stats()

@mcp.tool(
    annotations=ToolAnnotations(
        title="최근 솔로 랭크 경기 조회",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=False,
        open_world_hint=True
    )
)
@handle_tool_errors
def get_recent_matches(
    game_name: str,
    tag_line: str,
    count: int = 5
) -> dict:
    """
    지정된 Riot 계정의 최근 솔로 랭크 경기를 조회한다.
    경기 수는 1~20이며 다시하기 경기는 제외한다.
    """

    game_name, tag_line = normalize_riot_id(
        game_name,
        tag_line
    )

    validate_match_count(count)

    return fetch_recent_matches(
        game_name,
        tag_line,
        count
    )


@mcp.tool(
    annotations=ToolAnnotations(
        title="최근 듀오 경기 분석",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=False,
        open_world_hint=True
    )
)
@handle_tool_errors
def analyze_duo_matches(count: int = 20) -> dict:
    """
    등록된 두 계정의 최근 공통 솔로 랭크 경기를 분석한다.
    전체 듀오 승률, 바텀 듀오 승률, 평균 KDA를 반환한다.
    count는 각 계정에서 조회할 최근 경기 수이며 1~20이다.
    """

    validate_match_count(count)

    return fetch_duo_analysis(count)


@mcp.tool(
    annotations=ToolAnnotations(
        title="바텀 듀오 챔피언 조합 분석",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=False,
        open_world_hint=True
    )
)
@handle_tool_errors
def get_champion_combinations(count: int = 20) -> dict:
    """
    등록된 바텀 듀오의 챔피언 조합별 경기 수,
    승리, 패배 및 승률을 조회한다.
    count는 각 계정에서 조회할 최근 경기 수이며 1~20이다.
    """

    if not 1 <= count <= 20:
        raise ToolError("조회 경기 수는 1~20이어야 합니다.")

    return fetch_champion_combinations(count)

@mcp.tool(
    annotations=ToolAnnotations(
        title="경기 타임라인 분석",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=False,
        open_world_hint=True
    )
)
@handle_tool_errors
def analyze_match_timeline(
    match_id: str | None = None
) -> dict:
    """
    등록된 바텀 듀오의 경기 타임라인을 분석한다.

    경기 ID를 생략하면 최근 바텀 듀오 경기를 분석한다.
    시간대별 골드 격차, 데스 패턴, 오브젝트,
    건물 파괴 및 주요 골드 변화 구간을 반환한다.
    """

    match_id = normalize_match_id(match_id)

    return fetch_match_timeline_analysis(match_id)


@mcp.tool(
    annotations=ToolAnnotations(
        title="바텀 듀오 경기 데이터 수집",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=False,
        open_world_hint=True
    )
)
@handle_tool_errors
def collect_duo_history(count: int = 10) -> dict:
    """
    등록된 바텀 듀오의 최근 경기 상세 정보와
    타임라인을 수집하여 SQLite에 저장한다.

    count는 각 계정에서 조회할 최근 경기 수이며
    1~20 사이의 값을 사용한다.

    다시하기 및 바텀 듀오가 아닌 경기는 제외한다.
    """

    validate_match_count(count)

    return collect_duo_history_data(count)

@mcp.tool(
    annotations=ToolAnnotations(
        title="바텀 듀오 누적 경기 분석",
        read_only_hint=False,
        destructive_hint=False,
        idempotent_hint=True,
        open_world_hint=True
    )
)
@handle_tool_errors
def analyze_duo_history() -> dict:
    """
    SQLite에 저장된 바텀 듀오 경기의 누적 통계를 분석한다.

    전체 승률, 평균 15분 골드 격차, 평균 듀오 데스,
    골드 우위 및 열세 상황별 승률을 반환한다.

    분석 대상은 현재 캐시에 저장된 경기이며,
    등록된 계정의 PUUID 조회를 제외하면
    경기 데이터는 Riot API에서 다시 요청하지 않는다.

    분석 가능한 경기가 없으면 stats는 None이다.
    """

    return fetch_duo_history_analysis()

def main():
    configure_logging()

    # 표준 입출력 방식으로 MCP 서버 실행
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()