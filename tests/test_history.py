import unittest

from history import calculate_history_stats

class TestHistory(unittest.TestCase):

    def test_empty_history(self):

        self.assertIsNone(
            calculate_history_stats([])
        )

    def test_history_stats(self):

        matches = [
            {
                "win": True,
                "gold_diff_15": 1000,
                "duo_deaths": 6
            },

            {
                "win":False,
                "gold_diff_15": -500,
                "duo_deaths": 10
            },

            {
                "win": True,
                "gold_diff_15": -200,
                "duo_deaths": 8
            }
        ]

        result = calculate_history_stats(matches)

        self.assertEqual(result["total"], 3)
        self.assertEqual(result["wins"], 2)

        self.assertAlmostEqual(
            result["win_rate"],
            200 / 3
        )

        self.assertEqual(
            result["average_gold_diff_15"],
            100
        )

        self.assertEqual(
            result["average_duo_deaths"],
            8
        )

        self.assertEqual(
            result["ahead_win_rate"],
            100
        )

        self.assertEqual(
            result["behind_win_rate"],
            50
        )

    def test_no_ahead_matches(self):

        matches = [
            {
                "win": False,
                "gold_diff_15": -1000,
                "duo_deaths": 10
            }
        ]

        result = calculate_history_stats(matches)

        self.assertIsNone(
            result["ahead_win_rate"]
        )

        self.assertEqual(
            result["behind_win_rate"],
            0
        )

if __name__ == "__main__":
    unittest.main()