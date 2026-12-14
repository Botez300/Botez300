"""Trend Template 10/10 + falling-trendline flag setup (second setup beside VCP).

Added Dec 8, 2026 from the user's TrendSpider "Minervini Trend Template (D) 10/10"
chart (WYNN): ten checks including RP > 70 and price 30% above the 52-week low,
and a tight flag under a falling trendline after a breakout run.

RP: TrendSpider's "Rel.Performance (spx500, yearly)" has no published formula.
The user chose to model it as the percentile of today's stock/SPY close ratio
among its last 252 sessions (0-100).
"""
from __future__ import annotations

import math

import vcp

RP_MIN = 70.0                # RP must be above this
RP_LOOKBACK = 252            # one trading year
LOW_MULT = 1.30              # close >= 30% above the 52-week low
HIGH_MULT = 0.75             # close within 25% of the 52-week high
FLAG_MIN_BARS = 4            # flag top must be at least this many sessions back
FLAG_MAX_BARS = 40           # older tops are bases, left to VCP
TOP_LOOKBACK = 60            # flag top = highest high of this many sessions
MIN_TOUCH_GAP = 3            # second trendline touch at least this many bars after the top
MAX_FLAG_DEPTH_PCT = 15.0    # top-to-flag-low pullback
MIN_POLE_PCT = 15.0          # advance into the top, from the low of the POLE_BARS before it
POLE_BARS = 40


def ceil_cent(x: float) -> float:
    return math.ceil(round(x, 4) * 100 - 1e-6) / 100


def relative_performance(bars, spy_bars, n=RP_LOOKBACK):
    """Percentile (0-100) of today's stock/SPY ratio within its last n sessions."""
    spy = {b["date"]: b["close"] for b in spy_bars}
    ratios = [b["close"] / spy[b["date"]] for b in bars if b["date"] in spy and spy[b["date"]]]
    if len(ratios) < n:
        return None
    win = ratios[-n:]
    cur = win[-1]
    below = sum(1 for r in win[:-1] if r < cur)
    return round(below / (n - 1) * 100, 1)


def trend_template_10(bars, spy_bars):
    closes = [b["close"] for b in bars]
    if len(closes) < 220:
        return {"ok": False, "incomplete": True, "checks": {}}
    c = closes[-1]
    s50, s150, s200 = vcp.sma(closes, 50), vcp.sma(closes, 150), vcp.sma(closes, 200)
    s200_prev = sum(closes[-220:-20]) / 200
    year = bars[-252:]
    hi52 = max(b["high"] for b in year)
    lo52 = min(b["low"] for b in year)
    rp = relative_performance(bars, spy_bars)
    checks = {
        "rp_above_70": rp is not None and rp > RP_MIN,
        "above_50": c > s50,
        "above_150": c > s150,
        "above_200": c > s200,
        "50_above_150": s50 > s150,
        "50_above_200": s50 > s200,
        "150_above_200": s150 > s200,
        "30pct_above_low": c >= LOW_MULT * lo52,
        "within_25pct_of_high": c >= HIGH_MULT * hi52,
        "200_rising": s200 > s200_prev,
    }
    return {"ok": all(checks.values()), "checks": checks, "rp": rp,
            "sma50": s50, "hi52": hi52, "lo52": lo52,
            "pct_from_high": round((c / hi52 - 1) * 100, 1),
            "pct_from_low": round((c / lo52 - 1) * 100, 1)}


def find_flag(bars):
    """Falling resistance line from the flag top across later highs.

    The line runs from the flag top through the later high that keeps every bar
    between the top and yesterday under the line (today may break it). Pivot is
    the higher of the line's value for the NEXT session and today's high: a GTC
    buy-stop placed tonight then needs both a trendline break and a move above
    today's range, and never sits below the current price (a line falling
    faster than price would otherwise fill at the open with no breakout).
    """
    n = len(bars)
    if n < TOP_LOOKBACK + 5:
        return {"valid": False, "why": "too few bars"}
    lo_i = n - TOP_LOOKBACK
    hi_i = n - FLAG_MIN_BARS            # top at least FLAG_MIN_BARS back
    a = max(range(lo_i, hi_i + 1), key=lambda i: bars[i]["high"])
    # a higher high after the window start but too recent to be a top: no flag yet
    if max(b["high"] for b in bars[a + 1:]) > bars[a]["high"]:
        return {"valid": False, "why": "new high in the last sessions"}
    flag_len = n - 1 - a
    if flag_len > FLAG_MAX_BARS:
        return {"valid": False, "why": f"top {flag_len} sessions back (> {FLAG_MAX_BARS}): base, not a flag"}
    ha = bars[a]["high"]
    cand = range(a + 1, n - 1)           # exclude today
    j = max(cand, key=lambda k: (bars[k]["high"] - ha) / (k - a))
    m = (bars[j]["high"] - ha) / (j - a)
    res = {"flag_top_date": bars[a]["date"], "flag_top": round(ha, 2), "flag_len": flag_len,
           "touch_date": bars[j]["date"], "slope_per_day": round(m, 4)}
    if m >= 0:
        res.update(valid=False, why="trendline not falling")
        return res
    if j - a < MIN_TOUCH_GAP:
        res.update(valid=False, why="no second trendline touch")
        return res
    line_today = ha + m * (n - 1 - a)
    line_next = ha + m * (n - a)
    flag_low = min(b["low"] for b in bars[a + 1:])
    depth = (ha - flag_low) / ha * 100
    pole_lo = min(b["low"] for b in bars[max(0, a - POLE_BARS):a + 1])
    pole = (ha / pole_lo - 1) * 100
    pivot = ceil_cent(max(line_next, bars[-1]["high"]))
    stop = vcp.floor_cent(flag_low - 0.01)
    flags = []
    if depth > MAX_FLAG_DEPTH_PCT:
        flags.append(f"flag {depth:.1f}% deep (> {MAX_FLAG_DEPTH_PCT}%)")
    if pole < MIN_POLE_PCT:
        flags.append(f"pole only {pole:.1f}% (< {MIN_POLE_PCT}%)")
    vols = [b["volume"] for b in bars]
    dry = (sum(vols[-10:]) / 10) / (sum(vols[-50:]) / 50) if len(vols) >= 50 else None
    risk = (pivot - stop) / pivot * 100
    if risk > vcp.MAX_RISK_PCT:
        flags.append(f"risk {risk:.2f}% > {vcp.MAX_RISK_PCT}%")
    res.update({
        "valid": depth <= MAX_FLAG_DEPTH_PCT and pole >= MIN_POLE_PCT and risk <= vcp.MAX_RISK_PCT,
        "line_today": round(line_today, 2),
        "pivot": pivot,
        "stop": stop,
        "risk_pct": round(risk, 2),
        "last_depth": round(depth, 1),
        "pole_pct": round(pole, 1),
        "vol_dryup_ratio": None if dry is None else round(dry, 2),
        "flags": flags,
    })
    return res


def flag_state(bars, fl, tt):
    c = bars[-1]["close"]
    if not tt.get("ok"):
        return "damaged"
    if not fl.get("valid"):
        return "no-setup"
    if c < fl["stop"]:
        return "damaged"
    if c > fl["line_today"]:
        vols = [b["volume"] for b in bars]
        avg50 = sum(vols[-51:-1]) / 50
        return "breakout" if bars[-1]["volume"] >= 1.5 * avg50 else "above-line-low-volume"
    if c >= fl["pivot"] * 0.95:
        return "pre-breakout"
    return "in-flag"


def evaluate(symbol, bars, spy_bars, earnings_ymd=None, today_ymd=None):
    tt = trend_template_10(bars, spy_bars)
    fl = find_flag(bars)
    state = flag_state(bars, fl, tt)
    out = {"symbol": symbol, "pattern": "flag", "close": bars[-1]["close"], "state": state,
           "trend_ok": tt.get("ok"), "failed": [k for k, v in tt.get("checks", {}).items() if not v],
           "rp": tt.get("rp"),
           "sma50": None if tt.get("sma50") is None else round(tt["sma50"], 2)}
    out.update(fl)
    out["flags"] = list(fl.get("flags", []))
    if out.get("pivot"):
        out["dist_to_pivot_pct"] = round((out["pivot"] / out["close"] - 1) * 100, 2)
    days = vcp.earnings_days(earnings_ymd, today_ymd)
    if days is not None:
        out["earnings_in_days"] = days
        if 0 <= days <= vcp.EARNINGS_BLACKOUT_DAYS:
            out["flags"].append(f"earnings in {days} days")
    out["actionable"] = (
        state == "pre-breakout"
        and out.get("valid", False)
        and out.get("vol_dryup_ratio") is not None
        and out["vol_dryup_ratio"] < vcp.MAX_DRYUP_RATIO
        and not (days is not None and 0 <= days <= vcp.EARNINGS_BLACKOUT_DAYS)
    )
    return out
