import unittest
from collections import Counter

from kit.brief_app import build_payload


class BuildPayloadTests(unittest.TestCase):
    def test_windows_require_six_total_picks(self):
        team_picks = {
            ("Alpha", "mid", "14.1"): Counter({"Ahri": 4, "Zed": 1}),
            ("Alpha", "mid", "14.2"): Counter({"Ahri": 4, "Zed": 2}),
            ("Beta", "top", "14.1"): Counter({"Garen": 5}),
        }

        result = build_payload(team_picks, {}, {})

        self.assertEqual(set(result), {"Alpha"})
        self.assertEqual(set(result["Alpha"]), {"14.2"})
        self.assertEqual(result["Alpha"]["14.2"]["mid"]["n"], 6)
        self.assertEqual([claim["k"] for claim in result["Alpha"]["14.2"]["mid"]["claims"]],
                         [4, 2])

    def test_league_rates_and_default_shrinkage_use_matching_role_and_patch(self):
        team_picks = {("Alpha", "mid", "14.1"): Counter({"Ahri": 6, "Zed": 4})}
        league_picks = {
            ("mid", "14.1"): Counter({"Ahri": 19, "Zed": 9, "Other": 2}),
            ("top", "14.1"): Counter({"Ahri": 1}),
            ("mid", "14.2"): Counter({"Ahri": 80}),
        }
        league_n = {("mid", "14.1"): 30, ("top", "14.1"): 1, ("mid", "14.2"): 80}

        window = build_payload(team_picks, league_picks, league_n)["Alpha"]["14.1"]["mid"]
        ahri, zed = window["claims"]

        self.assertEqual(window["n"], 10)
        self.assertEqual((ahri["c"], ahri["k"], ahri["n"]), ("Ahri", 6, 10))
        # Ahri: league = (19 + 1)/(30 + 170) = .1;
        # shrunk = (6 + 20*.1)/(10 + 20) = 8/30; lift = 8/30 - .1.
        self.assertAlmostEqual(ahri["pl"], 0.1)
        self.assertAlmostEqual(ahri["p"], 0.2667)
        self.assertAlmostEqual(ahri["l"], 0.1667)
        self.assertTrue(ahri["ok"])
        # Zed: league = (9 + 1)/200 = .05;
        # shrunk = (4 + 20*.05)/30 = 5/30; lift = 5/30 - .05.
        self.assertEqual((zed["c"], zed["k"], zed["n"]), ("Zed", 4, 10))
        self.assertAlmostEqual(zed["pl"], 0.05)
        self.assertAlmostEqual(zed["p"], 0.1667)
        self.assertAlmostEqual(zed["l"], 0.1167)
        self.assertTrue(zed["ok"])

    def test_zero_or_missing_league_games_use_vocabulary_denominator(self):
        team_picks = {("Alpha", "mid", "14.1"): Counter({"Ahri": 6})}

        # Explicit zero games still uses the supplied count: league = (4 + 1)/170;
        # shrunk = (6 + 20*5/170)/26 = 56/221; lift = 56/221 - 5/170.
        claim = build_payload(team_picks, {("mid", "14.1"): Counter({"Ahri": 4})},
                              {("mid", "14.1"): 0})["Alpha"]["14.1"]["mid"]["claims"][0]
        self.assertAlmostEqual(claim["pl"], 0.0294)
        self.assertAlmostEqual(claim["p"], 0.2534)
        self.assertAlmostEqual(claim["l"], 0.2240)
        self.assertTrue(claim["ok"])

        # Missing counts and games: league = 1/170;
        # shrunk = (6 + 20/170)/26 = 4/17; lift = 4/17 - 1/170 = 39/170.
        claim = build_payload(team_picks, {}, {})["Alpha"]["14.1"]["mid"]["claims"][0]
        self.assertAlmostEqual(claim["pl"], 0.0059)
        self.assertAlmostEqual(claim["p"], 0.2353)
        self.assertAlmostEqual(claim["l"], 0.2294)
        self.assertTrue(claim["ok"])

    def test_custom_shrinkage_weight(self):
        team_picks = {("Alpha", "mid", "14.1"): Counter({"Ahri": 6, "Zed": 4})}
        league_picks = {("mid", "14.1"): Counter({"Ahri": 19, "Zed": 9, "Other": 2})}
        league_n = {("mid", "14.1"): 30}

        claims = build_payload(team_picks, league_picks, league_n, m=10)["Alpha"]["14.1"]["mid"]["claims"]

        # Ahri: league = 20/200 = .1; shrunk = (6 + 10*.1)/20 = .35;
        # lift = .35 - .1 = .25.
        self.assertAlmostEqual(claims[0]["pl"], 0.1)
        self.assertAlmostEqual(claims[0]["p"], 0.35)
        self.assertAlmostEqual(claims[0]["l"], 0.25)
        # Zed: league = 10/200 = .05; shrunk = (4 + 10*.05)/20 = .225;
        # lift = .225 - .05 = .175.
        self.assertAlmostEqual(claims[1]["pl"], 0.05)
        self.assertAlmostEqual(claims[1]["p"], 0.225)
        self.assertAlmostEqual(claims[1]["l"], 0.175)

    def test_ok_uses_unrounded_lift_at_the_inclusive_threshold(self):
        team_picks = {("Alpha", "mid", "14.1"): Counter({"Caitlyn": 4, "Ahri": 1, "Zed": 1})}
        league_picks = {("mid", "14.1"): Counter({"Ahri": 799, "Zed": 800, "Caitlyn": 209})}
        league_n = {("mid", "14.1"): 9830}

        claims = {claim["c"]: claim for claim in
                  build_payload(team_picks, league_picks, league_n)["Alpha"]["14.1"]["mid"]["claims"]}

        # Ahri: league = 800/10000 = .08; shrunk = (1 + 20*.08)/26 = .1;
        # lift = .1 - .08 = .02, so the inclusive threshold accepts it.
        self.assertAlmostEqual(claims["Ahri"]["pl"], 0.08)
        self.assertAlmostEqual(claims["Ahri"]["p"], 0.1)
        self.assertAlmostEqual(claims["Ahri"]["l"], 0.02)
        self.assertTrue(claims["Ahri"]["ok"])
        # Zed: league = 801/10000 = .0801; shrunk = 2.602/26 = .1000769...;
        # lift = .0199769..., which rounds to .02 but is still below the threshold.
        self.assertAlmostEqual(claims["Zed"]["pl"], 0.0801)
        self.assertAlmostEqual(claims["Zed"]["p"], 0.1001)
        self.assertAlmostEqual(claims["Zed"]["l"], 0.02)
        self.assertFalse(claims["Zed"]["ok"])
        # Caitlyn: league = 210/10000 = .021; shrunk = 4.42/26 = .17;
        # lift = .17 - .021 = .149.
        self.assertAlmostEqual(claims["Caitlyn"]["pl"], 0.021)
        self.assertAlmostEqual(claims["Caitlyn"]["p"], 0.17)
        self.assertAlmostEqual(claims["Caitlyn"]["l"], 0.149)
        self.assertTrue(claims["Caitlyn"]["ok"])

    def test_only_six_most_picked_are_kept_but_all_picks_count_in_n(self):
        team_picks = {("Alpha", "mid", "14.1"): Counter({
            "Ahri": 7, "Braum": 6, "Caitlyn": 5, "Diana": 4,
            "Ekko": 3, "Fiora": 2, "Garen": 1,
        })}

        window = build_payload(team_picks, {}, {})["Alpha"]["14.1"]["mid"]
        claims = window["claims"]

        self.assertEqual(window["n"], 28)
        self.assertEqual([claim["c"] for claim in claims],
                         ["Ahri", "Braum", "Caitlyn", "Diana", "Ekko", "Fiora"])
        self.assertEqual([claim["k"] for claim in claims], [7, 6, 5, 4, 3, 2])
        self.assertTrue(all(claim["n"] == 28 for claim in claims))
        # League = 1/170 for each; Ahri's shrunk = (7 + 20/170)/48 = 121/816,
        # and lift = 121/816 - 1/170 = .1424019... .
        self.assertAlmostEqual(claims[0]["pl"], 0.0059)
        self.assertAlmostEqual(claims[0]["p"], 0.1483)
        self.assertAlmostEqual(claims[0]["l"], 0.1424)
        # Fiora's shrunk = (2 + 20/170)/48 = .0441176...;
        # lift = .0441176... - 1/170 = .0382352... .
        self.assertAlmostEqual(claims[-1]["pl"], 0.0059)
        self.assertAlmostEqual(claims[-1]["p"], 0.0441)
        self.assertAlmostEqual(claims[-1]["l"], 0.0382)

    def test_window_is_dropped_when_no_claim_is_ok(self):
        team_picks = {
            ("Alpha", "mid", "14.1"): Counter({"Ahri": 3, "Zed": 3}),
            ("Alpha", "top", "14.1"): Counter({"Garen": 6}),
            ("Beta", "mid", "14.1"): Counter({"Ahri": 3, "Zed": 3}),
        }
        league_picks = {("mid", "14.1"): Counter({"Ahri": 5000, "Zed": 5000})}
        league_n = {("mid", "14.1"): 10000}

        result = build_payload(team_picks, league_picks, league_n)

        # For both mid champions, league = 5001/10170 = .4917404...;
        # shrunk = (3 + 20*5001/10170)/26 = .4936465...;
        # lift = .0019061..., below .02. The top window remains above the threshold.
        self.assertEqual(set(result), {"Alpha"})
        self.assertEqual(set(result["Alpha"]["14.1"]), {"top"})
        self.assertEqual(result["Alpha"]["14.1"]["top"]["claims"][0]["c"], "Garen")
        self.assertEqual(build_payload({("Beta", "mid", "14.1"): Counter({"Ahri": 3, "Zed": 3})},
                                       league_picks, league_n), {})


if __name__ == "__main__":
    unittest.main()