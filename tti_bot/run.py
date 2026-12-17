"""Nightly Flow System run over saved get_equity_historicals output.

Usage:
  python3 -I tti_bot/run.py posture  DAILY.json...                     # SPY (+HYG, IEF) and the universe
  python3 -I tti_bot/run.py groups   DAILY.json...                     # sector + industry ETFs and SPY
  python3 -I tti_bot/run.py scan     DAILY.json... [--map MAP.json] [--equity 100000] [--weekly]
                                      [--min-score 80] [--earnings EARN.json]
  python3 -I tti_bot/run.py plan     --entry 30.50 --stop 29.25 --low 21.56 --high 30.67 [--equity 100000]
  python3 -I tti_bot/run.py options  --budget 1000 --premium 4.20 [--dte 45]
  python3 -I tti_bot/run.py manage   DAILY.json... --positions POS.json
  python3 -I tti_bot/run.py backtest DAILY.json... [--weekly] [--setups brb,breakout]

DAILY.json: saved get_equity_historicals output (interval day, ~15 months or
more; 2+ years for --weekly). SPY must be included. Rows print as JSON lines.
MAP.json: {"NVDA": {"sector": "XLK", "industry": "SMH", "group": "31130020"}, ...}
          ("group" is optional: the exact industry used for the top-3 rule)
EARN.json: {"NVDA": "2026-12-18", ...}  (next earnings date)
POS.json: {"SYM": {"entry": 100, "stop": 95, "targets": [110, 120, 140], "hits": 0}}
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tti  # noqa: E402

ETF_SYMBOLS = set(tti.SECTOR_ETFS.values()) | {e for g in tti.INDUSTRY_ETFS.values() for e in g.values()} \
    | {"SPY", "HYG", "IEF", "QQQ", "IWM", "DIA"}


def load_bars(paths):
    out = {}
    for p in paths:
        data = json.load(open(p))
        for r in data["data"]["results"]:
            bars = out.setdefault(r["symbol"], {})
            for b in r["bars"]:
                if b.get("interpolated"):
                    continue
                d = b["begins_at"][:10]
                bars[d] = {"date": d, "open": float(b["open_price"]), "high": float(b["high_price"]),
                           "low": float(b["low_price"]), "close": float(b["close_price"]),
                           "volume": float(b["volume"] or 0)}
    return {s: [m[d] for d in sorted(m)] for s, m in out.items()}


def arg(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def files():
    out = []
    for a in sys.argv[2:]:
        if a.startswith("--"):
            break
        out.append(a)
    return out


def emit(x):
    print(json.dumps(x))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "help"
    if mode == "plan":
        lo, hi = float(arg("--low")), float(arg("--high"))
        s = {"entry": float(arg("--entry")), "stop": float(arg("--stop")),
             "targets": tti.fib_targets(lo, hi), "entry_type": "buy-stop"}
        eq = arg("--equity")
        emit(tti.plan_trade(s, equity=float(eq) if eq else None))
        return
    if mode == "options":
        dte = arg("--dte")
        emit(tti.option_overlay(float(arg("--budget")), float(arg("--premium")), int(dte) if dte else None))
        return
    if mode not in ("posture", "groups", "scan", "manage", "backtest"):
        print(__doc__)
        return

    bars = load_bars(files())
    weekly = "--weekly" in sys.argv
    if weekly:
        bars = {s: tti.to_weekly(b) for s, b in bars.items()}
    spy = bars.get("SPY")
    if spy is None:
        sys.exit("SPY bars are required")
    stocks = {s: b for s, b in bars.items() if s not in ETF_SYMBOLS}

    if mode == "posture":
        emit(tti.market_posture(spy, stocks, bars.get("HYG"), bars.get("IEF")))

    elif mode == "groups":
        sectors = {e: bars[e] for e in tti.SECTOR_ETFS.values() if e in bars}
        for row in tti.rank_groups(sectors, spy):
            row["kind"] = "sector"
            emit(row)
        for sec, inds in tti.INDUSTRY_ETFS.items():
            have = {e: bars[e] for e in inds.values() if e in bars}
            if not have:
                continue
            vs = bars.get(sec, spy)  # industries are ranked against their own sector
            for row in tti.rank_groups(have, vs):
                row.update(kind="industry", sector=sec,
                           name=next(k for k, v in inds.items() if v == row["symbol"]),
                           rs_vs_spy=tti.r2(tti.weighted_rs(bars[row["symbol"]], spy)))
                emit(row)

    elif mode == "scan":
        mp = json.load(open(arg("--map"))) if arg("--map") else {}
        earn = json.load(open(arg("--earnings"))) if arg("--earnings") else {}
        # RS is measured against the industry ETF (or sector ETF); the top-3 rule
        # groups by "group" (e.g. an exact industry code) when the map gives one.
        group_of = {s: (m.get("industry") or m.get("sector")) for s, m in mp.items()}
        rank_by = {s: (m.get("group") or group_of[s]) for s, m in mp.items()}
        groups = {e: bars[e] for e in set(group_of.values()) if e and e in bars}
        # Breadth on the sector/industry ETFs when present: a pre-filtered stock
        # universe (all uptrends) would always read near 100%.
        etf_breadth = {e: b for e, b in bars.items() if e in ETF_SYMBOLS and e not in ("SPY", "HYG", "IEF")}
        posture = tti.market_posture(spy, etf_breadth or stocks, bars.get("HYG"), bars.get("IEF"))
        emit({"posture": posture["posture"], "risk_multiplier": posture["risk_multiplier"],
              "checks": posture["checks"], "breadth_pct": posture["breadth_pct"],
              "breadth_on": "sector/industry ETFs" if etf_breadth else "universe"})
        scores = tti.flow_scores(stocks, spy, group_of, groups)
        leaders = tti.top_per_group(scores, rank_by) if mp else set(scores)
        equity = float(arg("--equity", 0)) or None
        min_score = float(arg("--min-score", tti.MIN_FLOW_SCORE))
        rows = []
        for sym, sc in scores.items():
            b = stocks[sym]
            c = [x["close"] for x in b]
            s200 = tti.sma(c, 40 if weekly else 200)
            row = {"symbol": sym, "date": b[-1]["date"], "close": c[-1], **sc,
                   "group": rank_by.get(sym), "vs": group_of.get(sym), "top3_in_group": sym in leaders}
            gates = {"score": sc["flow_score"] >= min_score, "liquid": sc["liquid"],
                     "above_200": s200 is not None and c[-1] > s200, "top3": sym in leaders}
            row["gates"] = gates
            row["candidate"] = all(gates.values())
            if row["candidate"]:
                ed = earn.get(sym)
                soon = bool(ed) and 0 <= (dt.date.fromisoformat(ed) - dt.date.fromisoformat(b[-1]["date"])).days <= 7
                for det in (tti.detect_brb, tti.detect_breakout):
                    s = det(b)
                    if "entry" in s:
                        row["setup"] = s
                        row["plan"] = tti.plan_trade(s, equity, posture["risk_multiplier"], earnings_soon=soon)
                        row["earnings_soon"] = soon
                        break
                    row.setdefault("states", []).append(f'{s["setup"]}:{s["state"]}')
            rows.append(row)
        rows.sort(key=lambda r: (not (r.get("plan") or {}).get("ok"), not r["candidate"], -r["flow_score"]))
        for r in rows:
            emit(r)

    elif mode == "manage":
        pos = json.load(open(arg("--positions")))
        for sym, p in pos.items():
            b = stocks.get(sym) or bars.get(sym)
            p.setdefault("hits", 0)
            p.setdefault("qty", 3)
            p.setdefault("orig_qty", p["qty"])
            fills = tti.manage_shares(p, b[-1], b[:-1])
            emit({"symbol": sym, "date": b[-1]["date"], "close": b[-1]["close"],
                  "new_stop": round(p["stop"], 2), "targets_hit": p["hits"], "actions": fills})

    elif mode == "backtest":
        setups = tuple(arg("--setups", "brb,breakout").split(","))
        allt = []
        warm = 60 if weekly else 220
        for sym, b in stocks.items():
            trades, summ = tti.backtest(b, spy, setups, warmup=min(warm, max(len(b) - 1, 0)),
                                        trend_len=40 if weekly else 200)
            for t in trades:
                t["symbol"] = sym
            allt += trades
            emit({"symbol": sym, **summ})
        emit({"symbol": "ALL", **tti.summarize(allt),
              "breakeven_win_rate_at_4R": tti.breakeven_win_rate(tti.MIN_RR)})
        if "--trades" in sys.argv:
            for t in allt:
                emit(t)


if __name__ == "__main__":
    main()
