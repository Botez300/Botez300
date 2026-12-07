# VCP bot (Minervini volatility contraction pattern + sector leadership)

Replaced the Turtle System 1 bot on Dec 7, 2026, at the user's request. It runs weekdays at 3:50 PM ET, 10 minutes before the close, from the scheduled task "VCP bot: nightly sector-leader scan, orders + rolling stops" on agentic account 801423179.

## Rules

| Step | Rule |
|---|---|
| Universe | Saved scan `07b4dd95-b846-4474-85c1-814ae7b12ffe` ("VCP Trend Template — Russell 1000"): price > 50 > 150 > 200-day SMA, ≥25% above the 52-week low, within 25% of the 52-week high, 50-day average volume > 300k. Columns: Sector, Industry, Earnings date. |
| Sector leadership | Rank the 11 SPDR sector ETFs on 1-, 3- and 6-month return vs SPY (3-month weighted ×2) plus breadth (count of scan names per sector). Take candidates only from the **top 4** sectors. |
| Trend template (code) | Adds what the scan can't do: the 200-day SMA rising over 20 sessions and a 6-month return beating SPY. |
| VCP | Base starts at the highest high of the last 120 sessions and must be ≥15 sessions old. At least 2 pullbacks, each ≤80% of the one before. First pullback ≤40%, last ≤15%. Pivot = high of the last contraction, within 5% of the base high. Stop = last contraction low − $0.01. Risk ≤ 8%. |
| Actionable | State pre-breakout (close within 5% under the pivot). 10-day/50-day volume < 1.0 (dry-up). No earnings within 14 days. |
| Market gate | No new buys while SPY closes under its 50-day SMA. |
| Entry | Buy stop-limit, GTC (so it carries into the next session; the next run cancels it if unfilled): stop = pivot + 0.01, limit = stop × 1.02. Names already trading at or above the pivot at run time are skipped. Ranked by sector rank, then tightest last contraction, then RS. |
| Protective stop | When the buy fills, a GTC sell stop_market at the planned stop. |
| Exit | Initial stop. Once the high close reaches entry + 2R, the stop moves to breakeven. After that it trails 1% under the 50-day SMA. Raised nightly, never lowered. |
| Sizing | Whole shares. (cash − $500 floor − pending buys) / free slots, at limit × 1.0025. Most expensive first. A name that sizes to 0 shares is skipped. 5 slots. |

The legacy Turtle positions (COST, ICE, WMT, PG, TSLA) keep their Turtle stop rule (max of the 2N stop and 10-day low − 0.01, raised nightly) until they exit. Each freed slot goes to VCP.

## Commands

```
python3 -I vcp_bot/run.py sectors DAILY.json [TODAY30M.json] --scan SCAN.json
python3 -I vcp_bot/run.py setups DAILY.json... [TODAY30M.json...] --scan SCAN.json --sectors "A,B,C,D"
python3 -I vcp_bot/run.py stops DAILY.json [TODAY30M.json] --positions POS.json
python3 -m unittest vcp_bot/tests/test_vcp.py
```

- DAILY files are saved `get_equity_historicals` output with interval `day`, start about 15 months back, and end = today's date (excludes today).
- TODAY30M files are the same symbols with interval `30minute` from 14:30Z today. They are rolled into today's (partial, about 10 minutes short) bar automatically.
- SPY must be in one of the daily files.
