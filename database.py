import sqlite3
import json

from pathlib import Path
from contextlib import closing

ROOT_DIR = Path(__file__).resolve().parent

DATA_DIR = ROOT_DIR / "data"

DB_PATH = DATA_DIR / "lol_coach.db"

ALLOWED_TABLES = {"matches", "timelines"}

def get_connection():

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DB_PATH)

    return connection

def initialize_database():

    with closing(get_connection()) as connection:

        with connection:

            connection.execute(
                """CREATE TABLE IF NOT EXISTS matches(
                    match_id TEXT PRIMARY KEY NOT NULL,
                    data TEXT NOT NULL,
                    cached_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS timelines (
                    match_id TEXT PRIMARY KEY NOT NULL,
                    data TEXT NOT NULL,
                    cached_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP
                )
            """)

def _save_data(table_name, match_id, data):

    # 허용된 테이블인지 확인
    _validate_table(table_name)

    # Python 객체를 JSON 문자열로 반환
    json_data = json.dumps(
        data,
        ensure_ascii=False
    )

    with closing(get_connection()) as connection:

        with connection:

            connection.execute(f"""
                INSERT INTO {table_name} (
                    match_id,
                    data
                )
                VALUES (?, ?)

                ON CONFLICT(match_id)
                DO UPDATE SET
                    data = excluded.data,
                    cached_at = CURRENT_TIMESTAMP
            """, (match_id, json_data))

def save_match(match_id, data):

    _save_data("matches", match_id, data)


def save_timeline(match_id, data):

    _save_data("timelines", match_id, data)

def _get_cached_data(table_name, match_id):

    _validate_table(table_name)

    with closing(get_connection()) as connection:

        cursor = connection.execute(f"""
                    SELECT data
                    FROM {table_name}
                    WHERE match_id = ?
                """, (match_id,))
        
        row = cursor.fetchone()

    if row is None:
        return None
    
    return json.loads(row[0])


def get_cached_match(match_id):

    return _get_cached_data(
        "matches",
        match_id
    )

def get_cached_timeline(match_id):

    return _get_cached_data(
        "timelines",
        match_id
    )



if __name__ == "__main__":

    initialize_database()

    print("데이터베이스 초기화 완료")
    print("DB 경로:", DB_PATH)

    with closing(get_connection()) as connection:

        match_count = connection.execute(
            "SELECT COUNT(*) FROM matches"
        ).fetchone()[0]

        timeline_count = connection.execute(
            "SELECT COUNT(*) FROM timelines"
        ).fetchone()[0]

        print("저장된 경기: ", match_count)
        print("저장된 타임라인: ", timeline_count)

def _validate_table(table_name):

    if table_name not in ALLOWED_TABLES:

        raise ValueError(
            f"허용되지 않은 테이블: {table_name}"
        )