import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tti  # noqa: E402

DAY0 = 738000  # ordinal -> real ISO dates so to_weekly works


def bar(i, o, h, l, c, v=2e6):
    import datetime as dt
    return {"date": dt.date.fromordinal(DAY0 + i).isoformat(), "open": o, "high": h, "low": l, "close": c, "volume": v}


def path(prices, start=0, vol=2e6):
    out = []
    for k, p in enumerate(prices):
        prev = prices[k - 1] if k else p
        out.append(bar(start + k, prev, max(p, prev) + 0.3, min(p, prev) - 0.3, p, vol))
    return out


def base_then(after):
    """250 bars rising 40 -> 90, a 40-bar base capped at 100, then `after` prices."""
    up = [40 + 50 * k / 250 for k in range(250)]
    base = [92 + 7.5 * ((k % 10) / 10) for k in range(40)]   # highs top out ~100.1
    base[15] = 99.7                                           # the level is set here
    return path(up + base + after)


class Levels(unittest.TestCase):
    def test_pfe_published_targets(self):
        # Nov 5 2026: entry 30.50, stop 29.25, TP 36.30 / 45.41, "4.62:1"
        tps = tti.fib_targets(21.56, 30.67)
        self.assertEqual(tps[:2], [36.30, 45.41])
        plan = tti.plan_trade({"entry": 30.50, "stop": 29.25, "targets": tps})
        self.assertTrue(plan["ok"])
        self.assertAlmostEqual(plan["rr"][0], 4.64, places=2)

    def test_skip_below_4_to_1(self):
        plan = tti.plan_trade({"entry": 100, "stop": 90, "targets": [130, 150, 200]})
        self.assertFalse(plan["ok"])
        self.assertIn("< 4.0", plan["reason"])

    def test_sizing_and_posture(self):
        s = {"entry": 50.0, "stop": 48.0, "targets": [60.0, 70.0, 90.0]}
        p = tti.plan_trade(s, equity=100_000, risk_multiplier=0.5)
        self.assertEqual(p["risk_dollars"], 500.0)
        self.assertEqual(p["shares"], 250)
        cash = tti.plan_trade(s, equity=100_000, risk_multiplier=0.0)
        self.assertFalse(cash["ok"])
        self.assertEqual(cash["shares"], 0)

    def test_position_cap(self):
        s = {"entry": 50.0, "stop": 49.9, "targets": [60.0, 70.0, 90.0]}
        p = tti.plan_trade(s, equity=100_000)
        self.assertEqual(p["shares"], 400)  # 20% cap, not 10,000 shares

    def test_breakeven_win_rate(self):
        self.assertEqual(tti.breakeven_win_rate(4), 20.0)


class Setups(unittest.TestCase):
    def test_brb_bounce(self):
        after = [101.5, 103, 104, 102.5, 101.0, 100.4, 102.2]   # breakout, retest ~100, bounce
        bars = base_then(after)
        s = tti.detect_brb(bars)
        self.assertEqual(s["state"], "bounce", s)
        self.assertAlmostEqual(s["level"], 100.0, delta=0.5)
        self.assertLess(s["stop"], s["retest_low"])
        self.assertGreater(s["targets"][0], s["impulse_high"])

    def test_brb_waiting_on_retest(self):
        bars = base_then([101.5, 103, 104, 102.5, 101.0, 100.4])
        s = tti.detect_brb(bars)
        self.assertEqual(s["state"], "retest", s)
        self.assertEqual(s["entry_type"], "buy-stop")

    def test_brb_failed_back_in_range(self):
        bars = base_then([101.5, 103, 101, 97.0])
        self.assertEqual(tti.detect_brb(bars)["state"], "failed")

    def test_brb_extended_without_retest(self):
        bars = base_then([102, 105, 108, 111])
        self.assertEqual(tti.detect_brb(bars)["state"], "awaiting-retest")

    def test_pre_breakout(self):
        bars = base_then([98.5])
        s = tti.detect_breakout(bars)
        self.assertEqual(s["state"], "pre-breakout", s)
        self.assertAlmostEqual(s["entry"], s["level"] + 0.01, places=2)

    def test_breakout_needs_volume(self):
        bars = base_then([101.5])
        self.assertEqual(tti.detect_breakout(bars)["state"], "breakout-no-volume")
        bars[-1]["volume"] = 5e6
        self.assertEqual(tti.detect_breakout(bars)["state"], "breakout")


class Manage(unittest.TestCase):
    def pos(self):
        return {"entry": 100.0, "stop": 95.0, "targets": [120.0, 140.0, 180.0], "qty": 300, "orig_qty": 300, "hits": 0}

    def test_stop(self):
        p = self.pos()
        f = tti.manage_shares(p, bar(0, 97, 98, 94, 95))
        self.assertEqual(f[0]["why"], "stop")
        self.assertEqual(p["qty"], 0)

    def test_gap_through_stop_fills_at_open(self):
        p = self.pos()
        f = tti.manage_shares(p, bar(0, 92, 93, 90, 91))
        self.assertEqual(f[0]["price"], 92)

    def test_tp1_moves_stop_to_breakeven(self):
        p = self.pos()
        f = tti.manage_shares(p, bar(0, 115, 121, 114, 119))
        self.assertEqual([x["why"] for x in f], ["TP1"])
        self.assertEqual(p["qty"], 200)
        self.assertEqual(p["stop"], 100.0)

    def test_all_targets(self):
        p = self.pos()
        f = tti.manage_shares(p, bar(0, 150, 185, 149, 182))
        self.assertEqual([x["why"] for x in f], ["TP1", "TP2", "TP3"])
        self.assertEqual(p["qty"], 0)

    def test_option_ladder(self):
        o = tti.option_overlay(1000, 2.50, dte=45)
        self.assertEqual(o["contracts"], 4)
        self.assertEqual([x["sell"] for x in o["ladder"]], [2, 1])
        self.assertEqual(o["ladder"][0]["at_premium"], 5.0)
        self.assertEqual(o["runner"], 1)
        acts = tti.manage_option(2.5, 5.2, 4, 4, set())
        self.assertEqual(acts, [{"sell": 2, "why": "2x premium", "level": 2.0}])
        self.assertEqual(tti.manage_option(2.5, 1.0, 2, 4, {2.0}, underlying_stopped=True)[0]["sell"], 2)


class Market(unittest.TestCase):
    def test_posture_and_scores(self):
        spy = path([300 + k * 0.5 for k in range(300)])
        strong = path([50 + k * 0.4 for k in range(300)])
        weak = path([80 - k * 0.05 for k in range(300)])
        p = tti.market_posture(spy, {"A": strong, "B": weak, "C": strong})
        self.assertTrue(p["checks"]["spy_above_200"])
        self.assertTrue(p["checks"]["breadth_50pct"])
        self.assertEqual(p["posture"], "normal")  # no credit data -> one check short
        sc = tti.flow_scores({"A": strong, "B": weak}, spy)
        self.assertGreater(sc["A"]["flow_score"], sc["B"]["flow_score"])
        rows = tti.rank_groups({"A": strong, "B": weak}, spy)
        self.assertEqual(rows[0]["symbol"], "A")
        self.assertTrue(rows[0]["leading"])

    def test_weekly(self):
        w = tti.to_weekly(path([10 + k for k in range(14)]))
        self.assertLessEqual(len(w), 3)
        self.assertEqual(w[-1]["close"], 23)

    def test_backtest_runs(self):
        bars = base_then([101.5, 103, 104, 102.5, 101.0, 100.4, 102.2] + [102 + k * 1.2 for k in range(60)])
        trades, summ = tti.backtest(bars)
        self.assertGreaterEqual(summ["trades"], 1)
        self.assertGreater(trades[0]["r"], 0)


if __name__ == "__main__":
    unittest.main()
