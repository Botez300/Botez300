# The Flow System — rebuilt from The Trading Initiative's public writing

Research done Dec 10, 2026. The source page (`thetradinginitiative.com/live`) is a
sign-up page for a free Q&A workshop. Its question list is support levels,
Fibonacci extensions, managing big winners and when to stop out. The method
itself is spread over Hamilton's letters, the Flow Pro page and his posts on X.
Every rule below is tagged:

- **[stated]**: written by Hamilton, quoted or closely paraphrased.
- **[derived]**: worked out from a published example and checked against its numbers.
- **[inferred]**: his material names the idea but not the exact parameter. The value here is a choice you can tune.

## Sources

1. *My Trading System: 17 Years and Counting*, Aug 18, 2026: letters.thetradinginitiative.com/p/my-trading-system-17-years-and-counting
2. *i lose all the time*, Nov 5, 2026 (the PFE trade plan): letters.thetradinginitiative.com/p/i-lose-all-the-time
3. Flow Pro page: thetradinginitiative.com/services/flow-pro (Flow Score, Burst/Flow trades, the closed-trade table)
4. *Take the Layups*, Dec 4, 2026: thetradinginitiative.com/letters/inside-track/take-the-layups
5. Hamilton (@capitalflows) on X, Nov 29, 2026: his sector → industry → top-3 stock process and ETF tear sheet
6. The free workshop page: thetradinginitiative.com/live

## The five questions (the system)

> "1. What kind of market are we in? 2. Where is the money flowing? 3. Which stocks
> are leading inside those areas? 4. Do any of the stocks have actionable setups?
> 5. Can an options overlay add convexity and increase the payoff? Only then do I buy." [stated, 1]

### 1. Market posture ("Market Blueprint")
- He reads the primary trend of the indexes, breadth and credit, then decides how much risk to carry. [stated, 1, 3]
- Code: five checks (SPY > 200 SMA, 50 > 200 SMA, SPY > 50 SMA, ≥ 50% of the universe above its 50 SMA, HYG/IEF above its 50-day average). They map to risk-on / normal / selective / defensive / cash and scale risk per trade by 1.0 / 0.75 / 0.5 / 0.25 / 0. [inferred]

### 2. Where the money flows
- Top-down: market → sector → industry → stock, with relative strength connecting all four. [stated, 1]
- He wants stocks beating the market, inside industries beating their sectors, inside sectors beating the market. [stated, 1]
- Sector ETFs XLK…XLB and his industry-ETF tear sheet (SMH, IGV, CIBR, KRE, …) are in `tti.SECTOR_ETFS` / `INDUSTRY_ETFS`. [stated, 5]
- Absolute and relative strength both count. [stated, 5]
- Code: weighted RS over 1/3/6 months (3 months counted double). A group is "leading" when its RS is > 0, its RS line is rising and it is above its 50 SMA. [inferred]
- The real Flow System also tracks fund flows across 1,700+ funds into 11 sectors and 166 industries. [stated, 3] That data is not public. The code uses price and volume only.

### 3. Leaders: the Flow Score
- About 1,000 stocks get a 0–100 score each night. The top decile beat the bottom decile and the S&P in his 2017–2026 test. "The edge is at the top of the list." [stated, 3]
- The TTI Scanner looks for: a healthy long-term trend, RS against market, sector and industry, improving momentum, real participation, enough liquidity, and a definable trade. [stated, 1]
- Take the top 3 stocks per industry. [stated, 5]
- Don't buy stocks below their 200-day moving average ("take the layups"). [stated, 4]
- Code: the proxy score percentile-ranks trend 20%, RS vs SPY 30%, RS vs group 15%, momentum acceleration 20% and up/down volume 15%, then scales by absolute trend health. Filters: minimum score 80, 50-day dollar volume ≥ $20M, price ≥ $5. [inferred]

### 4. Setups (entries)
**BRB: breakout → retest → bounce.** [stated, 1]
> "price clearing an important resistance level and instead of chasing the first
> breakout higher, I wait to see whether the old resistance can become new support.
> If buyers can defend that area and price turns higher…" It gives "a logical level
> that tells me where the trade idea fails."

Code (`detect_brb`):
- Level: highest high of the prior 120 bars, set at least 10 bars before the breakout. [inferred]
- Breakout: first close above the level, at most 20 bars ago. [inferred]
- Retest: a low comes within 0.5 ATR above the level. [inferred]
- Failed: any close more than 0.5 ATR back below the level, meaning sellers forced price back into the range. [stated idea, inferred number]
- Entry: on the first close above the retest bar's high (`bounce`). While price still sits on the level, a buy-stop goes over the retest bar's high instead. If it already bounced on an earlier bar, don't chase.
- Works on weekly bars too (`--weekly`). His XOM BRB was weekly. [stated, 1]

**Breakout** (the PFE trade, and the faster "Burst" trades). [stated, 2, 3]
- "a breakout above 30.50 puts PFE into a stage-2 breakout". The entry is the breakout level itself.
- Code: a buy-stop at the level when the close is within 3% under it. A close through the level counts only on ≥ 1.5× average volume ("real participation"). [inferred]

### Stops
- "Where I get out of my trade is entirely predicated on where on the chart my idea is lost." [stated, 1]
- "a mix of volatility and price structure" [stated, 2]. PFE's 29.25 stop is the low of the week before the breakout (29.25 on the week of Oct 19, 2026). [derived]
- **Never move the stop to make the trade work. Size down or skip instead.** [stated, 1]
- Code, BRB: min(retest low, level) − 0.25 ATR. Code, breakout: the higher of the 5-bar low and entry − 2 ATR, minus 0.25 ATR. [inferred]

### Targets: Fibonacci extensions
- "using fibonacci extensions as price targets … take profits at 36.30 and 45.41" [stated, 2]
- **Derived formula:** `target = swing_high + (ext − 1) × (swing_high − swing_low)` with ext = 1.618 and 2.618. A swing high of 30.67 (the weekly high of Oct 26, 2026) and a swing low of 21.56 give **36.30 and 45.41 exactly**. 4.236 is added as a third target ("my first take profit … my second? my third?"). [derived, 1, 2]
- Swing low = the lowest low of the base. Swing high = the impulse high after the breakout (BRB) or the level (breakout).

### The 4:1 rule
- "I only target 4:1 setups, or greater … around a 50% win rate while remaining profitable." [stated, 1]
- PFE: (36.30 − 30.50) / (30.50 − 29.25) = 4.64. He wrote "4.62:1". [derived, 2]
- At 4:1 you break even winning 20% of the time. He calls himself "historically a 45% win rate kinda guy." [stated, 2]
- Code: R:R is measured to TP1. Below 4.0 the trade is skipped; the stop is never moved to make it fit.

### Sizing
- Size comes from the stop distance. "Price will hurt you but size will kill you." [stated, 1]
- Code: 1% of equity × the posture multiplier, divided by risk per share. Each position is capped at 20% of equity. [inferred]

### Exits
**Shares** [inferred, built from his first/second/third take-profit question and the Turtle exit he learned from]
- Sell ⅓ at TP1 and move the stop to breakeven.
- Sell ⅓ at TP2. From then on, trail under the 10-bar low (Turtle System 1 exit).
- Sell the last ⅓ at TP3 or when the trail is hit.

**Options overlay ("convexity sleeve")** [stated, 1, 3]
- The premium is the maximum risk. Into earnings, size as if the option can go to zero (code: half the premium budget). [stated, 4]
- "I sell half of the open position after it hits 100% in profits to get all of my original capital back. The other half can continue to pay me." [stated, 1]
- In the closed Burst trades: 50% at the double, 25% at the triple, the last 25% runs. Trades that never doubled were closed at a loss (RKLB −92.9%, NFLX −34.3%). [stated, 3]
- Code: 30–90 DTE. The runner exits when the stock's stop is hit or at ≤ 7 DTE. [inferred]

## Validation
- `tests/test_tti.py` reproduces the PFE plan: targets 36.30 / 45.41, R:R 4.64.
- The Pine version was backtested on TradingView, daily bars, full history, about 1% risk per trade, shares only, one position at a time. TradingView counts each third of a position as its own trade.

  | Symbol | Trade legs | Legs profitable | Profit factor | Net | Max DD |
  |---|---|---|---|---|---|
  | NVDA (2000–2026) | 78 | 26% | 3.55 | +57% | 6.6% |
  | INTC (1993–2026) | 78 | 19% | 1.82 | +16% | 10.0% |
  | XOM (1995–2026) | 57 | 18% | 1.59 | +6.5% | 6.1% |

  These are single-stock tests, not the full system. They leave out the posture, Flow Score and industry-ranking layers and the options sleeve. Three of the six names are ones Hamilton later traded well, which is survivorship bias. Treat them as evidence that the entry and exit mechanics work, not as a forecast.

## Not reproducible from public material
- Fund-flow data (1,700+ funds) and the exact Flow Score formula.
- Hamilton's discretion: catalysts, event-driven setups, the "Flow Trade" vs "Burst Trade" call, and which option strike and expiry he picks.

Education only, not advice. Options can lose their entire premium.
