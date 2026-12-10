
import unittest

from unittest.mock import patch

from mcp.server.mcpserver.exceptions import ToolError

from server import (
    mcp,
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
class TestMCPToolMetadata(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        """각 테스트 실행 전 MCP Tool 목록을 준비한다."""

        self.tools = await mcp.list_tools()

        self.tools_by_name = {
            tool.name: tool
            for tool in self.tools
        }

    async def test_registered_tools(self):
        """MCP Tool 11개가 정확하게 등록되었는지 검증한다."""

        expected_names = {
            "test_connection",
            "calculate_kda",
            "get_database_status",
            "get_player_profile",
            "get_duo_profile",
            "get_recent_matches",
            "analyze_duo_matches",
            "get_champion_combinations",
            "analyze_match_timeline",
            "collect_duo_history",
            "analyze_duo_history"
        }

        self.assertEqual(len(self.tools), 11)

        self.assertEqual(
            set(self.tools_by_name),
            expected_names
        )

    async def test_all_tools_have_annotations(self):
        """모든 Tool에 Annotation과 제목이 존재하는지 검증한다."""

        for tool in self.tools:

            with self.subTest(tool=tool.name):

                self.assertIsNotNone(tool.annotations)

                self.assertTrue(tool.annotations.title)

    async def test_tool_annotation_values(self):
        """각 Tool의 Annotation 설정값을 검증한다."""

        # 읽기 전용, 파괴적 동작, 멱등성, 외부 접근
        expected_annotations = {
            "test_connection":
                (True, None, None, False),

            "calculate_kda":
                (True, None, None, False),

            "get_database_status":
                (False, False, True, False),

            "get_player_profile":
                (True, None, None, True),

            "get_duo_profile":
                (True, None, None, True),

            "get_recent_matches":
                (False, False, False, True),

            "analyze_duo_matches":
                (False, False, False, True),

            "get_champion_combinations":
                (False, False, False, True),

            "analyze_match_timeline":
                (False, False, False, True),

            "collect_duo_history":
                (False, False, False, True),

            "analyze_duo_history":
                (False, False, True, True)
        }

        for name, expected in expected_annotations.items():

            with self.subTest(tool=name):

                annotations = self.tools_by_name[name].annotations

                self.assertIsNotNone(annotations)

                actual = (
                    annotations.read_only_hint,
                    annotations.destructive_hint,
                    annotations.idempotent_hint,
                    annotations.open_world_hint
                )

                self.assertEqual(actual, expected)

    async def test_annotation_serialization(self):
        """Annotation이 MCP 프로토콜 형식으로 변환되는지 검증한다."""

        tool = self.tools_by_name["collect_duo_history"]

        actual = tool.annotations.model_dump(
            by_alias=True,
            exclude_none=True
        )

        expected = {
            "title": "바텀 듀오 경기 데이터 수집",
            "readOnlyHint": False,
            "destructiveHint": False,
            "idempotentHint": False,
            "openWorldHint": True
        }

        self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
