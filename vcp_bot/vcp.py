"""Minervini VCP setup detection, sector leadership ranking, exits and sizing.

Pure functions over daily bars. A bar is a dict with float keys
open, high, low, close, volume and a "date" string (YYYY-MM-DD), oldest first.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, asdict

MAX_RISK_PCT = 8.0          # widest stop allowed for a new entry, % below pivot
CASH_FLOOR = 500.0          # never leave less cash than this
ORDER_FEE_PAD = 1.0025      # cushion on the limit price when sizing
LIMIT_CHASE_PCT = 2.0       # buy limit = stop trigger * (1 + this %)
BREAKEVEN_R = 2.0           # move stop to entry once close >= entry + 2R
TRAIL_SMA = 50              # then trail under this SMA
TRAIL_BUFFER_PCT = 1.0      # stop sits this % under the SMA
MIN_BASE_BARS = 15          # base must be at least 3 weeks old
MAX_DRYUP_RATIO = 1.0       # 10-day avg volume / 50-day avg volume must be below this
EARNINGS_BLACKOUT_DAYS = 14 # no new entry with earnings this close
MAX_PIVOT_BELOW_BASE_HIGH_PCT = 5.0  # pivot must sit within this % of the base's starting high

SECTOR_ETF = {
    "Technology": "XLK",
    "Healthcare": "XLV",
    "Financial Services": "XLF",
    "Consumer Cyclical": "XLY",
    "Consumer Defensive": "XLP",
    "Industrials": "XLI",
    "Energy": "XLE",
    "Utilities": "XLU",
    "Basic Materials": "XLB",
    "Real Estate": "XLRE",
    "Communication Services": "XLC",
}


def floor_cent(x: float) -> float:
    return math.floor(round(x, 4) * 100 + 1e-6) / 100


def sma(vals, n):
    if len(vals) < n:
        return None
    return sum(vals[-n:]) / n


def pct_return(closes, n):
    if len(closes) <= n:
        return None
    return (closes[-1] / closes[-1 - n] - 1) * 100


# ---------------------------------------------------------------- trend template
def trend_template(bars, spy_bars):
    closes = [b["close"] for b in bars]
    if len(closes) < 220:
        return {"ok": False, "incomplete": True, "checks": {}}
    c = closes[-1]
    s50, s150, s200 = sma(closes, 50), sma(closes, 150), sma(closes, 200)
    s200_prev = sum(closes[-220:-20]) / 200
    year = bars[-252:]
    hi52 = max(b["high"] for b in year)
    lo52 = min(b["low"] for b in year)
    spy_c = [b["close"] for b in spy_bars]
    rs6 = pct_return(closes, 126)
    spy6 = pct_return(spy_c, 126)
    checks = {
        "above_150_200": c > s150 and c > s200,
        "150_above_200": s150 > s200,
        "200_rising": s200 > s200_prev,
        "50_above_150_200": s50 > s150 and s50 > s200,
        "above_50": c > s50,
        "25pct_above_low": c >= 1.25 * lo52,
        "within_25pct_of_high": c >= 0.75 * hi52,
        "rs_beats_spy_6m": rs6 is not None and spy6 is not None and rs6 > spy6,
    }
    return {
        "ok": all(checks.values()),
        "checks": checks,
        "sma50": s50, "sma150": s150, "sma200": s200,
        "hi52": hi52, "lo52": lo52,
        "rs_gap_6m": None if rs6 is None or spy6 is None else rs6 - spy6,
    }


# ---------------------------------------------------------------- contractions
def zigzag(bars, start, threshold_pct):
    """Swing points from bars[start:], alternating 'H'/'L', starting with a high at start.

    A swing low is confirmed once price rallies threshold_pct off it, a swing
    high once price drops threshold_pct off it. The last, unconfirmed extreme
    is not included.
    """
    th = threshold_pct / 100
    pts = [["H", start, bars[start]["high"]]]
    ext_i, ext_p = None, None          # tracked extreme since last pivot
    for i in range(start + 1, len(bars)):
        hi, lo = bars[i]["high"], bars[i]["low"]
        if pts[-1][0] == "H":
            if ext_i is None and hi >= pts[-1][2]:
                pts[-1] = ["H", i, hi]   # still rising: move the high
                continue
            if hi > pts[-1][2]:
                pts[-1] = ["H", i, hi]
                ext_i, ext_p = None, None
                continue
            if ext_i is None or lo < ext_p:
                ext_i, ext_p = i, lo
            if hi >= ext_p * (1 + th) and ext_i < i:
                pts.append(["L", ext_i, ext_p])
                seg = range(ext_i + 1, i + 1)
                j = max(seg, key=lambda k: bars[k]["high"])
                ext_i, ext_p = j, bars[j]["high"]
        else:
            if lo < pts[-1][2]:
                pts[-1] = ["L", i, lo]
                ext_i, ext_p = None, None
                continue
            if ext_i is None or hi > ext_p:
                ext_i, ext_p = i, hi
            if lo <= ext_p * (1 - th) and ext_i < i:
                pts.append(["H", ext_i, ext_p])
                seg = range(ext_i + 1, i + 1)
                j = min(seg, key=lambda k: bars[k]["low"])
                ext_i, ext_p = j, bars[j]["low"]
    return [tuple(p) for p in pts]


def find_vcp(bars, lookback=120, threshold_pct=3.0):
    """Return the base, its contractions, pivot and stop."""
    n = len(bars)
    lb = bars[-lookback:]
    off = n - len(lb)
    # base starts at the highest high of the lookback, not in the last 5 bars
    search = lb[:-5] if len(lb) > 10 else lb
    base_rel = max(range(len(search)), key=lambda i: search[i]["high"])
    base_i = off + base_rel
    pts = zigzag(bars, base_i, threshold_pct)
    legs = []
    for a, b in zip(pts, pts[1:]):
        if a[0] == "H" and b[0] == "L":
            legs.append({"high_i": a[1], "high": a[2], "low_i": b[1], "low": b[2],
                         "depth_pct": (a[2] - b[2]) / a[2] * 100})
    # the leg still forming after the last swing high
    last_h = max((p for p in pts if p[0] == "H"), key=lambda p: p[1])
    if not legs or legs[-1]["high_i"] != last_h[1]:
        tail = bars[last_h[1] + 1:]
        if tail:
            lo_rel = min(range(len(tail)), key=lambda i: tail[i]["low"])
            lo = tail[lo_rel]["low"]
            depth = (last_h[2] - lo) / last_h[2] * 100
            if depth >= 1.0:
                legs.append({"high_i": last_h[1], "high": last_h[2],
                             "low_i": last_h[1] + 1 + lo_rel, "low": lo,
                             "depth_pct": depth, "forming": True})
    depths = [round(l["depth_pct"], 1) for l in legs]
    # longest tail of contracting legs (each <= 80% of prior)
    k = len(legs) - 1
    while k > 0 and legs[k]["depth_pct"] <= legs[k - 1]["depth_pct"] * 0.8:
        k -= 1
    contracting = legs[k:]
    res = {"base_start": bars[base_i]["date"], "base_len": n - base_i,
           "depths": depths, "contractions": [round(l["depth_pct"], 1) for l in contracting]}
    if len(contracting) < 2:
        res["valid"] = False
        res["why"] = "fewer than 2 contracting pullbacks"
        return res
    last = contracting[-1]
    # pivot = high of the last contraction; stop just under its low
    stop = floor_cent(last["low"] - 0.01)
    first = contracting[0]["depth_pct"]
    flags = []
    if first > 40:
        flags.append("first leg deeper than 40% (damaged)")
    if last["depth_pct"] > 15:
        flags.append("last contraction wide and loose (>15%)")
    vols = [b["volume"] for b in bars]
    dry = (sum(vols[-10:]) / 10) / (sum(vols[-50:]) / 50) if len(vols) >= 50 else None
    base_len = len(bars) - base_i
    base_high = bars[base_i]["high"]
    below = (base_high - last["high"]) / base_high * 100
    overhead_ok = below <= MAX_PIVOT_BELOW_BASE_HIGH_PCT
    if not overhead_ok:
        flags.append(f"pivot {below:.1f}% under base high {base_high:.2f} (overhead supply)")
    if base_len < MIN_BASE_BARS:
        flags.append(f"base only {base_len} sessions (< {MIN_BASE_BARS})")
    res.update({
        "valid": first <= 40 and last["depth_pct"] <= 15 and base_len >= MIN_BASE_BARS and overhead_ok,
        "base_high": round(base_high, 2),
        "pivot": round(last["high"], 2),
        "stop": stop,
        "risk_pct": round((last["high"] - stop) / last["high"] * 100, 2),
        "last_depth": round(last["depth_pct"], 1),
        "vol_dryup_ratio": None if dry is None else round(dry, 2),
        "flags": flags,
    })
    if res["risk_pct"] > MAX_RISK_PCT:
        res["flags"].append(f"risk {res['risk_pct']}% > {MAX_RISK_PCT}%")
        res["valid"] = False
    return res


def setup_state(bars, vcp, tt):
    c = bars[-1]["close"]
    if not tt.get("ok"):
        return "damaged"
    if not vcp.get("valid"):
        return "no-setup"
    pivot, stop = vcp["pivot"], vcp["stop"]
    if c < stop:
        return "damaged"
    vols = [b["volume"] for b in bars]
    avg50 = sum(vols[-51:-1]) / 50
    if c > pivot * 1.05:
        return "extended"
    if c > pivot:
        return "breakout" if bars[-1]["volume"] >= 1.5 * avg50 else "above-pivot-low-volume"
    if c >= pivot * 0.95:
        return "pre-breakout"
    return "in-base"


def earnings_days(earnings_ymd, today_ymd):
    """Calendar days from today (YYYY-MM-DD) to an earnings date (YYYYMMDD), or None."""
    if not earnings_ymd or not today_ymd:
        return None
    from datetime import date
    e = date(int(str(earnings_ymd)[:4]), int(str(earnings_ymd)[4:6]), int(str(earnings_ymd)[6:8]))
    t = date(int(today_ymd[:4]), int(today_ymd[5:7]), int(today_ymd[8:10]))
    return (e - t).days


def evaluate(symbol, bars, spy_bars, earnings_ymd=None, today_ymd=None):
    tt = trend_template(bars, spy_bars)
    vcp = find_vcp(bars) if len(bars) >= 60 else {"valid": False, "why": "too few bars"}
    state = setup_state(bars, vcp, tt)
    out = {"symbol": symbol, "pattern": "vcp", "close": bars[-1]["close"], "state": state,
           "trend_ok": tt.get("ok"), "failed": [k for k, v in tt.get("checks", {}).items() if not v],
           "rs_gap_6m": None if tt.get("rs_gap_6m") is None else round(tt["rs_gap_6m"], 1),
           "sma50": None if tt.get("sma50") is None else round(tt["sma50"], 2)}
    out.update({k: v for k, v in vcp.items()})
    if out.get("pivot"):
        out["dist_to_pivot_pct"] = round((out["pivot"] / out["close"] - 1) * 100, 2)
    days = earnings_days(earnings_ymd, today_ymd)
    if days is not None:
        out["earnings_in_days"] = days
        if 0 <= days <= EARNINGS_BLACKOUT_DAYS:
            out.setdefault("flags", []).append(f"earnings in {days} days")
    out["actionable"] = (
        state == "pre-breakout"
        and out.get("valid", False)
        and out.get("vol_dryup_ratio") is not None
        and out["vol_dryup_ratio"] < MAX_DRYUP_RATIO
        and not (out.get("earnings_in_days") is not None and 0 <= out["earnings_in_days"] <= EARNINGS_BLACKOUT_DAYS)
    )
    return out


def entry_order(ev):
    """Buy stop-limit at pivot + 0.01; limit LIMIT_CHASE_PCT above the trigger."""
    trig = round(ev["pivot"] + 0.01, 2)
    limit = floor_cent(trig * (1 + LIMIT_CHASE_PCT / 100))
    stop = ev["stop"]
    return {"stop_price": trig, "limit_price": limit, "protective_stop": stop,
            "risk_pct_from_trigger": round((trig - stop) / trig * 100, 2)}


def market_ok(spy_bars):
    """Minervini-style market gate: no new buys while SPY closes under its 50-day SMA."""
    c = [b["close"] for b in spy_bars]
    s50 = sma(c, 50)
    return {"ok": s50 is not None and c[-1] > s50, "spy": c[-1],
            "sma50": None if s50 is None else round(s50, 2),
            "sma200": None if sma(c, 200) is None else round(sma(c, 200), 2)}


# ---------------------------------------------------------------- sectors
def rank_sectors(etf_bars, spy_bars, breadth=None):
    """Rank sector ETFs by 1/3/6-month return vs SPY plus Stage-2 breadth.

    etf_bars: {sector_label: bars}. breadth: {sector_label: count passing the
    trend-template scan}. Lower total rank = stronger leadership.
    """
    spy = [b["close"] for b in spy_bars]
    rows = []
    for sec, bars in etf_bars.items():
        c = [b["close"] for b in bars]
        row = {"sector": sec, "etf": SECTOR_ETF.get(sec)}
        for name, n in (("rs1m", 21), ("rs3m", 63), ("rs6m", 126)):
            a, s = pct_return(c, n), pct_return(spy, n)
            row[name] = None if a is None or s is None else round(a - s, 2)
        s50 = sma(c, 50)
        row["above_50"] = s50 is not None and c[-1] > s50
        row["breadth"] = (breadth or {}).get(sec, 0)
        rows.append(row)
    keys = ["rs1m", "rs3m", "rs6m", "breadth"]
    weights = {"rs1m": 1, "rs3m": 2, "rs6m": 1, "breadth": 1}
    for k in keys:
        order = sorted(rows, key=lambda r: -(r[k] if r[k] is not None else -1e9))
        for i, r in enumerate(order):
            r["_r_" + k] = i + 1
    for r in rows:
        r["score"] = sum(weights[k] * r["_r_" + k] for k in keys)
        for k in keys:
            del r["_r_" + k]
    rows.sort(key=lambda r: r["score"])
    for i, r in enumerate(rows):
        r["rank"] = i + 1
    return rows


# ---------------------------------------------------------------- exits
def vcp_trail_stop(bars, entry, initial_stop, current_stop):
    """Stop for an open VCP position: initial -> breakeven at +2R -> under the 50-day SMA.

    Never returns less than current_stop.
    """
    closes = [b["close"] for b in bars]
    c = closes[-1]
    r = entry - initial_stop
    target = initial_stop
    stage = "initial"
    if r > 0 and max(closes) >= entry + BREAKEVEN_R * r:
        stage = "breakeven"
        target = max(target, floor_cent(entry))
        s = sma(closes, TRAIL_SMA)
        if s is not None:
            trail = floor_cent(s * (1 - TRAIL_BUFFER_PCT / 100))
            if trail > target:
                stage, target = "sma50", trail
    new = max(current_stop, target)
    return {"stop": round(new, 2), "stage": stage,
            "raise": round(new - current_stop, 2) >= 0.01,
            "close_below_stop": c < new}


# ---------------------------------------------------------------- sizing
def size_buy(cash, pending_cost, free_slots, limit_price):
    """Whole shares from cash above the floor, split evenly across free slots."""
    if free_slots <= 0:
        return 0
    spare = cash - CASH_FLOOR - pending_cost
    if spare <= 0:
        return 0
    per_slot = spare / free_slots
    return int(per_slot // (limit_price * ORDER_FEE_PAD))
