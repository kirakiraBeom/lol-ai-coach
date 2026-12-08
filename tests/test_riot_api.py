
import unittest
import httpx

from unittest.mock import patch

from riot_api import request_api


class TestRiotAPI(unittest.TestCase):

    URL = "https://example.com/test"

    def setUp(self):

        # 실제 API Key 대신 테스트용 값 사용
        key_patcher = patch(
            "riot_api.API_KEY",
            "test-api-key"
        )

        key_patcher.start()

        # 테스트 종료 후 원래 설정 복구
        self.addCleanup(key_patcher.stop)

    def make_response(
        self,
        status_code,
        headers=None,
        data=None
    ):

        # 실제 네트워크 요청 없이 HTTP 응답 객체 생성
        return httpx.Response(
            status_code=status_code,
            headers=headers or {},
            json=data if data is not None else {},
            request=httpx.Request("GET", self.URL)
        )

    # 1. 정상 요청
    @patch("riot_api.time.sleep")
    @patch("riot_api.httpx.get")
    def test_request_success(self, mock_get, mock_sleep):

        mock_get.return_value = self.make_response(
            200,
            data={"status": "success"}
        )

        result = request_api(self.URL)

        self.assertEqual(
            result,
            {"status": "success"}
        )

        mock_get.assert_called_once_with(
            self.URL,
            headers={"X-Riot-Token": "test-api-key"},
            params=None,
            timeout=10.0
        )

        mock_sleep.assert_not_called()

    # 2. API Key 누락
    @patch("riot_api.httpx.get")
    def test_missing_api_key(self, mock_get):

        with patch("riot_api.API_KEY", None):

            with self.assertRaises(ValueError):
                request_api(self.URL)

        mock_get.assert_not_called()

    # 3. 요청 제한 이후 정상 응답
    @patch("riot_api.time.sleep")
    @patch("riot_api.httpx.get")
    def test_retry_after_success(
        self,
        mock_get,
        mock_sleep
    ):

        mock_get.side_effect = [
            self.make_response(
                429,
                headers={"Retry-After": "2"}
            ),
            self.make_response(
                200,
                data={"status": "success"}
            )
        ]

        result = request_api(self.URL)

        self.assertEqual(
            result["status"],
            "success"
        )

        self.assertEqual(mock_get.call_count, 2)

        mock_sleep.assert_called_once_with(2)

    # 4. 최대 재시도 횟수 초과
    @patch("riot_api.time.sleep")
    @patch("riot_api.httpx.get")
    def test_retry_exhausted(
        self,
        mock_get,
        mock_sleep
    ):

        mock_get.return_value = self.make_response(
            429,
            headers={"Retry-After": "1"}
        )

        with self.assertRaises(
            httpx.HTTPStatusError
        ) as context:

            request_api(self.URL)

        self.assertEqual(
            context.exception.response.status_code,
            429
        )

        self.assertEqual(mock_get.call_count, 4)
        self.assertEqual(mock_sleep.call_count, 3)

    # 5. 유효하지 않은 대기 시간
    @patch("riot_api.time.sleep")
    @patch("riot_api.httpx.get")
    def test_invalid_retry_after(
        self,
        mock_get,
        mock_sleep
    ):

        invalid_headers = [
            {},
            {"Retry-After": "abc"},
            {"Retry-After": "-1"},
            {"Retry-After": "60"}
        ]

        for headers in invalid_headers:

            with self.subTest(headers=headers):

                mock_get.reset_mock()
                mock_sleep.reset_mock()

                mock_get.return_value = (
                    self.make_response(
                        429,
                        headers=headers
                    )
                )

                with self.assertRaises(
                    httpx.HTTPStatusError
                ) as context:

                    request_api(self.URL)

                self.assertEqual(
                    context.exception.response.status_code,
                    429
                )

                mock_get.assert_called_once()
                mock_sleep.assert_not_called()

    # 6. 429 이외의 HTTP 오류
    @patch("riot_api.time.sleep")
    @patch("riot_api.httpx.get")
    def test_non_retryable_http_error(
        self,
        mock_get,
        mock_sleep
    ):

        for status in (403, 404, 500):

            with self.subTest(status=status):

                mock_get.reset_mock()
                mock_sleep.reset_mock()

                mock_get.return_value = (
                    self.make_response(status)
                )

                with self.assertRaises(
                    httpx.HTTPStatusError
                ) as context:

                    request_api(self.URL)

                self.assertEqual(
                    context.exception.response.status_code,
                    status
                )

                mock_get.assert_called_once()
                mock_sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
