import unittest
import json
import sqlite3
import httpx

from server import handle_tool_errors

from unittest.mock import patch

from mcp.server.mcpserver.exceptions import ToolError

from server import (
    mcp,
    test_connection,
    calculate_kda,
    get_database_status,
    get_player_profile,
    get_recent_matches,
    analyze_match_timeline,
    analyze_duo_matches,
    get_champion_combinations,
    collect_duo_history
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
class TestToolErrorHandling(unittest.TestCase):

    def assert_tool_error(self, error, expected_message):
        """가상 예외가 올바른 ToolError로 변환되는지 검증한다."""

        @handle_tool_errors
        def failing_tool():
            raise error

        with self.assertRaises(ToolError) as context:
            failing_tool()

        self.assertEqual(
            str(context.exception),
            expected_message
        )

    def test_http_status_errors(self):
        """HTTP 상태 코드별 오류 메시지를 검증한다."""

        cases = {
            400: "잘못된 Riot API 요청입니다.",
            401: "Riot API 인증에 실패했습니다.",
            403: "Riot API 접근 권한이 없습니다.",
            404: "요청한 계정 또는 경기 정보를 찾을 수 없습니다.",
            429: "Riot API 요청 제한에 도달했습니다. 잠시 후 다시 시도해주세요.",
            500: "Riot API 서버 오류가 발생했습니다.",
            503: "Riot API 응답 오류가 발생했습니다. "
        }

        for status, expected in cases.items():

            with self.subTest(status=status):

                request = httpx.Request(
                    "GET",
                    "https://example.com"
                )

                response = httpx.Response(
                    status,
                    request=request
                )

                error = httpx.HTTPStatusError(
                    "가상 HTTP 오류",
                    request=request,
                    response=response
                )

                self.assert_tool_error(error, expected)

    def test_timeout_error(self):

        self.assert_tool_error(
            httpx.ReadTimeout("가상 응답 시간 초과"),
            "Riot API 응답시간이 초과되었습니다. "
        )

    def test_request_error(self):

        self.assert_tool_error(
            httpx.ConnectError("가상 연결 오류"),
            "Riot API에 연결할 수 없습니다."
        )

    def test_file_not_found_error(self):

        self.assert_tool_error(
            FileNotFoundError("가상 파일 없음"),
            "필요한 설정 파일을 찾을 수 없습니다."
        )

    def test_value_error(self):

        self.assert_tool_error(
            ValueError("가상 설정 오류"),
            "입력값 또는 프로젝트 설정을 확인해 주세요."
        )

    @patch("server.get_cache_stats")
    @patch("server.initialize_database")
    def test_database_error(
        self,
        mock_initialize,
        mock_stats
    ):
        """실제 DB Tool에서 SQLite 오류 변환을 검증한다."""

        mock_stats.side_effect = sqlite3.OperationalError(
            "database is locked"
        )

        with self.assertRaises(ToolError) as context:
            get_database_status()

        self.assertEqual(
            str(context.exception),
            "데이터베이스 처리 중 오류가 발생했습니다."
        )

        mock_initialize.assert_called_once()
        mock_stats.assert_called_once()

    def test_json_decode_error(self):

        self.assert_tool_error(
            json.JSONDecodeError(
                "가상 JSON 오류",
                "invalid json",
                0
            ),
            "JSON 데이터 형식이 올바르지 않습니다."
        )

    def test_permission_error(self):

        self.assert_tool_error(
            PermissionError("가상 권한 오류"),
            "필요한 파일에 접근할 권한이 없습니다."
        )

    def test_tool_error_passthrough(self):
        """기존 ToolError 객체가 그대로 전달되는지 검증한다."""

        original_error = ToolError("기존 Tool 오류")

        @handle_tool_errors
        def failing_tool():
            raise original_error

        with self.assertRaises(ToolError) as context:
            failing_tool()

        self.assertIs(
            context.exception,
            original_error
        )

    def test_unexpected_error(self):
        """예상하지 못한 오류를 숨기지 않는지 검증한다."""

        @handle_tool_errors
        def failing_tool():
            raise RuntimeError("가상 프로그래밍 오류")

        with self.assertRaises(RuntimeError):
            failing_tool()
class TestToolInputValidation(unittest.TestCase):

    @patch("server.fetch_player_profile")
    def test_player_profile_normalizes_riot_id(
        self,
        mock_fetch
    ):
        """프로필 조회 전 Riot ID의 공백을 제거한다."""

        mock_fetch.return_value = {"status": "success"}

        result = get_player_profile(
            "  TestPlayer  ",
            "  KR1  "
        )

        mock_fetch.assert_called_once_with(
            "TestPlayer",
            "KR1"
        )

        self.assertEqual(
            result,
            {"status": "success"}
        )

    @patch("server.fetch_player_profile")
    def test_player_profile_rejects_blank_riot_id(
        self,
        mock_fetch
    ):
        """비어 있는 Riot ID는 프로필 조회 전에 차단한다."""

        cases = [
            ("", "KR1"),
            ("   ", "KR1"),
            ("TestPlayer", ""),
            ("TestPlayer", "   ")
        ]

        for game_name, tag_line in cases:

            with self.subTest(
                game_name=game_name,
                tag_line=tag_line
            ):

                with self.assertRaisesRegex(
                    ToolError,
                    "게임 이름과 태그를 모두 입력해야 합니다."
                ):
                    get_player_profile(
                        game_name,
                        tag_line
                    )

        mock_fetch.assert_not_called()

    @patch("server.fetch_recent_matches")
    def test_recent_matches_normalizes_riot_id(
        self,
        mock_fetch
    ):
        """최근 경기 조회 전 Riot ID의 공백을 제거한다."""

        mock_fetch.return_value = {"matches": []}

        result = get_recent_matches(
            "  TestPlayer  ",
            "  KR1  ",
            5
        )

        mock_fetch.assert_called_once_with(
            "TestPlayer",
            "KR1",
            5
        )

        self.assertEqual(
            result,
            {"matches": []}
        )

    @patch("server.fetch_recent_matches")
    def test_recent_matches_rejects_blank_riot_id(
        self,
        mock_fetch
    ):
        """비어 있는 Riot ID는 경기 조회 전에 차단한다."""

        cases = [
            ("", "KR1"),
            ("   ", "KR1"),
            ("TestPlayer", ""),
            ("TestPlayer", "   ")
        ]

        for game_name, tag_line in cases:

            with self.subTest(
                game_name=game_name,
                tag_line=tag_line
            ):

                with self.assertRaisesRegex(
                    ToolError,
                    "게임 이름과 태그를 모두 입력해야 합니다."
                ):
                    get_recent_matches(
                        game_name,
                        tag_line,
                        5
                    )

        mock_fetch.assert_not_called()

    @patch("server.fetch_match_timeline_analysis")
    def test_timeline_default_match_id(
        self,
        mock_fetch
    ):
        """경기 ID를 생략하면 None을 전달한다."""

        mock_fetch.return_value = {"status": "success"}

        result = analyze_match_timeline()

        mock_fetch.assert_called_once_with(None)

        self.assertEqual(
            result,
            {"status": "success"}
        )

    @patch("server.fetch_match_timeline_analysis")
    def test_timeline_explicit_none(
        self,
        mock_fetch
    ):
        """None을 직접 전달하는 경우도 허용한다."""

        mock_fetch.return_value = {"status": "success"}

        analyze_match_timeline(None)

        mock_fetch.assert_called_once_with(None)

    @patch("server.fetch_match_timeline_analysis")
    def test_timeline_valid_match_id(
        self,
        mock_fetch
    ):
        """정상 형식의 경기 ID를 전달한다."""

        mock_fetch.return_value = {"status": "success"}

        analyze_match_timeline("KR_1234567890")

        mock_fetch.assert_called_once_with(
            "KR_1234567890"
        )

    @patch("server.fetch_match_timeline_analysis")
    def test_timeline_normalizes_match_id(
        self,
        mock_fetch
    ):
        """경기 ID의 앞뒤 공백을 제거한다."""

        mock_fetch.return_value = {"status": "success"}

        analyze_match_timeline(
            "  KR_1234567890  "
        )

        mock_fetch.assert_called_once_with(
            "KR_1234567890"
        )

    @patch("server.fetch_match_timeline_analysis")
    def test_timeline_rejects_invalid_match_id(
        self,
        mock_fetch
    ):
        """잘못된 경기 ID는 분석 전에 차단한다."""

        cases = [
            "",
            "   ",
            "KR1234567890",
            "KR_ABC",
            "KR_",
            "_1234567890",
            "KR_123/extra",
            "KR_１２３"
        ]

        for match_id in cases:

            with self.subTest(match_id=match_id):

                with self.assertRaisesRegex(
                    ToolError,
                    "경기 ID는 KR_1234567890과 같은 형식이어야 합니다."
                ):
                    analyze_match_timeline(match_id)

        mock_fetch.assert_not_called()

class TestNumericInputValidation(unittest.TestCase):

    def assert_count_validation(
        self,
        tool,
        service_name,
        args,
        default_count
    ):
        """경기 조회 Tool의 공통 입력 검증을 검사한다."""

        with patch(service_name) as mock_fetch:

            mock_fetch.return_value = {
                "status": "success"
            }

            # 정상 입력 및 경계값 검사
            for count in (1, 2, 19, 20):

                with self.subTest(count=count):

                    mock_fetch.reset_mock()

                    result = tool(*args, count=count)

                    mock_fetch.assert_called_once_with(
                        *args, count
                    )

                    self.assertEqual(
                        result,
                        {"status": "success"}
                    )

            # 기본값 검사
            mock_fetch.reset_mock()

            tool(*args)

            mock_fetch.assert_called_once_with(
                *args, default_count
            )

            # 허용 범위를 벗어난 입력 검사
            mock_fetch.reset_mock()

            for count in (-1, 0, 21):

                with self.subTest(count=count):

                    with self.assertRaisesRegex(
                        ToolError,
                        "조회 경기 수는 1~20이어야 합니다."
                    ):
                        tool(*args, count=count)

            # 잘못된 자료형 검사
            for count in (3.5, 5.0, "5", True, False, None):

                with self.subTest(count=count):

                    with self.assertRaisesRegex(
                        ToolError,
                        "조회 경기 수는 정수여야 합니다."
                    ):
                        tool(*args, count=count)

            mock_fetch.assert_not_called()

    def test_recent_matches_count_validation(self):
        """최근 경기 조회 수를 검증한다."""

        self.assert_count_validation(
            get_recent_matches,
            "server.fetch_recent_matches",
            ("TestPlayer", "KR1"),
            5
        )

    def test_duo_matches_count_validation(self):
        """듀오 경기 분석의 조회 수를 검증한다."""

        self.assert_count_validation(
            analyze_duo_matches,
            "server.fetch_duo_analysis",
            (),
            20
        )

    def test_champion_combinations_count_validation(self):
        """챔피언 조합 분석의 조회 수를 검증한다."""

        self.assert_count_validation(
            get_champion_combinations,
            "server.fetch_champion_combinations",
            (),
            20
        )

    def test_collect_duo_history_count_validation(self):
        """듀오 경기 데이터 수집의 조회 수를 검증한다."""

        self.assert_count_validation(
            collect_duo_history,
            "server.collect_duo_history_data",
            (),
            10
        )

    def test_kda_all_zero(self):
        """킬, 데스, 어시스트가 모두 0인 경우를 검증한다."""

        result = calculate_kda(0, 0, 0)

        self.assertEqual(
            result["kda"],
            0.0
        )

    def test_kda_rejects_negative_values(self):
        """각 매개변수의 음수 입력을 차단한다."""

        cases = [
            (-1, 2, 3),
            (5, -1, 3),
            (5, 2, -1)
        ]

        for values in cases:

            with self.subTest(values=values):

                with self.assertRaisesRegex(
                    ToolError,
                    "킬, 데스, 어시스트는 음수가 될 수 없습니다."
                ):
                    calculate_kda(*values)

    def test_kda_rejects_non_integer_values(self):
        """각 매개변수의 잘못된 자료형을 차단한다."""

        invalid_values = (
            3.5,
            5.0,
            "5",
            True,
            False,
            None
        )

        for value in invalid_values:

            cases = [
                (value, 2, 3),
                (5, value, 3),
                (5, 2, value)
            ]

            for values in cases:

                with self.subTest(values=values):

                    with self.assertRaisesRegex(
                        ToolError,
                        "킬, 데스, 어시스트는 정수여야 합니다."
                    ):
                        calculate_kda(*values)

if __name__ == "__main__":
    unittest.main()