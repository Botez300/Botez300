# Hybrid CANSLIM + VCP bot (O'Neil CANSLIM fundamentals + Minervini VCP / trendline flags + sector leadership)

Made a hybrid CANSLIM + VCP strategy on Dec 17, 2026, at the user's request: the chart setup (VCP or flag) picks the entry, and the company must also pass CANSLIM.

Replaced the Turtle System 1 bot on Dec 7, 2026, at the user's request. It runs weekdays at 3:50 PM ET, 10 minutes before the close, from the scheduled task "VCP bot: nightly sector-leader scan, orders + rolling stops" on agentic account 801423179.

## Rules

| Step | Rule |
|---|---|
| Universe | Saved scan `07b4dd95-b846-4474-85c1-814ae7b12ffe` ("VCP Trend Template — Russell 1000"): price > 50 > 150 > 200-day SMA, ≥25% above the 52-week low, within 25% of the 52-week high, 50-day average volume > 300k. Columns: Sector, Industry, Earnings date. |
| Sector leadership | Rank the 11 SPDR sector ETFs on 1-, 3- and 6-month return vs SPY (3-month weighted ×2) plus breadth (count of scan names per sector). Take candidates only from the **top 4** sectors. |
| Trend template (code) | Adds what the scan can't do: the 200-day SMA rising over 20 sessions and a 6-month return beating SPY. |
| VCP | Base starts at the highest high of the last 120 sessions and must be ≥15 sessions old. At least 2 pullbacks, each ≤80% of the one before. First pullback ≤40%, last ≤15%. Pivot = high of the last contraction, within 5% of the base high. Stop = last contraction low − $0.01. Risk ≤ 8%. |
| Flag setup (second pattern, added Dec 8) | From the user's TrendSpider "Minervini Trend Template 10/10" chart. Universe adds saved scan `b91e9e59-b590-4447-b729-abc8d7627e2e` ("Trend Template 10/10 — Russell 1000"): price > SMA 50/150/200, SMA 50 > 150 > 200 and 50 > 200, ≥30% above the 52-week low, within 25% of the 52-week high, SMA 200 rising over a month, 50-day average volume > 300k. The code (`flag.py`) re-checks all ten, including **RP > 70**: the percentile of today's stock/SPY ratio among its last 252 sessions. Flag: the top is the highest high of the last 60 sessions, 4–40 sessions back, with no higher high since. Resistance line from the top through the later high that keeps every bar until yesterday under it; it must fall, with the second touch ≥3 sessions after the top. Flag depth ≤15%, pole ≥15% (top vs the low of the 40 sessions before it). Pivot = max(the line's value next session, today's high), rounded up. Stop = flag low − $0.01. Risk ≤ 8%. |
| CANSLIM (added Dec 17, `canslim.py`) | Both scans carry extra columns: EPS Q growth, EPS annual growth, Revenue Q growth, ROE, Float, Inst owned (all ratios: 0.25 = 25%). Hard gates: **C** latest-quarter EPS growth ≥ 25% y/y; **A** annual EPS growth ≥ 25%; **N** close within 15% of the 52-week high, with the VCP/flag pivot as the new-high trigger; **L** top-4 sector and RS (VCP: 6-month return beats SPY; flag: RP > 70). Flags only: **S** float > 1B (volume dry-up and the stop trigger above the pivot are the supply/demand test); **I** institutional ownership outside 20–95% or unknown (blank is not a fail); sales growth < 20%; ROE < 17%. **M** is the existing SPY 50-day market gate (and the breadth gate), unchanged. A name with no fundamentals columns fails. CANSLIM gates new entries and unfilled buy orders only; a held position is never sold because its fundamentals changed. `--no-canslim` gives the pure VCP/flag output. |
| Actionable | Passes CANSLIM, and state pre-breakout (close within 5% under the pivot). 10-day/50-day volume < 1.0 (dry-up). No earnings within 14 days. |
| Market gate | ~~No new buys while SPY closes under its 50-day SMA.~~ Disregarded from Dec 17, 2026 at the user's request ("Disregard the SPY from here on out"). `setups` still prints the SPY line for information. SPY remains the benchmark for relative strength (L / RP). |
| Both patterns | Same market gate, slots, sizing, entry and exits. `setups` prints a `vcp` and a `flag` row per name; if both are actionable, only the VCP one stays actionable (one order per name). |
| Entry | Buy stop-limit, GTC (so it carries into the next session; the next run cancels it if unfilled): stop = pivot + 0.01, limit = stop × 1.02. Names already trading at or above the pivot at run time are skipped. Ranked by sector rank, then tightest last contraction, then RS. |
| Protective stop | When the buy fills, a GTC sell stop_market at the planned stop. |
| Exit | Initial stop. Once the high close reaches entry + 2R, the stop moves to breakeven. After that it trails 1% under the 50-day SMA. Raised nightly, never lowered. |
| Sizing | Whole shares. (cash − $500 floor − pending buys) / free slots, at limit × 1.0025. Most expensive first. A name that sizes to 0 shares is skipped. 5 slots. |

The legacy Turtle positions (COST, ICE, WMT, PG, TSLA) keep their Turtle stop rule (max of the 2N stop and 10-day low − 0.01, raised nightly) until they exit. Each freed slot goes to VCP.

## Commands

```
python3 -I vcp_bot/run.py sectors DAILY.json [TODAY30M.json] --scan SCAN.json,SCAN10.json
python3 -I vcp_bot/run.py setups DAILY.json... [TODAY30M.json...] --scan SCAN.json,SCAN10.json --sectors "A,B,C,D"
python3 -I vcp_bot/run.py stops DAILY.json [TODAY30M.json] --positions POS.json
python3 -m unittest vcp_bot/tests/test_vcp.py vcp_bot/tests/test_canslim.py
```

- DAILY files are saved `get_equity_historicals` output with interval `day`, start about 15 months back, and end = today's date (excludes today).
- TODAY30M files are the same symbols with interval `30minute` from 14:30Z today. They are rolled into today's (partial, about 10 minutes short) bar automatically.
- SPY must be in one of the daily files, and only one (duplicates double its bars).
- `--scan` takes one or more saved scan outputs, comma-separated, merged by ticker. Sector breadth counts the merged set.
