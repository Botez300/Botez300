# TTI Flow System bot

A rebuild of the trading method behind The Trading Initiative (thetradinginitiative.com),
assembled from Hamilton's public letters, the Flow Pro page and his posts on X.
**Read `STRATEGY.md` first.** It gives the source for every rule and marks which
parameters were inferred.

| File | What it is |
|---|---|
| `tti.py` | The system as pure functions: market posture, sector/industry RS, Flow Score proxy, BRB and breakout setups, Fibonacci targets, the 4:1 filter, sizing, share and option exits, backtest |
| `run.py` | CLI over saved Robinhood `get_equity_historicals` output (the same format as `vcp_bot`) |
| `tti_flow_system.pine` | The same entries and exits as a TradingView strategy (Pine v6, validated) |
| `tests/test_tti.py` | 19 tests, including the published PFE plan |

## Rules at a glance

| Step | Rule |
|---|---|
| Market | Trend + breadth + credit → posture → risk multiplier (cash = no new trades) |
| Money flow | Rank 11 sector ETFs vs SPY and industry ETFs vs their sector; trade the leaders |
| Leaders | Flow Score ≥ 80, top 3 per industry, above the 200-day ("take the layups"), liquid |
| Entry A: BRB | Breakout over resistance → retest of the old resistance → first close above the retest bar |
| Entry B: Breakout | Buy-stop at the level; a close through it needs ≥ 1.5× volume |
| Stop | Where the idea is wrong: structure low − 0.25 ATR. Never moved to make the trade fit |
| Targets | Fibonacci extensions 1.618 / 2.618 / 4.236 of the base |
| Filter | Reward:risk to TP1 ≥ 4:1, otherwise skip |
| Size | 1% of equity × posture, divided by the stop distance; capped at 20% of equity |
| Exit (shares) | ⅓ at TP1 (stop → breakeven), ⅓ at TP2 (then trail the 10-bar low), ⅓ at TP3 |
| Exit (options) | Premium = max risk. Sell ½ at 2× (capital back), ¼ at 3×, the runner exits on the stock's stop or ≤ 7 DTE |

## Commands

```
python3 -I tti_bot/run.py posture  DAILY.json...
python3 -I tti_bot/run.py groups   DAILY.json...
python3 -I tti_bot/run.py scan     DAILY.json... --map MAP.json --equity 100000 [--weekly] [--earnings EARN.json]
python3 -I tti_bot/run.py plan     --entry 30.50 --stop 29.25 --low 21.56 --high 30.67 --equity 100000
python3 -I tti_bot/run.py options  --budget 1000 --premium 2.50 --dte 45
python3 -I tti_bot/run.py manage   DAILY.json... --positions POS.json
python3 -I tti_bot/run.py backtest DAILY.json... [--weekly] [--setups brb,breakout] [--trades]
python3 -m unittest tti_bot/tests/test_tti.py
```

DAILY files: saved `get_equity_historicals` output (interval `day`, at least 15 months; 2+ years for `--weekly`).
Include SPY, plus HYG and IEF for the credit check and the sector/industry ETFs for `groups`.
`MAP.json` maps each stock to its ETFs: `{"MU": {"sector": "XLK", "industry": "SMH"}}`.

The bot only prints plans. It places no orders.
