from database import (
    initialize_database,
    get_cache_stats,
    get_cached_match_ids,
    delete_cached_match,
    clear_cache
)

def print_cache_stats():

    stats = get_cache_stats()

    print("\n===== 캐시 저장 현황")
    print("경기 상세 정보:", stats["matches"])
    print("경기 타임라인:", stats["timelines"])
    print("분석 가능 경기:", stats["complete_matches"])

def main():

    initialize_database()

    while True:

        print("\n===== 캐시 관리 =====")
        print("1. 저장 현황 조회")
        print("2. 저장된 경기 목록")
        print("3. 특정 경기 삭제")
        print("4. 전체 캐시 삭제")
        print("0. 종료")

        choice = input("메뉴 선택: ").strip()

        if choice == "1":
            print_cache_stats()

        elif choice == "2":
            match_ids = get_cached_match_ids()

            print("\n===== 저장된 경기 =====")

            for match_id in match_ids:
                print(match_id)

            print("총 경기 수:", len(match_ids))

        elif choice == "3":
            match_id = input("삭제할 경기 ID: ").strip()

            if not match_id:
                print("경기 ID를 입력해 주세요.")
                continue

            confirm = input("삭제할까요? (y/n): ")

            if confirm.strip().lower() == "y":

                count = delete_cached_match(match_id)

                print("삭제된 데이터: ", count)

        elif choice == "4":
            confirm = input(
                "전체 삭제하려면 DELETE를 입력하세요: "
            )

            if confirm == "DELETE":

                count = clear_cache()

                print("삭제된 데이터: ", count)

            else:
                print("삭제를 취소했습니다.")

        elif choice == "0":

            print("프로그램을 종료합니다.")
            break

        else:
            print("잘못된 메뉴입니다.")

if __name__ == "__main__":
    main()