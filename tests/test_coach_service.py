
import unittest

from unittest.mock import patch

from coach_service import (
    fetch_player_profile,
    fetch_duo_profile,
    fetch_recent_matches,
    collect_duo_matches
)

from coach_service import (
    build_bot_gold_report,
    find_latest_bot_match,
    collect_duo_history_data,
    summarize_gold_swings
)

from coach_service import fetch_duo_history_analysis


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

    
    def test_bot_gold_report(self):

        support = {
            "differences": [
                {"minute": 5, "gold_diff": 200},
                {"minute": 10, "gold_diff": 500}
            ]
        }

        adc = {
            "differences": [
                {"minute": 5, "gold_diff": -300},
                {"minute": 10, "gold_diff": -1000}
            ]
        }

        result = build_bot_gold_report(
            support,
            adc
        )

        self.assertEqual(len(result), 2)

        self.assertEqual(
            result[0]["bot_gold_diff"],
            -100
        )

        self.assertEqual(
            result[1]["bot_gold_diff"],
            -500
        )


    def test_bot_gold_common_minutes(self):

        support = {
            "differences": [
                {"minute": 5, "gold_diff": 100},
                {"minute": 10, "gold_diff": 200}
            ]
        }

        adc = {
            "differences": [
                {"minute": 10, "gold_diff": 300},
                {"minute": 15, "gold_diff": 400}
            ]
        }

        result = build_bot_gold_report(
            support,
            adc
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["minute"], 10)
        self.assertEqual(result[0]["bot_gold_diff"], 500)


    def test_empty_bot_gold_report(self):

        result = build_bot_gold_report(
            None,
            None
        )

        self.assertEqual(result, [])


    @patch("coach_service.analyze_match")
    @patch("coach_service.get_match_detail")
    @patch("coach_service.get_match_ids")
    def test_find_latest_bot_match(
        self,
        mock_ids,
        mock_detail,
        mock_analyze
    ):

        mock_ids.return_value = [
            "KR_1",
            "KR_2",
            "KR_3"
        ]

        mock_analyze.side_effect = [
            {
                "remake": True,
                "duo_type": "BOT_DUO"
            },
            {
                "remake": False,
                "duo_type": "BOT_DUO"
            }
        ]

        result = find_latest_bot_match({
            "support": "support-test",
            "adc": "adc-test"
        })

        self.assertEqual(result, "KR_2")

        self.assertEqual(
            mock_detail.call_count,
            2
        )


    @patch("coach_service.get_duo_puuids")
    def test_invalid_history_count(
        self,
        mock_puuids
    ):

        with self.assertRaises(ValueError):

            collect_duo_history_data(0)

        mock_puuids.assert_not_called()


    def test_summarize_gold_swings(self):

        swings = [{
            "start": 600000,
            "end": 660000,
            "before": 1000,
            "after": -1000,
            "change": -2000,
            "events": [{
                "timestamp": 630000,
                "type": "CHAMPION_KILL",
                "killerId": 1,
                "victimId": 6
            }]
        }]

        result = summarize_gold_swings(swings)

        self.assertEqual(result[0]["start"], "10:00")
        self.assertEqual(result[0]["end"], "11:00")
        self.assertEqual(result[0]["change"], -2000)

        self.assertEqual(
            result[0]["events"][0]["time"],
            "10:30"
        )

    @patch("coach_service.get_duo_puuids")
    @patch("coach_service.get_cached_match_ids")
    @patch("coach_service.initialize_database")
    def test_empty_duo_history(
        self,
        mock_initialize,
        mock_match_ids,
        mock_puuids
    ):

        mock_match_ids.return_value = []

        result = fetch_duo_history_analysis()

        self.assertEqual(
            result["cached_match_count"],
            0
        )

        self.assertEqual(
            result["analyzed_match_count"],
            0
        )

        self.assertEqual(
            result["skipped_match_count"],
            0
        )

        self.assertIsNone(result["stats"])

        mock_initialize.assert_called_once()

        mock_match_ids.assert_called_once_with(
            require_timeline=True
        )

        mock_puuids.assert_not_called()

    
    @patch("coach_service.calculate_history_stats")
    @patch("coach_service.analyze_history_match")
    @patch("coach_service.get_cached_timeline")
    @patch("coach_service.get_cached_match")
    @patch("coach_service.get_duo_puuids")
    @patch("coach_service.get_cached_match_ids")
    @patch("coach_service.initialize_database")
    def test_duo_history_analysis(
        self,
        mock_initialize,
        mock_match_ids,
        mock_puuids,
        mock_match,
        mock_timeline,
        mock_analyze,
        mock_stats
    ):

        mock_match_ids.return_value = [
            "KR_1",
            "KR_2"
        ]

        mock_puuids.return_value = {
            "support": "support-test",
            "adc": "adc-test"
        }

        mock_match.return_value = {
            "sample": "match"
        }

        mock_timeline.return_value = {
            "sample": "timeline"
        }

        mock_analyze.side_effect = [
            {"win": True},
            {"win": False}
        ]

        mock_stats.return_value = {
            "total": 2,
            "wins": 1,
            "losses": 1,
            "win_rate": 50.0
        }

        result = fetch_duo_history_analysis()

        self.assertEqual(
            result["cached_match_count"],
            2
        )

        self.assertEqual(
            result["analyzed_match_count"],
            2
        )

        self.assertEqual(
            result["skipped_match_count"],
            0
        )

        self.assertEqual(
            result["stats"]["win_rate"],
            50.0
        )

        self.assertEqual(
            mock_analyze.call_count,
            2
        )

        mock_stats.assert_called_once_with([
            {"win": True},
            {"win": False}
        ])

    @patch("coach_service.calculate_history_stats")
    @patch("coach_service.analyze_history_match")
    @patch("coach_service.get_cached_timeline")
    @patch("coach_service.get_cached_match")
    @patch("coach_service.get_duo_puuids")
    @patch("coach_service.get_cached_match_ids")
    @patch("coach_service.initialize_database")
    def test_duo_history_skipped_matches(
        self,
        mock_initialize,
        mock_match_ids,
        mock_puuids,
        mock_match,
        mock_timeline,
        mock_analyze,
        mock_stats
    ):

        mock_match_ids.return_value = [
            "KR_1",
            "KR_2",
            "KR_3"
        ]

        mock_puuids.return_value = {
            "support": "support-test",
            "adc": "adc-test"
        }

        mock_match.return_value = {
            "sample": "match"
        }

        mock_timeline.side_effect = [
            {"sample": "timeline"},
            None,
            {"sample": "timeline"}
        ]

        mock_analyze.side_effect = [
            {"win": True},
            None
        ]

        mock_stats.return_value = {
            "total": 1,
            "wins": 1,
            "losses": 0,
            "win_rate": 100.0
        }

        result = fetch_duo_history_analysis()

        self.assertEqual(
            result["cached_match_count"],
            3
        )

        self.assertEqual(
            result["analyzed_match_count"],
            1
        )

        self.assertEqual(
            result["skipped_match_count"],
            2
        )

        self.assertEqual(
            mock_analyze.call_count,
            2
        )

        mock_stats.assert_called_once_with([
            {"win": True}
        ])

if __name__ == "__main__":
    unittest.main()
