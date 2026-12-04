
import unittest

from unittest.mock import patch

from coach_service import (
    fetch_player_profile,
    fetch_duo_profile,
    fetch_recent_matches,
    collect_duo_matches
)


class TestCoachService(unittest.TestCase):

    @patch("coach_service.get_rank")
    @patch("coach_service.get_account")
    def test_ranked_profile(
        self,
        mock_account,
        mock_rank
    ):

        mock_account.return_value = {
            "gameName": "TestPlayer",
            "tagLine": "KR1",
            "puuid": "test-puuid"
        }

        mock_rank.return_value = [{
            "queueType": "RANKED_SOLO_5x5",
            "tier": "GOLD",
            "rank": "III",
            "leaguePoints": 50,
            "wins": 60,
            "losses": 40
        }]

        result = fetch_player_profile(
            "TestPlayer",
            "KR1"
        )

        self.assertTrue(result["ranked"])

        self.assertEqual(
            result["solo_rank"]["win_rate"],
            60.0
        )

        self.assertNotIn("puuid", result)

        mock_rank.assert_called_once_with(
            "test-puuid"
        )


    @patch("coach_service.get_rank")
    @patch("coach_service.get_account")
    def test_unranked_profile(
        self,
        mock_account,
        mock_rank
    ):

        mock_account.return_value = {
            "gameName": "TestPlayer",
            "tagLine": "KR1",
            "puuid": "test-puuid"
        }

        mock_rank.return_value = []

        result = fetch_player_profile(
            "TestPlayer",
            "KR1"
        )

        self.assertFalse(result["ranked"])
        self.assertIsNone(result["solo_rank"])


    @patch("coach_service.fetch_player_profile")
    @patch("coach_service.load_players")
    def test_duo_profile(
        self,
        mock_players,
        mock_profile
    ):

        mock_players.return_value = {
            "support": {
                "game_name": "SupportTest",
                "tag_line": "KR1"
            },
            "adc": {
                "game_name": "AdcTest",
                "tag_line": "KR1"
            }
        }

        mock_profile.side_effect = [
            {"game_name": "SupportTest"},
            {"game_name": "AdcTest"}
        ]

        result = fetch_duo_profile()

        self.assertEqual(
            result["support"]["game_name"],
            "SupportTest"
        )

        self.assertEqual(
            result["adc"]["game_name"],
            "AdcTest"
        )

        self.assertEqual(
            mock_profile.call_count,
            2
        )


    @patch("coach_service.get_account")
    def test_invalid_recent_count(
        self,
        mock_account
    ):

        with self.assertRaises(ValueError):

            fetch_recent_matches(
                "TestPlayer",
                "KR1",
                count=0
            )

        mock_account.assert_not_called()


    @patch("coach_service.load_players")
    def test_invalid_duo_count(
        self,
        mock_players
    ):

        with self.assertRaises(ValueError):

            collect_duo_matches(count=21)

        mock_players.assert_not_called()


if __name__ == "__main__":
    unittest.main()
