import csv
import os
import tempfile
import unittest

from kit.brief_app import load


class LoadSeriesTests(unittest.TestCase):
    def load_rows(self, rows):
        fields = ["gameid", "position", "champion", "patch", "teamname", "date"]
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "games.csv")
            with open(path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            return load(path)

    def row(self, **overrides):
        row = {"gameid": "series_game_1", "position": "top", "champion": "Ahri",
               "patch": "14.1", "teamname": "Alpha", "date": "2025-01-02 12:34:56"}
        row.update(overrides)
        return row

    def test_positions_and_teams_accumulate_in_one_game(self):
        roles = ["top", "jng", "mid", "bot", "sup"]
        champions = ["Ahri", "Braum", "Caitlyn", "Diana", "Ekko",
                     "Fiora", "Garen", "Hwei", "Irelia", "Jinx"]
        rows = [self.row(position=role, champion=champion, teamname=team)
                for team, picks in (("Alpha", champions[:5]), ("Beta", champions[5:]))
                for role, champion in zip(roles, picks)]

        _, _, _, series_games = self.load_rows(rows)

        self.assertEqual(series_games, {"series": {1: {
            "picks": set(champions), "patch": "14.1", "teams": {"Alpha", "Beta"},
            "date": "2025-01-02",
        }}})

    def test_duplicate_game_team_and_position_is_counted_once(self):
        original = self.row()
        rows = [original, original.copy(), self.row(champion="Braum")]

        team_picks, league_picks, league_n, series_games = self.load_rows(rows)

        self.assertEqual(series_games["series"][1]["picks"], {"Ahri"})
        self.assertEqual(team_picks[("Alpha", "top", "14.1")], {"Ahri": 1})
        self.assertEqual(league_picks[("top", "14.1")], {"Ahri": 1})
        self.assertEqual(league_n[("top", "14.1")], 1)

    def test_game_id_without_game_marker_has_no_series_entry(self):
        _, _, _, series_games = self.load_rows([self.row(gameid="standalone")])

        self.assertEqual(series_games, {})

    def test_non_integer_game_suffix_is_skipped(self):
        rows = [self.row(gameid="series_game_"),
                self.row(gameid="series_game_1extra", champion="Braum"),
                self.row(gameid="series_game_2", champion="Caitlyn")]

        _, _, _, series_games = self.load_rows(rows)

        self.assertEqual(series_games, {"series": {2: {
            "picks": {"Caitlyn"}, "patch": "14.1", "teams": {"Alpha"},
            "date": "2025-01-02",
        }}})

    def test_invalid_positions_are_ignored(self):
        rows = [self.row(position="team", champion="Braum"),
                self.row(position="jungle", champion="Caitlyn"),
                self.row(position="", champion="Diana"),
                self.row(position=" MID ", champion="Ekko")]

        team_picks, league_picks, league_n, series_games = self.load_rows(rows)

        self.assertEqual(series_games["series"][1]["picks"], {"Ekko"})
        self.assertEqual(dict(team_picks), {("Alpha", "mid", "14.1"): {"Ekko": 1}})
        self.assertEqual(dict(league_picks), {("mid", "14.1"): {"Ekko": 1}})
        self.assertEqual(dict(league_n), {("mid", "14.1"): 1})

    def test_game_numbers_use_last_game_marker(self):
        rows = [self.row(gameid="league_game_final_game_1"),
                self.row(gameid="league_game_final_game_2", champion="Braum")]

        _, _, _, series_games = self.load_rows(rows)

        self.assertEqual(set(series_games), {"league_game_final"})
        self.assertEqual(set(series_games["league_game_final"]), {1, 2})
        self.assertEqual(series_games["league_game_final"][1]["picks"], {"Ahri"})
        self.assertEqual(series_games["league_game_final"][2]["picks"], {"Braum"})


if __name__ == "__main__":
    unittest.main()