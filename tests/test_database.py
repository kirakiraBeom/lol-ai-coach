import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

import database

class TestDatabase(unittest.TestCase):

    def setUp(self):

        # 테스트 전용 임시 디렉터리 생성
        self.temp_dir = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp_dir.cleanup)

        temp_path = Path(self.temp_dir.name)

        # 실제 DB 경로를 임시 경로로 교체
        patcher = patch.multiple(
            database,
            DATA_DIR = temp_path,
            DB_PATH = temp_path / "test.db"
        )

        patcher.start()

        self.addCleanup(patcher.stop)

        database.initialize_database()

    def test_save_and_get_match(self):
        data = {"champion": "Leona"}

        database.save_match("KR_TEST_001", data)

        result = database.get_cached_match(
            "KR_TEST_001"
        )

        self.assertEqual(result, data)

    def test_save_and_get_timeline(self):

        data = {"frames": []}

        database.save_timeline(
            "KR_TEST_001",
            data
        )

        result = database.get_cached_timeline(
            "KR_TEST_001"
        )

        self.assertEqual(result, data)

    def test_cache_miss(self):

        self.assertIsNone(
            database.get_cached_match("UNKNOWN")
        )

        self.assertIsNone(
            database.get_cached_timeline("UNKNOWN")
        )

    def test_upsert(self):

        database.save_match(
            "KR_TEST_001",
            {"version": 1}
        )

        database.save_match(
            "KR_TEST_001",
            {"version": 2}
        )

        result = database.get_cached_match(
            "KR_TEST_001"
        )

        self.assertEqual(
            result,
            {"version": 2}
        )

        stats = database.get_cache_stats()

        self.assertEqual(stats["matches"], 1)

    def test_cache_stats(self):

        database.save_match("KR_001", {})
        database.save_match("KR_002", {})
        database.save_timeline("KR_001", {})

        stats = database.get_cache_stats()

        self.assertEqual(stats["matches"], 2)
        self.assertEqual(stats["timelines"], 1)
        self.assertEqual(stats["complete_matches"], 1)