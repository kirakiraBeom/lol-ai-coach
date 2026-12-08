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

from coach_service import fetch_duo_history_analysis

def format_rate(rate):
    """승률 데이터를 출력용 문자열로 변환한다."""

    if rate is None:
        return "데이터 없음"

    return f"{rate:.2f}%"

def main():
    result = fetch_duo_history_analysis()

    stats = result["stats"]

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
        f'평균 듀오 데스: '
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