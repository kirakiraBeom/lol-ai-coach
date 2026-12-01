from analyzer import analyze_match

from timeline import (
    get_participant_id,
    find_lane_opponent,
    calculate_lane_difference
)

def analyze_history_match(
    match,
    timeline,
    support_puuid,
    adc_puuid
):

    # 기존 경기 분석 기능 재사용
    result = analyze_match(
        match,
        support_puuid,
        adc_puuid
    )

    if result is None:
        return None

    if result["remake"]:
        return None

    if result["duo_type"] != "BOT_DUO":
        return None

    if result["duration"] < 15 * 60:
        return None

    frames = timeline["info"]["frames"]

    # 15분까지의 타임라인이 존재하는지 확인
    if not frames:
        return None

    if frames[-1]["timestamp"] < 15 * 60 * 1000:
        return None

    gold_diffs = []

    for puuid in (support_puuid, adc_puuid):

        participant_id = get_participant_id(
            match,
            puuid
        )

        opponent = find_lane_opponent(
            match,
            participant_id
        )

        if opponent is None:
            return None

        difference = calculate_lane_difference(
            timeline,
            participant_id,
            opponent["participantId"],
            15
        )

        if difference is None:
            return None

        gold_diffs.append(
            difference["gold_diff"]
        )

    return {
        "match_id": result["match_id"],
        "win": result["win"],
        "gold_diff_15": sum(gold_diffs),
        "duo_deaths": (
            result["support"]["deaths"]
            + result["adc"]["deaths"]
        )
    }

def calculate_history_stats(matches):

    if not matches:
        return None

    total = len(matches)

    wins = sum(
        1 for match in matches
        if match["win"]
    )

    ahead = [
        match for match in matches
        if match["gold_diff_15"] > 0
    ]

    behind = [
        match for match in matches
        if match["gold_diff_15"] < 0
    ]

    even = [
        match for match in matches
        if match["gold_diff_15"] == 0
    ]

    average_gold = sum(
        match["gold_diff_15"]
        for match in matches
    ) / total

    average_deaths = sum(
        match["duo_deaths"]
        for match in matches
    ) / total

    ahead_wins = sum(
        1 for match in ahead
        if match["win"]
    )

    behind_wins = sum(
        1 for match in behind
        if match["win"]
    )

    return {
        "total": total,
        "wins": wins,
        "losses": total - wins,
        "win_rate": wins / total * 100,

        "average_gold_diff_15": average_gold,
        "average_duo_deaths": average_deaths,

        "ahead_count": len(ahead),
        "behind_count": len(behind),
        "even_count": len(even),

        "ahead_rate": len(ahead) / total * 100,

        "ahead_win_rate": (
            ahead_wins / len(ahead) * 100
            if ahead else None
        ),

        "behind_win_rate": (
            behind_wins / len(behind) * 100
            if behind else None
        )
    }