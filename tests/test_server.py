
import unittest

from unittest.mock import patch

from mcp.server.mcpserver.exceptions import ToolError

from server import (
    test_connection,
    calculate_kda,
    get_database_status
)


class TestMCPServer(unittest.TestCase):

    def test_connection_status(self):

        result = test_connection()

        self.assertEqual(
            result["status"],
            "success"
        )


    def test_calculate_kda(self):

        result = calculate_kda(3, 5, 24)

        self.assertAlmostEqual(
            result["kda"],
            5.4
        )


    def test_zero_deaths(self):

        result = calculate_kda(5, 0, 10)

        self.assertEqual(
            result["kda"],
            15.0
        )


    def test_negative_input(self):

        with self.assertRaises(ToolError):

            calculate_kda(-1, 5, 10)


    @patch("server.get_cache_stats")
    @patch("server.initialize_database")
    def test_database_status(
        self,
        mock_initialize,
        mock_stats
    ):

        # 실제 데이터베이스 대신 가상 결과 사용
        mock_stats.return_value = {
            "matches": 10,
            "timelines": 5,
            "complete_matches": 5
        }

        result = get_database_status()

        self.assertEqual(
            result["matches"],
            10
        )

        self.assertEqual(
            result["complete_matches"],
            5
        )

        mock_initialize.assert_called_once()
        mock_stats.assert_called_once()


if __name__ == "__main__":
    unittest.main()
