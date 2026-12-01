from riot_api import get_account

from analyzer import load_players

from database import (
    initialize_database,
    get_cached_match_ids,
    get_cached_match,
    get_cached_timeline
)

from history import (
    analyze_history_match,
    calculate_history_stats
)

def format_rate(rate):

    if rate is None:
        return "데이터 없음"

    return f"{rate:.2f}%"

def main():
    initialize_database()

    match_ids = get_cached_match_ids(
        require_timeline=True
    )

    if not match_ids:
        print("분석 가능한 저장 경기가 없습니다.")
        return

    players = load_players()

    support = players["support"]
    adc = players["adc"]

    support_account = get_account(
        support["game_name"],
        support["tag_line"]
    )

    adc_account = get_account(
        adc["game_name"],
        adc["tag_line"]
    )

    support_puuid = support_account["puuid"]
    adc_puuid = adc_account["puuid"]

    results = []

    for match_id in match_ids:

        match = get_cached_match(match_id)

        timeline = get_cached_timeline(match_id)

        if match is None or timeline is None:
            continue

        result = analyze_history_match(
            match,
            timeline,
            support_puuid,
            adc_puuid
        )

        if result is not None:
            results.append(result)

    stats = calculate_history_stats(results)

    if stats is None:
        print("분석 가능한 바텀 듀오 경기가 없습니다.")
        return

    print("\n===== 누적 바텀 듀오 분석 =====")

    print("분석 경기:", stats["total"])
    print("승리:", stats["wins"])
    print("패배:", stats["losses"])

    print(
        "승률:",
        format_rate(stats["win_rate"])
    )

    print(
        f'평균 15분 골드 격차: '
        f'{stats["average_gold_diff_15"]:+,.1f}G'
    )

    print(
        f'평균 듀오 데스'
        f'{stats["average_duo_deaths"]:.1f}회'
    )

    print("\n===== 15분 골드 상황 =====")

    print("골드 우위 경기:", stats["ahead_count"])
    print("골드 열세 경기:", stats["behind_count"])
    print("골드 동률 경기:", stats["even_count"])

    print(
        "골드 우위 비율:",
        format_rate(stats["ahead_rate"])
    )

    print(
        "골드 우위 경기 승률:",
        format_rate(stats["ahead_win_rate"])
    )

    print(
        "골드 열세 경기 승률:",
        format_rate(stats["behind_win_rate"])
    )

if __name__ == "__main__":
    main()    