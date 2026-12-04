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
