from riot_api import(
    get_account, # riot_api.py에서 작성한 get_~~ 함수를 현재 파일에서 불러오기
    get_rank,
    get_match_ids,
    get_match_detail
)

from analyzer import (
    load_players,
    find_common_matches,
    find_player,
    analyze_match,
    is_remake,
    calculate_stats,
    calculate_average_kda,
    analyze_combinations
)


from riot_api import get_match_timeline

from timeline import (
    get_participant_id,
    find_lane_opponent,
    calculate_lane_difference,
    calculate_team_gold_history,
    analyze_gold_history,
    analyze_kill_events,
    analyze_player_deaths,
    analyze_duo_deaths,
    analyze_objective_events,
    analyze_building_events,
    analyze_gold_swings,
    format_timestamp
)

from database import(
    initialize_database,
    get_cached_timeline,
    get_cached_match,
    get_cached_match_ids
)

from history import(
    analyze_history_match,
    calculate_history_stats,
)

def fetch_player_profile(game_name, tag_line):
    """ Riot 계정 및 솔로 랭크 정보를 조회한다. """

    account = get_account(game_name, tag_line)

    puuid = account["puuid"]

    ranks = get_rank(puuid)

    solo_rank = next(
        (
            rank for rank in ranks
            if rank["queueType"] == "RANKED_SOLO_5x5"
        ),
        None
    )

    profile = {
        "game_name": account["gameName"],
        "tag_line": account["tagLine"],
        "ranked": solo_rank is not None,
        "solo_rank": None
    }

    if solo_rank is not None:

        win = solo_rank["wins"]
        losses = solo_rank["losses"]
        total = win + losses

        profile["solo_rank"] = {
            "tier": solo_rank["tier"],
            "rank": solo_rank["rank"],
            "lp": solo_rank["leaguePoints"],
            "wins": win,
            "losses": losses,
            "total": total,
            "win_rate": round(
                (win / total) * 100, 2
            ) if total else 0.0
        }
    return profile

def fetch_duo_profile():
    """ 설정 파일에 등록된 듀오의 프로필을 조회한다. """

    players = load_players()

    profiles = {}

    for role in ("support", "adc"):
        player = players[role]

        profiles[role] = fetch_player_profile(
            player["game_name"],
            player["tag_line"]
        )
    return profiles

def fetch_recent_matches(game_name, tag_line, count=5):
    """ 최근 솔로 랭크 경기 정보를 조회한다. """

    if not 1 <= count <= 20:
        raise ValueError("경기 수는 1~20이어야 합니다.")

    account = get_account(game_name, tag_line)

    puuid = account["puuid"]

    match_ids = get_match_ids(puuid, count=count)

    results = []

    for match_id in match_ids:

        match = get_match_detail(match_id)

        player = find_player(match, puuid)

        if player is None:
            continue

        if is_remake(match):
            continue

        kills = player["kills"]
        deaths = player["deaths"]
        assists = player["assists"]

        results.append({
            "match_id": match_id,
            "champion": player["championName"],
            "position": player["teamPosition"],
            "win": player["win"],
            "duration_seconds": match["info"]["gameDuration"],
            "kills": kills,
            "deaths": deaths,
            "assists": assists,
            "kda": round(
                (kills + assists) / max(deaths, 1),
                2
            )
        })

    return {
        "game_name": account["gameName"],
        "tag_line": account["tagLine"],
        "requested_count": count,
        "analyzed_count": len(results),
        "matches": results
    }

def collect_duo_matches(count=20):
    """ 등록된 두 계정의 공통 경기를 수집하고 분석한다. """

    if not 1 <= count <= 20:
        raise ValueError("경기 수는 1~20이어야 합니다.")

    players = load_players()

    support_account = get_account(
        players["support"]["game_name"],
        players["support"]["tag_line"]
    )

    adc_account = get_account(
        players["adc"]["game_name"],
        players["adc"]["tag_line"]
    )

    support_puuid = support_account["puuid"]
    adc_puuid = adc_account["puuid"]

    support_matches = get_match_ids(support_puuid, count=count)

    adc_matches = get_match_ids(adc_puuid, count=count)

    common_matches = find_common_matches(
        support_matches,
        adc_matches
    )

    results = []

    for match_id in common_matches:

        match = get_match_detail(match_id)

        result = analyze_match(
            match,
            support_puuid,
            adc_puuid
        )

        if result is not None:
            results.append(result)
    return results

def fetch_duo_analysis(count=20):
    """ 공통 경기의 듀오 승률 및 바텀 KDA를 분석한다. """

    matches = collect_duo_matches(count)

    bot_matches = [
        match for match in matches
        if match["duo_type"] == "BOT_DUO"
    ]

    other_matches = [
        match for match in matches
        if match["duo_type"] == "OTHER_DUO"
    ]

    return {
        "requested_count_per_player": count,
        "common_matches": len(matches),
        "remakes": sum(
            1 for match in matches
            if match["remake"]
        ),
        "overall_stats": calculate_stats(matches),
        "bot_duo_stats": calculate_stats(bot_matches),
        "other_duo_stats": calculate_stats(other_matches),
        "bot_support_kda": calculate_average_kda(
            bot_matches,
            "support"
        ),
        "bot_adc_kda": calculate_average_kda(
            bot_matches,
            "adc"
        )
    }


def fetch_champion_combinations(count=20):
    """바텀 듀오의 챔피언 조합별 성적을 분석한다."""

    matches = collect_duo_matches(count)

    combinations = analyze_combinations(matches)

    return {
        "requested_count_per_player": count,
        "common_matches": len(matches),
        "combinations": combinations
    }

def get_duo_puuids():
    """등록된 두 계정의 PUUID를 조회한다."""

    players = load_players()

    puuids = {}

    for role in ("support", "adc"):

        player = players[role]

        account = get_account(
            player["game_name"],
            player["tag_line"]
        )

        puuids[role] = account["puuid"]

    return puuids


def build_lane_report(match, timeline, puuid):
    """플레이어의 시간대별 라인전 분석 결과를 생성한다."""

    player = find_player(match, puuid)

    if player is None:
        return None

    participant_id = player["participantId"]

    opponent = find_lane_opponent(
        match,
        participant_id
    )

    if opponent is None:
        return None

    opponent_id = opponent["participantId"]

    duration = match["info"]["gameDuration"]

    differences = []

    for minute in (5, 10, 15, 20):

        if minute * 60 > duration:
            continue

        difference = calculate_lane_difference(
            timeline,
            participant_id,
            opponent_id,
            minute
        )

        if difference is not None:
            differences.append(difference)

    return {
        "champion": player["championName"],
        "position": player.get("teamPosition"),
        "opponent": opponent["championName"],
        "differences": differences
    }

def build_bot_gold_report(support_report, adc_report):
    """ 두 플레이어의 시간대별 골드 격차를 합산한다. """

    if support_report is None or adc_report is None:
        return []

    support_frames = {
        frame["minute"]: frame
        for frame in support_report["differences"]
    }

    adc_frames = {
        frame["minute"]: frame
        for frame in adc_report["differences"]
    }

    common_minutes = (
        support_frames.keys() & adc_frames.keys()
    )

    results = []

    for minute in sorted(common_minutes):

        support_gold = support_frames[minute]["gold_diff"]
        adc_gold = adc_frames[minute]["gold_diff"]

        results.append({
            "minute": minute,
            "support_gold_diff": support_gold,
            "adc_gold_diff": adc_gold,
            "bot_gold_diff": support_gold + adc_gold
        })
    return results


def find_latest_bot_match(puuids, count=20):
    """최근 공통 경기 중 정상적인 바텀 듀오 경기를 찾는다."""

    support_matches = get_match_ids(
        puuids["support"],
        count=count
    )

    adc_matches = get_match_ids(
        puuids["adc"],
        count=count
    )

    common_matches = find_common_matches(
        support_matches,
        adc_matches
    )

    for match_id in common_matches:

        match = get_match_detail(match_id)

        result = analyze_match(
            match,
            puuids["support"],
            puuids["adc"]
        )

        if result is None:
            continue

        if result["remake"]:
            continue

        if result["duo_type"] != "BOT_DUO":
            continue

        return match_id

    return None


def summarize_gold_swings(swings):
    """골드 변화 구간의 주요 이벤트를 간결하게 정리한다."""

    results = []

    for swing in swings:

        events = []

        for event in swing["events"]:

            events.append({
                "time": format_timestamp(
                    event["timestamp"]
                ),
                "type": event["type"],
                "killer_id": event.get("killerId"),
                "victim_id": event.get("victimId"),
                "monster": event.get("monsterType"),
                "building": event.get("buildingType"),
                "lane": event.get("laneType")
            })

        results.append({
            "start": format_timestamp(swing["start"]),
            "end": format_timestamp(swing["end"]),
            "before": swing["before"],
            "after": swing["after"],
            "change": swing["change"],
            "events": events
        })

    return results


def fetch_match_timeline_analysis(match_id=None):
    """등록된 바텀 듀오의 특정 경기 타임라인을 분석한다."""

    puuids = get_duo_puuids()

    # 경기 ID가 없으면 최근 바텀 듀오 경기 선택
    if match_id is None:

        match_id = find_latest_bot_match(puuids)

        if match_id is None:
            raise ValueError(
                "분석 가능한 바텀 듀오 경기가 없습니다."
            )

    match = get_match_detail(match_id)

    result = analyze_match(
        match,
        puuids["support"],
        puuids["adc"]
    )

    if result is None:
        raise ValueError(
            "두 계정이 모두 참여한 경기가 아닙니다."
        )

    if result["remake"]:
        raise ValueError(
            "다시하기 경기는 분석할 수 없습니다."
        )

    if result["duo_type"] != "BOT_DUO":
        raise ValueError(
            "바텀 듀오 경기만 분석할 수 있습니다."
        )

    timeline = get_match_timeline(match_id)

    support = find_player(
        match,
        puuids["support"]
    )

    adc = find_player(
        match,
        puuids["adc"]
    )

    support_id = support["participantId"]
    adc_id = adc["participantId"]

    team_id = support["teamId"]

    # 개인별 라인전 분석
    support_report = build_lane_report(
        match,
        timeline,
        puuids["support"]
    )

    adc_report = build_lane_report(
        match,
        timeline,
        puuids["adc"]
    )

    # 바텀 합산 골드 분석
    bot_gold = build_bot_gold_report(
        support_report,
        adc_report
    )

    # 팀 골드 흐름 분석
    gold_history = calculate_team_gold_history(
        match,
        timeline,
        team_id
    )

    gold_summary = analyze_gold_history(
        gold_history
    )

    # 킬 및 데스 이벤트 분석
    kill_events = analyze_kill_events(
        match,
        timeline
    )

    support_deaths = analyze_player_deaths(
        kill_events,
        support_id
    )

    adc_deaths = analyze_player_deaths(
        kill_events,
        adc_id
    )

    duo_deaths = analyze_duo_deaths(
        kill_events,
        support_id,
        adc_id
    )

    # 오브젝트 및 건물 파괴 분석
    objectives = analyze_objective_events(
        match,
        timeline
    )

    buildings = analyze_building_events(
        match,
        timeline
    )

    # 주요 골드 변화 구간 분석
    swings = analyze_gold_swings(
        gold_history,
        timeline,
        threshold=1500
    )

    participants = [
        {
            "participant_id": player["participantId"],
            "champion": player["championName"],
            "team_id": player["teamId"],
            "position": player.get("teamPosition")
        }
        for player in match["info"]["participants"]
    ]

    return {
        "match_id": match_id,
        "duration_seconds": result["duration"],
        "win": result["win"],
        "team_id": team_id,
        "participants": participants,
        "support": support_report,
        "adc": adc_report,
        "bot_gold": bot_gold,
        "team_gold_history": gold_history,
        "team_gold_summary": gold_summary,
        "support_deaths": support_deaths,
        "adc_deaths": adc_deaths,
        "duo_deaths": duo_deaths,
        "objectives": objectives,
        "buildings": buildings,
        "gold_swings": summarize_gold_swings(swings)
    }


def collect_duo_history_data(count=10):
    """최근 바텀 듀오 경기 상세 및 타임라인을 수집한다."""

    if not 1 <= count <= 20:
        raise ValueError(
            "조회 경기 수는 1~20이어야 합니다."
        )

    puuids = get_duo_puuids()

    support_matches = get_match_ids(
        puuids["support"],
        count=count
    )

    adc_matches = get_match_ids(
        puuids["adc"],
        count=count
    )

    common_matches = find_common_matches(
        support_matches,
        adc_matches
    )

    collected = []
    skipped = []

    for match_id in common_matches:

        match = get_match_detail(match_id)

        result = analyze_match(
            match,
            puuids["support"],
            puuids["adc"]
        )

        if result is None:

            skipped.append({
                "match_id": match_id,
                "reason": "PLAYER_NOT_FOUND"
            })

            continue

        if result["remake"]:

            skipped.append({
                "match_id": match_id,
                "reason": "REMAKE"
            })

            continue

        if result["duo_type"] != "BOT_DUO":

            skipped.append({
                "match_id": match_id,
                "reason": result["duo_type"]
            })

            continue

        # 기존 캐시 저장 기능을 활용한다.
        get_match_timeline(match_id)

        collected.append(match_id)

    return {
        "requested_count_per_player": count,
        "common_matches": len(common_matches),
        "collected_count": len(collected),
        "collected_matches": collected,
        "skipped_count": len(skipped),
        "skipped_matches": skipped
    }

def fetch_duo_history_analysis():
    """ SQLite에 저장된 바텀 듀오 경기의 누적 통계를 분석한다. """

    initialize_database()

    # 경기 상세와 타임라인이 모두 저장된 경기 조회
    match_ids = get_cached_match_ids(
        require_timeline=True
    )

    # 분석할 캐시가 없다면 API를 호출하지 않는다.
    if not match_ids:
        return {
            "cached_match_count": 0,
            "analyzed_match_count": 0,
            "skipped_match_count": 0,
            "stats": None
        }

    # 등록된 두 계정의 PUUID 조회
    puuids = get_duo_puuids()

    results = []

    for match_id in match_ids:

        match = get_cached_match(match_id)

        timeline = get_cached_timeline(match_id)

        if match is None or timeline is None:
            continue

        # 기존 DAY 7 분석 함수 재사용
        result = analyze_history_match(
            match,
            timeline,
            puuids["support"],
            puuids["adc"]
        )

        if result is not None:
            results.append(result)

    # 전체 누적 통계 계산
    stats = calculate_history_stats(results)

    return {
        "cached_match_count": len(match_ids),
        "analyzed_match_count": len(results),
        "skipped_match_count": (
            len(match_ids) - len(results)
        ),
        "stats": stats
    }