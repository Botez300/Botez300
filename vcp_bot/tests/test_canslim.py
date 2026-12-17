import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import canslim

GOOD = {"q_eps": 0.40, "a_eps": 0.30, "q_sales": 0.25, "roe": 0.20, "float": 2e8, "inst": 0.6}


class T(unittest.TestCase):
    def test_ratio_scale_parsing(self):
        f = canslim.from_columns({"EPS Q growth": "0.6965", "EPS annual growth": "-0.028715",
                                  "Inst owned": "", "Return on equity": "0.15", "Float": "9.78e+07"})
        self.assertAlmostEqual(f["q_eps"], 0.6965)
        self.assertAlmostEqual(f["a_eps"], -0.028715)
        self.assertIsNone(f["inst"])
        self.assertAlmostEqual(f["roe"], 0.15)
        self.assertIsNone(f["q_sales"])

    def test_good_passes(self):
        r = canslim.evaluate(GOOD, close=95, hi52=100, rs_ok=True)
        self.assertTrue(r["canslim_ok"], r)
        self.assertEqual(r["eps_q_pct"], 40.0)

    def test_negative_growth_fails_c_a(self):
        r = canslim.evaluate(dict(GOOD, q_eps=-0.28, a_eps=-0.50), close=95, hi52=100, rs_ok=True)
        self.assertEqual(r["canslim_failed"], ["C", "A"])

    def test_percent_scale_value_is_not_misread(self):
        # 0.24 (24%) must fail; the threshold is a ratio, not 25
        r = canslim.evaluate(dict(GOOD, q_eps=0.24), close=95, hi52=100, rs_ok=True)
        self.assertIn("C", r["canslim_failed"])

    def test_missing_fundamentals_fail(self):
        r = canslim.evaluate({}, close=95, hi52=100, rs_ok=True)
        self.assertIn("C", r["canslim_failed"])
        self.assertIn("A", r["canslim_failed"])

    def test_unknown_inst_is_flag_not_fail(self):
        r = canslim.evaluate(dict(GOOD, inst=None), close=95, hi52=100, rs_ok=True)
        self.assertTrue(r["canslim_ok"])
        self.assertIn("institutional ownership unknown", r["canslim_flags"])

    def test_n_far_from_high(self):
        r = canslim.evaluate(GOOD, close=80, hi52=100, rs_ok=True)
        self.assertEqual(r["canslim_failed"], ["N"])

    def test_l_needs_rs(self):
        r = canslim.evaluate(GOOD, close=95, hi52=100, rs_ok=False)
        self.assertEqual(r["canslim_failed"], ["L"])

    def test_m_left_to_market_gate(self):
        self.assertTrue(canslim.evaluate(GOOD, 95, 100, rs_ok=True)["canslim_ok"])
        self.assertIn("M", canslim.evaluate(GOOD, 95, 100, rs_ok=True, market_ok=False)["canslim_failed"])


if __name__ == "__main__":
    unittest.main()
