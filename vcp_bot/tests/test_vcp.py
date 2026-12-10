import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import vcp
import flag


def bar(d, o, h, l, c, v=1e6):
    return {"date": f"d{d:04d}", "open": o, "high": h, "low": l, "close": c, "volume": v}


def uptrend(n=240, start=50.0, step=0.25):
    out, p = [], start
    for i in range(n):
        out.append(bar(i, p, p + 0.5, p - 0.5, p + 0.2))
        p += step
    return out


def vcp_series():
    bars = uptrend()
    top = bars[-1]["close"]
    i = len(bars)
    # three contractions: ~20%, ~10%, ~4% with drying volume
    path = []
    for depth, vol in ((0.20, 1.2e6), (0.10, 0.8e6), (0.04, 0.4e6)):
        lo = top * (1 - depth)
        path += [(top - (top - lo) * k / 6, vol) for k in range(1, 7)]
        path += [(lo + (top * 0.995 - lo) * k / 6, vol) for k in range(1, 7)]
    for p, v in path:
        bars.append(bar(i, p, p * 1.003, p * 0.997, p, v)); i += 1
    return bars


class T(unittest.TestCase):
    def test_trend_template_uptrend(self):
        b = uptrend(300)
        spy = uptrend(300, 100, 0.05)
        self.assertTrue(vcp.trend_template(b, spy)["ok"])

    def test_vcp_found(self):
        b = vcp_series()
        r = vcp.find_vcp(b)
        self.assertGreaterEqual(len(r["contractions"]), 2, r)
        self.assertTrue(r["contractions"][-1] < r["contractions"][0])
        self.assertLess(r["stop"], r["pivot"])

    def test_trail_never_lowers(self):
        b = uptrend(80)
        r = vcp.vcp_trail_stop(b, entry=60, initial_stop=56, current_stop=58)
        self.assertGreaterEqual(r["stop"], 58)

    def test_trail_breakeven_then_sma(self):
        b = uptrend(80)            # close ~70, way above entry + 2R
        r = vcp.vcp_trail_stop(b, entry=55, initial_stop=52, current_stop=52)
        self.assertEqual(r["stage"], "sma50")
        self.assertGreater(r["stop"], 55)

    def test_no_breakeven_before_2r(self):
        b = uptrend(80)
        last = b[-1]["close"]
        r = vcp.vcp_trail_stop(b, entry=last - 1, initial_stop=last - 10, current_stop=last - 10)
        self.assertEqual(r["stage"], "initial")

    def test_size_respects_floor(self):
        self.assertEqual(vcp.size_buy(769.26, 0, 1, 100), 2)
        self.assertEqual(vcp.size_buy(450, 0, 1, 10), 0)
        self.assertEqual(vcp.size_buy(769.26, 0, 0, 10), 0)

    def test_floor_cent(self):
        self.assertEqual(vcp.floor_cent(96.46 - 0.01), 96.45)


def flag_series():
    """Uptrend, a ~20% pole, then a ~7% drift lower under falling highs on light volume."""
    bars = uptrend(260)
    i, p = len(bars), bars[-1]["close"]
    for k in range(15):                       # pole
        p *= 1.0125
        bars.append(bar(i, p, p * 1.004, p * 0.996, p, 1.5e6)); i += 1
    top = p
    for k in range(10):                       # flag: lower highs, lower lows
        p = top * (1 - 0.007 * (k + 1))
        bars.append(bar(i, p, p * 1.003, p * 0.995, p, 0.5e6)); i += 1
    return bars


class TFlag(unittest.TestCase):
    def test_rp_leader_and_laggard(self):
        spy = uptrend(300, 100, 0.05)
        self.assertGreater(flag.relative_performance(uptrend(300), spy), 95)
        lag = uptrend(300, 100, 0.01)
        self.assertLess(flag.relative_performance(lag, spy), 5)

    def test_template_10(self):
        spy = uptrend(300, 100, 0.05)
        r = flag.trend_template_10(uptrend(300), spy)
        self.assertTrue(r["ok"], r)
        self.assertEqual(len(r["checks"]), 10)

    def test_flag_found(self):
        b = flag_series()
        r = flag.find_flag(b)
        self.assertTrue(r["valid"], r)
        self.assertLess(r["slope_per_day"], 0)
        self.assertLess(r["stop"], b[-1]["close"])
        self.assertGreater(r["pivot"], b[-1]["close"])
        self.assertGreaterEqual(r["pivot"], b[-1]["high"])  # never below today's range

    def test_flag_evaluate_actionable(self):
        b = flag_series()
        spy = [dict(x, close=100 + 0.01 * k) for k, x in enumerate(b)]
        ev = flag.evaluate("X", b, spy)
        self.assertEqual(ev["state"], "pre-breakout", ev)
        self.assertTrue(ev["actionable"], ev)
        o = vcp.entry_order(ev)
        self.assertLess(o["protective_stop"], o["stop_price"])

    def test_no_flag_on_fresh_high(self):
        r = flag.find_flag(uptrend(300))
        self.assertFalse(r["valid"])


class TestRun(unittest.TestCase):
    def test_intraday_rollup(self):
        import json, tempfile, run
        def b(t, o, h, l, c, v):
            return {"begins_at": t, "open_price": str(o), "high_price": str(h), "low_price": str(l),
                    "close_price": str(c), "volume": v}
        daily = {"data": {"results": [{"symbol": "X", "interval": "day",
                 "bars": [b("2026-12-04T00:00:00Z", 1, 2, 0.5, 1.5, 10)]}]}}
        intra = {"data": {"results": [{"symbol": "X", "interval": "30minute", "bars": [
                 b("2026-12-07T14:30:00Z", 1.5, 1.8, 1.4, 1.7, 5),
                 b("2026-12-07T15:00:00Z", 1.7, 2.2, 1.6, 2.1, 7)]}]}}
        d = tempfile.mkdtemp()
        p1, p2 = os.path.join(d, "a.json"), os.path.join(d, "b.json")
        json.dump(daily, open(p1, "w")); json.dump(intra, open(p2, "w"))
        bars = run.load_bars([p1, p2])["X"]
        self.assertEqual(len(bars), 2)
        self.assertEqual(bars[-1], {"t": "2026-12-07", "date": "2026-12-07", "open": 1.5,
                                    "high": 2.2, "low": 1.4, "close": 2.1, "volume": 12})


if __name__ == "__main__":
    unittest.main()
