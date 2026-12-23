import unittest

from kit.brief_app import build_series


def game(picks, teams=("Alpha", "Beta"), date="2025-01-01"):
    return {"picks": set(picks), "teams": set(teams), "date": date, "patch": "14.1"}


class BuildSeriesTests(unittest.TestCase):
    def test_game_one_pick_stays_locked_for_all_later_games(self):
        games = {
            3: game(["Caitlyn"]),
            1: game(["Ahri"]),
            5: game(["Ekko"]),
            2: game(["Braum"]),
            4: game(["Diana"]),
        }

        record = build_series({"series": games}, {"Alpha"})["Alpha"][0]

        self.assertEqual(record["games"], [1, 2, 3, 4, 5])
        self.assertNotIn("Ahri", record["locked"]["1"])
        for game_number in range(2, 6):
            with self.subTest(game=game_number):
                self.assertIn("Ahri", record["locked"][str(game_number)])

    def test_locked_lists_are_sorted_and_local_to_earlier_games_of_each_series(self):
        series_games = {
            "first": {
                3: game(["Diana", "Ahri"]),
                1: game(["Zed", "Braum"]),
                4: game(["Garen"]),
                2: game(["Caitlyn", "Braum"]),
            },
            "second": {
                2: game(["Yasuo"]),
                3: game(["Zoe"]),
                1: game(["Xayah"]),
            },
        }

        records = {record["id"]: record for record in
                   build_series(series_games, {"Alpha"})["Alpha"]}

        self.assertEqual(records["first"]["locked"], {
            "1": [],
            "2": ["Braum", "Zed"],
            "3": ["Braum", "Caitlyn", "Zed"],
            "4": ["Ahri", "Braum", "Caitlyn", "Diana", "Zed"],
        })
        self.assertEqual(records["first"]["n_locked"], {"1": 0, "2": 2, "3": 3, "4": 5})
        self.assertEqual(records["second"]["locked"], {
            "1": [], "2": ["Xayah"], "3": ["Xayah", "Yasuo"],
        })
        self.assertEqual(records["second"]["n_locked"], {"1": 0, "2": 1, "3": 2})

    def test_series_with_fewer_than_three_games_are_dropped(self):
        series_games = {
            "empty": {},
            "one": {1: game(["Ahri"])},
            "two": {1: game(["Ahri"]), 2: game(["Braum"])},
            "three": {1: game(["Ahri"]), 2: game(["Braum"]), 3: game(["Caitlyn"])},
        }

        result = build_series(series_games, {"Alpha"})

        self.assertEqual([record["id"] for record in result["Alpha"]], ["three"])
        self.assertEqual([record["id"] for record in result["Beta"]], ["three"])

    def test_series_involving_more_than_two_teams_is_dropped(self):
        series_games = {
            "invalid": {
                1: game(["Ahri"]),
                2: game(["Braum"], teams=("Alpha", "Gamma")),
                3: game(["Caitlyn"]),
            },
            "valid": {number: game(["Ahri"]) for number in range(1, 4)},
        }

        result = build_series(series_games, {"Alpha", "Gamma"})

        self.assertEqual(set(result), {"Alpha", "Beta"})
        self.assertEqual([record["id"] for record in result["Alpha"]], ["valid"])
        self.assertEqual([record["id"] for record in result["Beta"]], ["valid"])

    def test_series_without_a_payload_team_is_dropped(self):
        series_games = {
            "included": {number: game(["Ahri"]) for number in range(1, 4)},
            "excluded": {
                number: game(["Braum"], teams=("Gamma", "Delta"))
                for number in range(1, 4)
            },
        }

        result = build_series(series_games, {"Alpha"})

        self.assertEqual(set(result), {"Alpha", "Beta"})
        self.assertEqual([record["id"] for record in result["Alpha"]], ["included"])
        self.assertEqual([record["id"] for record in result["Beta"]], ["included"])
        self.assertEqual(build_series(series_games, {"Other"}), {})

    def test_each_team_keeps_twelve_newest_series_by_date_then_id(self):
        series_games = {}
        for number in range(14):
            date = "2025-01-03" if number < 5 else "2025-01-02" if number < 10 else "2025-01-01"
            series_games[f"series-{number:02d}"] = {
                game_number: game(["Ahri"], date=date) for game_number in range(1, 4)
            }
        for number in range(2):
            series_games[f"extra-{number}"] = {
                game_number: game(["Braum"], teams=("Beta", "Gamma"), date="2025-01-04")
                for game_number in range(1, 4)
            }

        result = build_series(series_games, {"Alpha", "Beta", "Gamma"})

        alpha_ids = ["series-04", "series-03", "series-02", "series-01", "series-00",
                     "series-09", "series-08", "series-07", "series-06", "series-05",
                     "series-13", "series-12"]
        self.assertEqual([record["id"] for record in result["Alpha"]], alpha_ids)
        self.assertEqual([record["id"] for record in result["Beta"]],
                         ["extra-1", "extra-0"] + alpha_ids[:10])
        self.assertEqual([record["id"] for record in result["Gamma"]], ["extra-1", "extra-0"])


if __name__ == "__main__":
    unittest.main()