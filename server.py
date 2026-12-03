from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from database import (
    initialize_database,
    get_cache_stats
)
from logging_config import configure_logging

# MCP 서버 객체 생성
mcp = MCPServer(
    "LOL AI Coach",
    version = "0.1.0",
    instructions = (
        "리그 오브 레전드 경기 데이터를 조회하고 "
        "분석하기 위한 AI 코칭 서버입니다."
    )
)

@mcp.tool()
def test_connection() -> dict:
    """ LOL AI Coach 서버의 연결 상태를 확인 """

    return {
        "status": "success",
        "message": "LOL AI Coach MCP 서버에 연결되었습니다."
    }

@mcp.tool()
def calculate_kda(
    kills: int,
    deaths: int,
    assists: int
) -> dict:
    """ 킬, 데스, 어시스트를 입력받아 KDA를 계산 """

    # 음수 입력 검증
    if min(kills, deaths, assists) < 0:
        raise ToolError("킬, 데스, 어시스트는 음수가 될 수 없습니다.")

    # 데스가 0인 경우 분모를 1로 처리
    kda = (kills + assists) / max(deaths, 1)

    return {
        "kills": kills,
        "deaths": deaths,
        "assists": assists,
        "kda": round(kda, 2)
    }

@mcp.tool()
def get_database_status() -> dict:
    """ 
    데이터베이스에 저장된 경기 상세 정보,
    타임라인 및 분석 가능한 경기 개수를 조회한다.
    """

    initialize_database()

    return get_cache_stats()

def main():
    configure_logging()

    # 표준 입출력 방식으로 MCP 서버 실행
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
