"""Nightly VCP evaluation over saved get_equity_historicals output.

Usage:
  python3 -I run.py sectors  DAILY.json [INTRADAY.json] --scan SCAN.json
  python3 -I run.py setups   DAILY.json [INTRADAY.json] --scan SCAN.json[,SCAN10.json] [--sectors Technology,Industrials] [--no-canslim]
  python3 -I run.py stops    DAILY.json [INTRADAY.json] --positions POS.json

DAILY.json: saved get_equity_historicals output (interval day, ~1.2 years). Must
include SPY (and the sector ETFs for `sectors`). INTRADAY.json (optional): the
same call with interval 30minute for today; it is rolled into one bar per symbol
and appended when its date is newer than the last daily bar.
SCAN.json: saved run_scan / preview_scan output (columns Sector, Earnings date).
Several scans may be given comma-separated (VCP scan + Trend Template 10/10 scan);
rows are merged by ticker. `setups` prints a VCP row and a flag row per symbol.
Hybrid CANSLIM + VCP (Dec 17): the scans also carry EPS Q growth, EPS annual
growth, Revenue Q growth, ROE, Float and Inst owned columns; canslim.py gates
actionable setups on C, A, N and L. A scan without those columns fails CANSLIM
(unless --no-canslim, which reproduces the pure VCP/flag output).
POS.json: {"SYM": {"entry": 100.0, "initial_stop": 93.0, "current_stop": 95.0}}
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vcp  # noqa: E402
import flag  # noqa: E402
import canslim  # noqa: E402


def load_bars(paths):
    out = {}
    for p in paths:
        data = json.load(open(p))
        for r in data["data"]["results"]:
            sym = r["symbol"]
            bars = []
            for b in r["bars"]:
                if b.get("interpolated"):
                    continue
                bars.append({"t": b["begins_at"], "date": b["begins_at"][:10],
                             "open": float(b["open_price"]), "high": float(b["high_price"]),
                             "low": float(b["low_price"]), "close": float(b["close_price"]),
                             "volume": float(b["volume"] or 0)})
            out.setdefault(sym, []).append((r.get("interval"), bars))
    merged = {}
    for sym, sets in out.items():
        daily = []
        intra = []
        for interval, bars in sets:
            (daily if interval in ("day", None) else intra).extend(bars)
        daily.sort(key=lambda b: b["t"])
        if intra:
            intra.sort(key=lambda b: b["t"])
            last = daily[-1]["date"] if daily else ""
            days = sorted({b["date"] for b in intra if b["date"] > last})
            for d in days:
                bs = [b for b in intra if b["date"] == d]
                daily.append({"t": d, "date": d, "open": bs[0]["open"],
                              "high": max(b["high"] for b in bs), "low": min(b["low"] for b in bs),
                              "close": bs[-1]["close"], "volume": sum(b["volume"] for b in bs)})
        merged[sym] = daily
    return merged


def load_scan(paths):
    rows = {}
    for path in paths.split(","):
        rows.update(_load_one_scan(path))
    return rows


def _load_one_scan(path):
    data = json.load(open(path))
    rows = {}
    for r in data["data"]["result"]["results"]:
        c = r["columns"]
        e = c.get("Earnings date")
        rows[r["ticker"]] = {"sector": c.get("Sector"),
                             "earnings": int(float(e)) if e not in (None, "", "null") else None,
                             "fund": canslim.from_columns(c),
                             "has_fund": "EPS Q growth" in c}
    return rows


def arg(name, default=None):
    if name in sys.argv:
        return sys.argv[sys.argv.index(name) + 1]
    return default


def files():
    fs = []
    for a in sys.argv[2:]:
        if a.startswith("--"):
            break
        fs.append(a)
    return fs


def main():
    mode = sys.argv[1]
    bars = load_bars(files())
    if mode == "sectors":
        scan = load_scan(arg("--scan")) if arg("--scan") else {}
        breadth = {}
        for s in scan.values():
            breadth[s["sector"]] = breadth.get(s["sector"], 0) + 1
        etfs = {sec: bars[e] for sec, e in vcp.SECTOR_ETF.items() if e in bars}
        print(json.dumps({"market": vcp.market_ok(bars["SPY"])}))
        for r in vcp.rank_sectors(etfs, bars["SPY"], breadth):
            print(json.dumps(r))
    elif mode == "setups":
        scan = load_scan(arg("--scan")) if arg("--scan") else {}
        spy = bars["SPY"]
        today = spy[-1]["date"]
        allowed = set(arg("--sectors").split(",")) if arg("--sectors") else None
        no_canslim = "--no-canslim" in sys.argv
        print(json.dumps({"market": vcp.market_ok(spy)}))
        evs = []
        for sym, b in bars.items():
            if sym == "SPY" or sym in vcp.SECTOR_ETF.values():
                continue
            info = scan.get(sym, {})
            if allowed and info.get("sector") not in allowed:
                continue
            pair = [vcp.evaluate(sym, b, spy, info.get("earnings"), today),
                    flag.evaluate(sym, b, spy, info.get("earnings"), today)]
            hi52 = max(x["high"] for x in b[-252:])
            for ev in pair:
                ev["sector"] = info.get("sector")
                # CANSLIM hybrid gate (C, A, N, L hard; S, I flags). M stays with the SPY gate.
                if not no_canslim:
                    rs_ok = (ev.get("rs_gap_6m") or 0) > 0 if ev["pattern"] == "vcp" else (ev.get("rp") or 0) > 70
                    cs = canslim.evaluate(info.get("fund"), ev["close"], hi52, sector_ok=True, rs_ok=rs_ok)
                    if not info.get("has_fund"):
                        cs["canslim_ok"] = False
                        cs["canslim_failed"] = ["no fundamentals in scan"]
                    ev.update(cs)
                    if ev["actionable"] and not cs["canslim_ok"]:
                        ev["actionable"] = False
                        ev.setdefault("flags", []).append("setup ok but CANSLIM failed: " + ",".join(cs["canslim_failed"]))
            # one entry per name: VCP wins if both are still actionable
            if pair[0]["actionable"] and pair[1]["actionable"]:
                pair[1]["actionable"] = False
                pair[1].setdefault("flags", []).append("also actionable as VCP; VCP order used")
            for ev in pair:
                if ev["actionable"]:
                    ev["order"] = vcp.entry_order(ev)
                evs.append(ev)
        order = {"pre-breakout": 0, "breakout": 1, "above-pivot-low-volume": 2,
                 "above-line-low-volume": 2, "in-base": 3, "in-flag": 3,
                 "extended": 4, "no-setup": 5, "damaged": 6}
        rank = {s: i for i, s in enumerate((arg("--sectors") or "").split(","))}
        evs.sort(key=lambda e: (not e["actionable"], order[e["state"]], rank.get(e.get("sector"), 99),
                                e.get("last_depth") or 99, -(e.get("rs_gap_6m") or e.get("rp") or -99)))
        for e in evs:
            print(json.dumps(e))
    elif mode == "stops":
        pos = json.load(open(arg("--positions")))
        for sym, p in pos.items():
            r = vcp.vcp_trail_stop(bars[sym], p["entry"], p["initial_stop"], p["current_stop"])
            r.update({"symbol": sym, "close": bars[sym][-1]["close"], "date": bars[sym][-1]["date"]})
            print(json.dumps(r))


if __name__ == "__main__":
    main()
