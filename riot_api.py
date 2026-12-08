import os
import httpx 
import logging
import time

from dotenv import load_dotenv
from pathlib import Path
from urllib.parse import quote
from database import (
    initialize_database,
    get_cached_match,
    save_match,
    get_cached_timeline,
    save_timeline
)

# 환경 변수 설정
load_dotenv(Path(__file__).with_name(".env"))

API_KEY = os.getenv("RIOT_API_KEY")
REGION = os.getenv("RIOT_REGION", "kr")
ROUTING = os.getenv("RIOT_ROUTING", "asia")
logger = logging.getLogger(__name__)

# API 요청 재시도 설정
MAX_RETRIES = 3
MAX_RETRY_DELAY = 10  # seconds


# 공통 API 요청 함수
def request_api(url, params=None):

    if not API_KEY:
        raise ValueError("RIOT_API_KEY가 설정되지 않았습니다.")

    headers = {
        "X-Riot-Token": API_KEY
    }

    # 최초 요청 1회 + 최대 재시도 2회
    for attempt in range(MAX_RETRIES + 1):

        response = httpx.get(
            url,
            headers=headers,
            params=params,
            timeout=10.0
        )

        # HTTP 429가 아니면 기존 방식으로 처리
        if response.status_code != 429:

            response.raise_for_status()

            return response.json()

        # 최대 재시도 횟수에 도달하면 예외 발생
        if attempt == MAX_RETRIES:

            logger.warning(
                "Riot API 최대 재시도 횟수 초과"
            )

            response.raise_for_status()

        # Retry-After 헤더 조회
        retry_after = response.headers.get("Retry-After")

        try:
            wait_time = int(retry_after)

        except (TypeError, ValueError):

            logger.warning(
                "유효한 Retry-After 헤더가 없습니다."
            )

            response.raise_for_status()

        # 잘못된 대기 시간 또는 허용 시간 초과
        if not 0 <= wait_time <= MAX_RETRY_DELAY:

            logger.warning(
                "허용 범위를 벗어난 재시도 대기 시간: %s초",
                wait_time
            )

            response.raise_for_status()

        logger.warning(
            "Riot API 요청 제한: %s초 후 재시도 (%s/%s)",
            wait_time,
            attempt + 1,
            MAX_RETRIES
        )

        time.sleep(wait_time)

# 1. 라이엇 계정 조회
def get_account(game_name, tag):

    url = (
        f"https://{ROUTING}.api.riotgames.com"
        f"/riot/account/v1/accounts/by-riot-id"
        f"/{quote(game_name, safe='')}"
        f"/{quote(tag, safe='')}"
    )

    return request_api(url)

# 2. 랭크 정보 조회
def get_rank(puuid):

    url = (
        f"https://{REGION}.api.riotgames.com"
        f"/lol/league/v4/entries/by-puuid/{puuid}"
    )

    return request_api(url)

# 3. 최근 경기 ID 목록 조회
def get_match_ids(puuid, count=20):

    url = (
        f"https://{ROUTING}.api.riotgames.com"
        f"/lol/match/v5/matches/by-puuid/{puuid}/ids"
    )

    params = {
        "start": 0,
        "count": count,
        "queue": "420"  # 솔로 랭크 게임만 조회
    }

    return request_api(url, params)

# 4. 경기 상세 정보 조회
def get_match_detail(match_id, use_cache=True):

    initialize_database()

    # 1. 캐시 데이터 조회
    if use_cache:

        cached_data = get_cached_match(match_id)

        if cached_data is not None:

            logger.info("[CACHE HIT] Match: %s", match_id)

            return cached_data

    # 2. API 요청
    logger.info("[API REQUEST] Match: %s", match_id)

    url = (
        f"https://{ROUTING}.api.riotgames.com"
        f"/lol/match/v5/matches/{match_id}"
    )

    data = request_api(url)

    # 3. 데이터베이스 저장
    save_match(match_id, data)

    # 4. 경기 데이터 반환
    return data

# 5. 경기 타임라인 조회
def get_match_timeline(match_id, use_cache=True):

    initialize_database()

    # 1. 캐시 데이터 조회
    if use_cache:

        cached_data = get_cached_timeline(match_id)

        if cached_data is not None:
            logger.info("[CACHE HIT] Timeline: %s", match_id)

            return cached_data

    # 2. API 요청
    logger.info("[API REQUEST] Timeline: %s", match_id)

    url = (
        f"https://{ROUTING}.api.riotgames.com"
        f"/lol/match/v5/matches/{match_id}/timeline"
    )

    data = request_api(url)

    # 3. 데이터베이스 저장
    save_timeline(match_id, data)

    # 4. 타임라인 데이터 반환
    return data