"""The Flow System, rebuilt from The Trading Initiative's public writing.

Pure functions over bars. A bar is a dict with float keys open, high, low,
close, volume and a "date" string (YYYY-MM-DD), oldest first. Works on daily
or weekly bars (see to_weekly); Hamilton uses both (the XOM BRB was weekly).

Pipeline (his "five questions"):
  1. market_posture   What kind of market are we in?        (trend, breadth, credit)
  2. rank_groups      Where is the money flowing?           (sector / industry RS)
  3. flow_scores      Which stocks lead inside those areas? (0-100 Flow Score proxy)
  4. detect_brb / detect_breakout + plan_trade              (actionable setup, 4:1 or skip)
  5. option_overlay   Can options add convexity?            (premium = max risk, sell half at a double)

See STRATEGY.md for the sources behind every rule and what is inferred.
"""
from __future__ import annotations

import math

# ---------------------------------------------------------------- parameters
MIN_RR = 4.0                      # "I only target 4:1 setups, or greater" (reward to TP1)
FIB_EXTENSIONS = (1.618, 2.618, 4.236)   # TP1, TP2, TP3; 1.618/2.618 reproduce his PFE targets
RISK_PCT = 1.0                    # % of equity lost if the stop is hit, before posture scaling
MAX_POSITION_PCT = 20.0           # cap on a single share position, % of equity
MIN_PRICE = 5.0
MIN_DOLLAR_VOLUME = 20e6          # 50-bar average close*volume ("enough liquidity")
MIN_FLOW_SCORE = 80.0             # "the edge is at the top of the list" (top 2 deciles)
TOP_PER_INDUSTRY = 3              # "I focus on the top 3 stocks within each industry"
LEVEL_LOOKBACK = 120              # bars that define the resistance level
LEVEL_MIN_AGE = 10                # the level must be at least this many bars older than the breakout
BREAKOUT_MAX_AGE = 20             # a BRB breakout must be this recent
RETEST_TOL_ATR = 0.5              # a retest touches level + this * ATR
FAIL_ATR = 0.5                    # a close below level - this * ATR means back in the range: dead
STOP_BUFFER_ATR = 0.25            # stop sits this far under the structure low
STOP_LOOKBACK = 5                 # bars for the breakout structure stop
VOL_SURGE = 1.5                   # breakout-day volume / 50-bar average
NEAR_LEVEL_PCT = 3.0              # pre-breakout: close within this % under the level

# option overlay ("I sell doubles every single time")
OPT_LADDER = ((2.0, 0.50), (3.0, 0.25))   # (premium multiple, fraction of ORIGINAL contracts)
OPT_MIN_DTE, OPT_MAX_DTE = 30, 90
OPT_EXIT_DTE = 7                  # close whatever is left this close to expiry

POSTURES = (  # (min checks passed of 5, name, risk multiplier)
    (5, "risk-on", 1.0),
    (4, "normal", 0.75),
    (3, "selective", 0.5),
    (2, "defensive", 0.25),
    (0, "cash", 0.0),
)

SECTOR_ETFS = {
    "Technology": "XLK", "Financials": "XLF", "Health Care": "XLV",
    "Consumer Discretionary": "XLY", "Communication Services": "XLC",
    "Industrials": "XLI", "Consumer Staples": "XLP", "Energy": "XLE",
    "Utilities": "XLU", "Real Estate": "XLRE", "Materials": "XLB",
}
# From Hamilton's own sector -> industry tear sheet (X, Nov 29 2026)
INDUSTRY_ETFS = {
    "XLK": {"Semiconductors": "SMH", "Software": "IGV", "Cybersecurity": "CIBR"},
    "XLF": {"Regional Banks": "KRE", "Banks": "KBE", "Insurance": "KIE"},
    "XLV": {"Biotech": "XBI", "Medical Devices": "IHI", "Pharma": "XPH"},
    "XLY": {"Homebuilders": "ITB", "Retail": "XRT", "Leisure & Entertainment": "PEJ"},
    "XLC": {"Internet": "FDN", "Social Media": "SOCL", "Telecom": "IYZ"},
    "XLI": {"Aerospace & Defense": "ITA", "Transports": "IYT", "Airlines": "JETS"},
    "XLP": {"Food & Beverage": "PBJ", "Agribusiness": "MOO", "Global Staples": "KXI"},
    "XLE": {"Oil & Gas E&P": "XOP", "Oil Services": "OIH", "Midstream MLPs": "AMLP"},
    "XLU": {"Clean Energy": "ICLN", "Water": "PHO", "Nuclear": "NLR"},
    "XLRE": {"Data Centers & Towers": "SRVR", "Mortgage REITs": "REM", "Residential REITs": "REZ"},
    "XLB": {"Gold Miners": "GDX", "Metals & Mining": "XME", "Copper Miners": "COPX"},
}


# ---------------------------------------------------------------- helpers
def r2(x):
    return None if x is None else round(x, 2)


def sma(vals, n, end=None):
    end = len(vals) if end is None else end
    if end < n:
        return None
    return sum(vals[end - n:end]) / n


def pct_return(closes, n):
    if len(closes) <= n or closes[-1 - n] <= 0:
        return None
    return (closes[-1] / closes[-1 - n] - 1) * 100


def atr(bars, n=14, end=None):
    end = len(bars) if end is None else end
    if end < n + 1:
        return None
    trs = []
    for i in range(end - n, end):
        h, l, pc = bars[i]["high"], bars[i]["low"], bars[i - 1]["close"]
        trs.append(max(h - l, abs(h - pc), abs(l - pc)))
    return sum(trs) / n


def align(a, b):
    """Return (a_closes, b_closes) over the dates both series share, oldest first."""
    bm = {x["date"]: x["close"] for x in b}
    pairs = [(x["close"], bm[x["date"]]) for x in a if x["date"] in bm]
    return [p[0] for p in pairs], [p[1] for p in pairs]


def rel_return(stock, bench, n):
    """Stock return minus benchmark return over n shared bars, in % points."""
    s, b = align(stock, bench)
    rs, rb = pct_return(s, n), pct_return(b, n)
    return None if rs is None or rb is None else rs - rb


def weighted_rs(stock, bench, short=21, mid=63, long=126):
    """Relative strength across three timeframes; the middle one counts double."""
    parts = [(rel_return(stock, bench, short), 1), (rel_return(stock, bench, mid), 2),
             (rel_return(stock, bench, long), 1)]
    parts = [(v, w) for v, w in parts if v is not None]
    if not parts:
        return None
    return sum(v * w for v, w in parts) / sum(w for _, w in parts)


def rs_line_rising(stock, bench, n=20):
    """True when the stock/bench ratio sits above its own n-bar average."""
    s, b = align(stock, bench)
    if len(s) < n:
        return None
    ratio = [x / y for x, y in zip(s, b) if y]
    return ratio[-1] > sum(ratio[-n:]) / n


def percentile_ranks(values):
    """{key: value} -> {key: 0..100 percentile}; None values rank at 0."""
    keys = [k for k, v in values.items() if v is not None]
    ordered = sorted(keys, key=lambda k: values[k])
    n = len(ordered)
    out = {k: 0.0 for k in values}
    for i, k in enumerate(ordered):
        out[k] = 100.0 * (i + 1) / n if n else 0.0
    return out


def to_weekly(bars):
    """Daily bars -> weekly bars (ISO weeks), labeled with the week's first date."""
    import datetime as dt
    weeks = {}
    order = []
    for b in bars:
        d = dt.date.fromisoformat(b["date"])
        key = d.isocalendar()[:2]
        if key not in weeks:
            weeks[key] = dict(b)
            order.append(key)
        else:
            w = weeks[key]
            w["high"] = max(w["high"], b["high"])
            w["low"] = min(w["low"], b["low"])
            w["close"] = b["close"]
            w["volume"] += b["volume"]
    return [weeks[k] for k in order]


# ---------------------------------------------------------------- 1. market posture
def market_posture(spy, universe=None, hyg=None, ief=None):
    """The Market Blueprint: trend, breadth and credit -> how much risk to carry.

    Five checks: SPY above its 200 SMA, SPY 50 SMA above 200 SMA, SPY above its
    50 SMA, >= 50% of the universe above its 50 SMA (breadth), HYG/IEF above its
    50-bar average (credit). Missing inputs count as failed, so a partial read
    leans defensive.
    """
    c = [b["close"] for b in spy]
    s50, s200 = sma(c, 50), sma(c, 200)
    checks = {
        "spy_above_200": s200 is not None and c[-1] > s200,
        "spy_50_above_200": s50 is not None and s200 is not None and s50 > s200,
        "spy_above_50": s50 is not None and c[-1] > s50,
    }
    breadth = None
    if universe:
        above = tot = 0
        for bars in universe.values():
            cl = [b["close"] for b in bars]
            m = sma(cl, 50)
            if m is not None:
                tot += 1
                above += cl[-1] > m
        breadth = 100.0 * above / tot if tot else None
    checks["breadth_50pct"] = breadth is not None and breadth >= 50
    credit = None
    if hyg and ief:
        h, i = align(hyg, ief)
        ratio = [x / y for x, y in zip(h, i) if y]
        if len(ratio) >= 50:
            credit = ratio[-1] / (sum(ratio[-50:]) / 50) - 1
    checks["credit_ok"] = credit is not None and credit > 0
    passed = sum(checks.values())
    for need, name, mult in POSTURES:
        if passed >= need:
            break
    return {"posture": name, "risk_multiplier": mult, "passed": passed, "checks": checks,
            "breadth_pct": r2(breadth), "credit_vs_50": r2(credit * 100) if credit is not None else None,
            "date": spy[-1]["date"]}


# ---------------------------------------------------------------- 2. where the money flows
def rank_groups(etfs, bench):
    """Rank ETFs (sectors vs SPY, or industries vs their sector) by weighted RS.

    etfs: {symbol: bars}. Returns rows sorted strongest first with absolute and
    relative 1/3/6-month returns and whether the RS line is rising.
    """
    rows = []
    for sym, bars in etfs.items():
        c = [b["close"] for b in bars]
        rows.append({
            "symbol": sym,
            "rs": r2(weighted_rs(bars, bench)),
            "abs_3m": r2(pct_return(c, 63)),
            "rel_1m": r2(rel_return(bars, bench, 21)),
            "rel_3m": r2(rel_return(bars, bench, 63)),
            "rel_6m": r2(rel_return(bars, bench, 126)),
            "rs_rising": rs_line_rising(bars, bench),
            "above_50": (sma(c, 50) or 1e18) < c[-1],
        })
    rows.sort(key=lambda r: -(r["rs"] if r["rs"] is not None else -1e9))
    for i, r in enumerate(rows):
        r["rank"] = i + 1
        # leading = outperforming on a relative AND absolute basis
        r["leading"] = bool(r["rs"] is not None and r["rs"] > 0 and r["rs_rising"] and r["above_50"])
    return rows


# ---------------------------------------------------------------- 3. Flow Score (proxy)
def trend_health(bars):
    c = [b["close"] for b in bars]
    if len(c) < 220:
        return None
    s50, s200 = sma(c, 50), sma(c, 200)
    s200_prev = sma(c, 200, len(c) - 20)
    checks = [c[-1] > s50, c[-1] > s200, s50 > s200, s200 > s200_prev]
    return sum(checks) / 4.0


def momentum_improving(bars, spy):
    """RS slope over the last 20 bars minus the 20 before: is strength accelerating?"""
    a = rel_return(bars, spy, 20)
    s, b = align(bars, spy)
    if len(s) < 42:
        return None
    prev = ((s[-21] / s[-41]) - (b[-21] / b[-41])) * 100
    return None if a is None else a - prev


def participation(bars, n=50):
    """Up-volume / down-volume over n bars (Wyckoff: institutions leave footprints)."""
    if len(bars) < n + 1:
        return None
    up = dn = 0.0
    for i in range(len(bars) - n, len(bars)):
        if bars[i]["close"] > bars[i - 1]["close"]:
            up += bars[i]["volume"]
        elif bars[i]["close"] < bars[i - 1]["close"]:
            dn += bars[i]["volume"]
    return up / dn if dn else (5.0 if up else None)


def liquidity_ok(bars, n=50):
    if len(bars) < n:
        return False
    dv = sum(b["close"] * b["volume"] for b in bars[-n:]) / n
    return bars[-1]["close"] >= MIN_PRICE and dv >= MIN_DOLLAR_VOLUME


def flow_scores(universe, spy, group_of=None, groups=None):
    """Score every stock 0-100, the way Desk ranks ~1,000 names each night.

    The real Flow Score also uses fund-flow data across 1,700+ funds, which is
    not public. This proxy keeps the five prerequisites Hamilton lists for the
    TTI Scanner and percentile-ranks them across the universe:
      trend health 20%, RS vs SPY 30%, RS vs its industry/sector 15%,
      improving momentum 20%, participation (up/down volume) 15%.
    group_of: {symbol: group_etf_symbol}; groups: {etf_symbol: bars}.
    """
    raw = {k: {} for k in ("trend", "rs", "grp", "mom", "part")}
    for sym, bars in universe.items():
        raw["trend"][sym] = trend_health(bars)
        raw["rs"][sym] = weighted_rs(bars, spy)
        g = (group_of or {}).get(sym)
        raw["grp"][sym] = weighted_rs(bars, groups[g]) if g and groups and g in groups else None
        raw["mom"][sym] = momentum_improving(bars, spy)
        raw["part"][sym] = participation(bars)
    ranks = {k: percentile_ranks(v) for k, v in raw.items()}
    weights = {"trend": 0.20, "rs": 0.30, "grp": 0.15, "mom": 0.20, "part": 0.15}
    out = {}
    for sym in universe:
        has_grp = raw["grp"][sym] is not None
        w = dict(weights)
        if not has_grp:  # spread the group weight over market RS
            w["rs"] += w.pop("grp")
        score = sum(ranks[k][sym] * wt for k, wt in w.items())
        if raw["trend"][sym] is not None:  # absolute trend check, not just relative
            score = score * (0.5 + 0.5 * raw["trend"][sym])
        out[sym] = {"flow_score": round(score, 1),
                    "trend": raw["trend"][sym], "rs_vs_spy": r2(raw["rs"][sym]),
                    "rs_vs_group": r2(raw["grp"][sym]), "momentum": r2(raw["mom"][sym]),
                    "up_down_vol": r2(raw["part"][sym]), "liquid": liquidity_ok(universe[sym])}
    return out


def top_per_group(scores, group_of, k=TOP_PER_INDUSTRY):
    """Keep the top k Flow Scores inside each industry."""
    by = {}
    for sym, s in scores.items():
        by.setdefault((group_of or {}).get(sym, "?"), []).append((s["flow_score"], sym))
    keep = set()
    for rows in by.values():
        keep.update(sym for _, sym in sorted(rows, reverse=True)[:k])
    return keep


# ---------------------------------------------------------------- 4. setups
def resistance_level(bars, end, lookback=LEVEL_LOOKBACK, min_age=LEVEL_MIN_AGE):
    """Highest high in the lookback before bar `end`, set at least min_age bars earlier.

    Returns (level, index_of_level, base_low) or None.
    """
    start = max(0, end - lookback)
    if end - start < min_age + 5:
        return None
    window = range(start, end - min_age + 1)
    li = max(window, key=lambda i: bars[i]["high"])
    level = bars[li]["high"]
    # nothing between the level and the breakout may have closed above it
    if any(bars[i]["close"] > level for i in range(li + 1, end)):
        return None
    base_low = min(bars[i]["low"] for i in range(start, end))
    return level, li, base_low


def fib_targets(swing_low, swing_high, exts=FIB_EXTENSIONS):
    """Extension targets of the swing: high + (ext - 1) * (high - low).

    With low 21.56 / high 30.67 this gives 36.30 and 45.41, the two PFE take
    profits Hamilton published on Nov 5, 2026.
    """
    rng = swing_high - swing_low
    return [round(swing_high + (e - 1.0) * rng, 2) for e in exts]


def detect_brb(bars):
    """Breakout - Retest - Bounce on the last bar.

    1. A close clears a resistance level (the highest high of the prior
       LEVEL_LOOKBACK bars, set >= LEVEL_MIN_AGE bars earlier), within the last
       BREAKOUT_MAX_AGE bars.
    2. Price comes back to the level (low within RETEST_TOL_ATR * ATR above it)
       without closing more than FAIL_ATR * ATR back inside the old range.
    3. Bounce: a close above the high of the retest bar (the lowest bar since
       the breakout) -> state "bounce" (enter). Still sitting on the level ->
       "retest" (buy-stop over the retest bar's high).
    """
    n = len(bars)
    a = atr(bars)
    if a is None or n < 60:
        return {"setup": "brb", "state": "no-data"}
    for b in range(n - 2, max(n - 2 - BREAKOUT_MAX_AGE, 20), -1):
        lv = resistance_level(bars, b)
        if not lv:
            continue
        level, li, base_low = lv
        if not (bars[b]["close"] > level >= bars[b - 1]["close"]):
            continue
        after = bars[b:]
        impulse_high = max(x["high"] for x in after)
        if any(x["close"] < level - FAIL_ATR * a for x in after):
            return {"setup": "brb", "state": "failed", "level": r2(level), "breakout_date": bars[b]["date"]}
        # the retest bar = lowest low after the breakout bar
        ri = min(range(b + 1, n), key=lambda i: bars[i]["low"]) if b + 1 < n else None
        info = {"setup": "brb", "level": r2(level), "level_date": bars[li]["date"],
                "breakout_date": bars[b]["date"], "base_low": r2(base_low),
                "impulse_high": r2(impulse_high), "atr": r2(a)}
        if ri is None or bars[ri]["low"] > level + RETEST_TOL_ATR * a:
            info["state"] = "awaiting-retest"
            return info
        retest = bars[ri]
        info["retest_date"] = retest["date"]
        info["retest_low"] = r2(retest["low"])
        stop = min(retest["low"], level) - STOP_BUFFER_ATR * a
        earlier_bounce = any(bars[i]["close"] > retest["high"] for i in range(ri + 1, n - 1))
        if earlier_bounce:
            info["state"] = "bounced-earlier"   # it already left the level; don't chase
            return info
        if ri < n - 1 and bars[-1]["close"] > retest["high"]:
            # first close above the retest bar: buyers defended the old resistance
            info.update(state="bounce", entry=round(bars[-1]["close"], 2), entry_type="market-on-close")
        else:
            info.update(state="retest", entry=round(retest["high"] + 0.01, 2), entry_type="buy-stop")
        info["stop"] = round(stop, 2)
        info["targets"] = fib_targets(base_low, impulse_high)
        return info
    return {"setup": "brb", "state": "no-setup"}


def detect_breakout(bars):
    """Horizontal-level breakout (the PFE trade, and the faster Burst trades).

    "pre-breakout": close within NEAR_LEVEL_PCT under the level -> buy-stop at the level.
    "breakout": today closed through the level on >= VOL_SURGE x average volume.
    Stop: the higher (tighter) of the STOP_LOOKBACK-bar structure low and
    entry - 2 ATR, minus STOP_BUFFER_ATR * ATR ("a mix of volatility and price structure").
    """
    n = len(bars)
    a = atr(bars)
    if a is None or n < 60:
        return {"setup": "breakout", "state": "no-data"}
    lv = resistance_level(bars, n - 1)
    if not lv:
        return {"setup": "breakout", "state": "no-setup"}
    level, li, base_low = lv
    c = bars[-1]["close"]
    vols = [x["volume"] for x in bars[-51:-1]]
    vratio = bars[-1]["volume"] / (sum(vols) / len(vols)) if vols and sum(vols) else None
    info = {"setup": "breakout", "level": r2(level), "level_date": bars[li]["date"],
            "base_low": r2(base_low), "atr": r2(a), "vol_ratio": r2(vratio)}
    if c > level >= bars[-2]["close"]:
        if vratio is None or vratio < VOL_SURGE:
            info["state"] = "breakout-no-volume"
            return info
        entry, etype, state = c, "market-on-close", "breakout"
    elif level * (1 - NEAR_LEVEL_PCT / 100) <= c <= level:
        entry, etype, state = level + 0.01, "buy-stop", "pre-breakout"
    else:
        info["state"] = "extended" if c > level else "no-setup"
        return info
    structure = min(x["low"] for x in bars[-STOP_LOOKBACK:])
    stop = max(structure, entry - 2 * a) - STOP_BUFFER_ATR * a
    swing_high = max(level, bars[-1]["high"])
    info.update(state=state, entry=round(entry, 2), entry_type=etype, stop=round(stop, 2),
                targets=fib_targets(base_low, swing_high))
    return info


# ---------------------------------------------------------------- plan + size
def plan_trade(setup, equity=None, risk_multiplier=1.0, risk_pct=RISK_PCT, earnings_soon=False):
    """Answer the five pre-trade questions. Skips (never widens/moves) when R:R < MIN_RR."""
    if "entry" not in setup:
        return None
    entry, stop, tps = setup["entry"], setup["stop"], setup["targets"]
    risk = entry - stop
    if risk <= 0:
        return {"ok": False, "reason": "stop not below entry"}
    rr = [round((t - entry) / risk, 2) for t in tps]
    plan = {"entry": entry, "entry_type": setup.get("entry_type"), "stop": stop,
            "targets": tps, "rr": rr, "risk_per_share": round(risk, 2),
            "risk_pct_of_price": round(100 * risk / entry, 2),
            "ok": rr[0] >= MIN_RR,
            "reason": None if rr[0] >= MIN_RR else f"reward:risk {rr[0]} < {MIN_RR}"}
    if equity:
        dollars = equity * risk_pct / 100 * risk_multiplier
        shares = int(dollars // risk) if risk_multiplier > 0 else 0
        cap = int(equity * MAX_POSITION_PCT / 100 // entry)
        shares = min(shares, cap)
        plan.update(risk_dollars=round(dollars, 2), shares=shares,
                    position_value=round(shares * entry, 2),
                    # options: the premium IS the risk; halve it into earnings
                    option_premium_budget=round(dollars * (0.5 if earnings_soon else 1.0), 2))
        if risk_multiplier <= 0:
            plan.update(ok=False, reason="market posture: cash")
    return plan


def option_overlay(premium_budget, contract_price, dte=None):
    """Size the convexity sleeve and lay out the exit ladder.

    contract_price: per-share premium (x100 per contract). Hamilton's rule:
    sell half at a double to get the original capital back, sell a quarter at
    a triple (seen on most closed Burst trades), let the last quarter run.
    """
    contracts = int(premium_budget // (contract_price * 100)) if contract_price > 0 else 0
    ladder, left = [], contracts
    for mult, frac in OPT_LADDER:
        q = max(1, round(contracts * frac)) if contracts >= 2 else 0
        q = min(q, left)
        ladder.append({"sell": q, "at_premium": round(contract_price * mult, 2), "multiple": mult})
        left -= q
    warn = None
    if dte is not None and not (OPT_MIN_DTE <= dte <= OPT_MAX_DTE):
        warn = f"DTE {dte} outside {OPT_MIN_DTE}-{OPT_MAX_DTE}"
    return {"contracts": contracts, "cost": round(contracts * contract_price * 100, 2),
            "max_loss": round(contracts * contract_price * 100, 2), "ladder": ladder,
            "runner": left, "runner_exit": "underlying stop/trail hit or <= %d DTE" % OPT_EXIT_DTE,
            "warning": warn}


# ---------------------------------------------------------------- 5. manage
def manage_shares(pos, bar, bars_so_far=None):
    """Advance one open share position by one bar. Mutates and returns fills.

    pos: {"entry","stop","targets":[t1,t2,t3],"qty","hits":0}
    Thirds at TP1/TP2/TP3. After TP1 the stop goes to breakeven (lose small,
    never let a winner turn into a loser). After TP2 it trails under the
    10-bar low (the Turtle System 1 exit Hamilton learned the trade on).
    """
    fills = []
    o, h, l = bar["open"], bar["high"], bar["low"]
    if l <= pos["stop"]:
        px = min(o, pos["stop"])
        fills.append({"date": bar["date"], "qty": pos["qty"], "price": round(px, 2), "why": "stop"})
        pos["qty"] = 0
        return fills
    third = max(1, pos.get("orig_qty", pos["qty"]) // 3)
    while pos["qty"] > 0 and pos["hits"] < len(pos["targets"]) and h >= pos["targets"][pos["hits"]]:
        t = pos["targets"][pos["hits"]]
        q = pos["qty"] if pos["hits"] == len(pos["targets"]) - 1 else min(third, pos["qty"])
        fills.append({"date": bar["date"], "qty": q, "price": round(max(o, t), 2), "why": f"TP{pos['hits'] + 1}"})
        pos["qty"] -= q
        pos["hits"] += 1
        if pos["hits"] == 1:
            pos["stop"] = max(pos["stop"], pos["entry"])
    if pos["hits"] >= 2 and bars_so_far and len(bars_so_far) >= 10:
        pos["stop"] = max(pos["stop"], min(x["low"] for x in bars_so_far[-10:]) - 0.01)
    return fills


def manage_option(entry_premium, premium, contracts_open, contracts_orig, sold_levels,
                  underlying_stopped=False, dte=None):
    """What to do with the option sleeve today. Returns a list of actions."""
    acts = []
    if underlying_stopped or (dte is not None and dte <= OPT_EXIT_DTE):
        if contracts_open:
            acts.append({"sell": contracts_open, "why": "underlying stop" if underlying_stopped else "expiry near"})
        return acts
    left = contracts_open
    for mult, frac in OPT_LADDER:
        if mult in sold_levels or premium < entry_premium * mult:
            continue
        q = min(left, max(1, round(contracts_orig * frac)))
        if q:
            acts.append({"sell": q, "why": f"{mult:g}x premium", "level": mult})
            left -= q
    return acts


# ---------------------------------------------------------------- backtest
def backtest(bars, spy=None, setups=("brb", "breakout"), min_rr=MIN_RR, warmup=220, trend_len=200):
    """Walk forward one symbol, shares only, one position at a time.

    Entry the bar after the signal: a buy-stop fills at max(open, trigger) when
    the high reaches it (cancelled after 3 bars); a market-on-close entry fills
    at the signal close. Gates: close above the 200 SMA ("take the layups"),
    positive 3-month RS vs SPY when spy is given, R:R >= min_rr.
    Use trend_len=40 on weekly bars (40 weeks ~ 200 days).
    Returns (trades, summary). R = pnl / initial risk per share.
    """
    detectors = {"brb": detect_brb, "breakout": detect_breakout}
    trades, pos, pending = [], None, None
    for i in range(warmup, len(bars)):
        bar = bars[i]
        if pos:
            fills = manage_shares(pos, bar, bars[:i])
            for f in fills:
                pos["pnl"] += (f["price"] - pos["entry"]) * f["qty"]
                pos["fills"].append(f)
            if pos["qty"] == 0:
                r = pos["pnl"] / (pos["risk"] * pos["orig_qty"])
                trades.append({"setup": pos["setup"], "entry_date": pos["date"], "entry": pos["entry"],
                               "stop": pos["init_stop"], "targets": pos["targets"],
                               "exit_date": bar["date"], "r": round(r, 2),
                               "exits": [(f["why"], f["price"]) for f in pos["fills"]]})
                pos = None
            continue
        if pending:
            p = pending
            if bar["high"] >= p["entry"] and bar["low"] > p["stop"]:
                fill = max(bar["open"], p["entry"])
                pos = _open(p, fill, bar["date"])
                pending = None
                fills = manage_shares(pos, bar, bars[:i])   # same-bar targets
                for f in fills:
                    pos["pnl"] += (f["price"] - pos["entry"]) * f["qty"]
                    pos["fills"].append(f)
                continue
            p["ttl"] -= 1
            if p["ttl"] <= 0 or bar["low"] <= p["stop"]:
                pending = None
            else:
                continue
        hist = bars[:i + 1]
        c = [x["close"] for x in hist]
        s200 = sma(c, trend_len)
        if s200 is None or c[-1] < s200:
            continue
        if spy is not None:
            rs = rel_return(hist, [x for x in spy if x["date"] <= bar["date"]], 63 if trend_len >= 100 else 13)
            if rs is None or rs <= 0:
                continue
        for name in setups:
            s = detectors[name](hist)
            if "entry" not in s:
                continue
            plan = plan_trade(s)
            if not plan or plan["rr"][0] < min_rr:
                continue
            p = {"setup": name, "entry": s["entry"], "stop": s["stop"], "targets": s["targets"], "ttl": 3}
            if s["entry_type"] == "market-on-close":
                pos = _open(p, s["entry"], bar["date"])
            else:
                pending = p
            break
    if pos:  # still open at the end of the data: mark to the last close
        last = bars[-1]
        pnl = pos["pnl"] + (last["close"] - pos["entry"]) * pos["qty"]
        trades.append({"setup": pos["setup"], "entry_date": pos["date"], "entry": pos["entry"],
                       "stop": pos["init_stop"], "targets": pos["targets"], "exit_date": None,
                       "r": round(pnl / (pos["risk"] * pos["orig_qty"]), 2), "open": True,
                       "exits": [(f["why"], f["price"]) for f in pos["fills"]] + [("mark", last["close"])]})
    return trades, summarize(trades)


def _open(p, fill, date):
    risk = fill - p["stop"]
    qty = 300  # notional lot; R-multiples don't depend on size
    return {"setup": p["setup"], "entry": fill, "stop": p["stop"], "init_stop": p["stop"],
            "targets": p["targets"], "qty": qty, "orig_qty": qty, "hits": 0, "risk": risk,
            "pnl": 0.0, "fills": [], "date": date}


def summarize(trades):
    if not trades:
        return {"trades": 0}
    rs = [t["r"] for t in trades]
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r <= 0]
    return {"trades": len(rs), "win_rate": round(100 * len(wins) / len(rs), 1),
            "avg_r": round(sum(rs) / len(rs), 2),
            "avg_win_r": round(sum(wins) / len(wins), 2) if wins else 0,
            "avg_loss_r": round(sum(losses) / len(losses), 2) if losses else 0,
            "profit_factor": round(sum(wins) / -sum(losses), 2) if losses and sum(losses) else None,
            "total_r": round(sum(rs), 2), "best_r": max(rs), "worst_r": min(rs)}


def breakeven_win_rate(rr):
    """At rr:1 you break even winning 1/(rr+1) of the time (4:1 -> 20%)."""
    return round(100 / (rr + 1), 1)


if __name__ == "__main__":  # quick self-check against the published PFE plan
    print(fib_targets(21.56, 30.67), plan_trade(
        {"entry": 30.50, "stop": 29.25, "targets": fib_targets(21.56, 30.67)}))
    print(math.isclose(breakeven_win_rate(4), 20.0))
