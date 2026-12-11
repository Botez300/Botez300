# Recon map: TrendSpider (web + iOS/Android companion)

Scope: the whole platform, ranked must / should / could so it can be built in phases
For: the user's own trading (single user, no billing, no public launch)
Date: 2026-12-11

Ground rules for this clone:

- **Public sources only.** TrendSpider's terms of service (section on the
  TrendSpider Technology) forbid account holders from reverse-engineering the
  platform or creating derivative works from it. So this map uses no logged-in
  TrendSpider session, even though the user's vcp_bot notes mention a
  TrendSpider chart. Everything below comes from the public help center,
  pricing page, terms and data-sources page.
- **Functionality, not property.** No TrendSpider code, logo, copy, icons or
  trademarked names (Raindrop Charts®, Sidekick, Smart Checklists, "Truth in
  Analysis" are theirs). The clone gets its own names and its own algorithms.
- No screenshots were saved; `replica/screens/` is empty. Screen layouts below
  are from help-center text.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | pricing page | https://trendspider.com/pricing/ | full feature list by area, plan limits (workspaces, bots, alerts, scan depth), data add-ons |
| 2 | help center index | https://help.trendspider.com/ | 19 categories, ~130 article titles: the most complete feature list |
| 3 | terms of service | https://trendspider.com/terms-of-service/ | no reverse engineering or derivative works; multiple data feeds per feature |
| 4 | interface overview | https://help.trendspider.com/kb/charting/interface-overview | top toolbar toggles: MTFA, auto Fib, Trends, indicators, candle patterns, chart patterns, heatmap, other data; layout switcher 1-4 charts |
| 5 | market scanner | https://help.trendspider.com/kb/scanner/market-scanner | 13 scannable data types, 70+ prebuilt scans, universe, chart type, ext. hours, current candle, condition builder, save/share/schedule |
| 6 | creating a strategy | https://help.trendspider.com/kb/strategy-tester/accessing-and-using-the-strategy-tester | strategy settings, entry (script or signal list), exits (TP, SL, trailing, invalidated, N candles), run, save; single timeframe; no scaling in/out |
| 7 | alert types | https://help.trendspider.com/kb/alerts/types-of-alerts | dynamic alerts (break through / touch / bounce on lines and indicators), multi-factor alerts, clone, script manager |
| 8 | automated trendlines | https://help.trendspider.com/kb/automated-technical-analysis/automated-trendline-detection | lines from reaction highs/lows, MTFA dashed lines, right-click alert/lock/remove, settings: analysis type, wick vs body, gaps, quality; analysis timestamp line; log vs linear |
| 9 | strategy bots | https://help.trendspider.com/kb/trading-bots/trading-bots | bot from a strategy: name, timeframe, notifications (SMS, email, webhook), control notifications (critical / verbose), stop, clone, remove |
| 10 | mobile companion | https://help.trendspider.com/kb/workspaces/trendspider-mobile-companion-app-introduction | companion only: split chart + watchlist, alerts tab, full-screen chart, timeframes, indicators from a "Mobile" workspace, synced drawings |
| 11 | market data sources | https://help.trendspider.com/kb/data-feeds/market-data-sources | asset classes, symbology (^ crypto/fx, $ indices, ES1!, OCC options), other-data providers table |
| 12 | help article titles | (from #2) workspaces, dashboards, multi-symbol view, widgets, smart watch lists, webhooks, scripts, options, other data | used for screen and feature inventory where the article was not read |
| 13 | the user's own vcp_bot | `vcp_bot/README.md` | the user's real workflow: Trend Template scans, VCP and flag detection, sector ranking, stop-limit entries, trailing stops, via Robinhood |

## Core loop

Find a setup (scan or auto-analysis on a chart), confirm it on the chart, then
let an alert or bot watch it and act, without staring at the screen.

## Screens

| ID | screen | route / how to reach | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| S01 | Sign in | /login | get into the account | email/password form, OAuth | empty, error, loading |
| S02 | Chart workspace (main) | / (default) | analyse one symbol | symbol search, timeframe picker, chart type picker, top analysis toolbar (toggles + ⋮ settings), price chart with indicator panes, drawing toolbar, right sidebar, bottom panel tabs | loading, filled, no data for symbol, market closed, extended hours |
| S03 | Symbol search | S02 top-left, also in watchlist editor | find any asset | search input, results grouped by asset class, favorites star | empty, typing, no results |
| S04 | Analysis settings popovers | ⋮ next to each toolbar toggle | tune auto trendlines, Fib, heatmap, indicators, candle/chart patterns | radio groups, selects, apply | default, custom |
| S05 | Indicator picker + settings | S02 indicators ⋮ | add, remove, style indicators | searchable list, per-indicator form (length, source, colour, thickness), anchored option, alt symbol | empty, filled |
| S06 | Layout switcher / multi-chart | S02 toolbar | 1-4 charts of the same symbol, each its own timeframe | layout grid picker, linked crosshair | 1, 2, 3, 4 panes |
| S07 | Workspaces list | top bar | save and switch workspaces (incl. "Mobile" workspace) | tabs, new, rename, delete | one, many, at limit |
| S08 | Dashboard / multi-symbol view | workspace type | many symbols at once | grid of small charts, watchlist-driven | empty list, filled |
| S09 | Right sidebar widgets | S02 right | glanceable panels | watchlist, alerts, news, notes, insider trading, analyst estimates, fundamentals, bot widget; add/remove widgets | collapsed, expanded, empty per widget |
| S10 | Watchlist manager | sidebar widget, "add/remove from watchlists" | create lists, add/remove symbols | list picker, symbol table with last/change, add via search, smart (auto) lists | empty, filled |
| S11 | Market scanner | bottom panel "Market Scanner" | find symbols matching conditions | left: saved + prebuilt scans; centre: name, universe, chart type, ext. hours, current candle, condition builder; right: results table with custom columns; scan, save, share, schedule | no scans, building, scanning (progress), results, zero results, error |
| S12 | Condition builder (visual scripting) | inside S11, S13, S15 | define conditions once, reuse everywhere | condition rows (price / indicator / pattern / fundamental / earnings ...), groups AND/OR, multi-timeframe, "happened within N bars", templates, AI text-to-conditions | empty, filled, invalid |
| S13 | Strategy tester | bottom panel "Strategy Tester" | backtest entry/exit rules | settings (name, timeframe, depth, chart type, ext. hours, long/short, cost %), entry (script or signal list), exits (script, TP, SL, trailing, invalidated, N candles), run, save, maximize | blank, running, results, error (no trades) |
| S14 | Backtest results | S13 after run | judge the strategy | stats (win rate, P/L, drawdown...), equity curve, trades marked on chart, positions table, CSV export | no trades, results |
| S15 | Create multi-factor alert | Alerts & Bots menu, alerts widget | alert on combined conditions | S12 builder, symbol(s), timeframe(s), notification channels, expiry, message | new, edit, clone |
| S16 | Create dynamic alert | right-click a trendline/indicator/drawn line | alert on line interaction | type (break through / touch / bounce), direction, expiry, channels | new, edit |
| S17 | Alerts list | alerts widget / Alerts & Bots | see and manage alerts | table: symbol, condition, status (active / triggered / expired / paused), filters (current symbol), clone, delete | empty, active, triggered |
| S18 | Strategy bots | Alerts & Bots menu, bot widget, S13 "create bot" | run a strategy live | bot form (name, strategy, symbol, timeframe, notifications, webhooks, control notifications critical/verbose, behaviour), list with start/stop/clone/remove | none, running, stopped, error |
| S19 | Script manager | menu | manage reusable condition templates | list, edit, delete | empty, filled |
| S20 | Custom indicator editor (JS) | indicators menu | write own indicators | code editor, run, errors, save | blank, error, saved |
| S21 | Options chain / options map | bottom "Options Data" | browse contracts, chart one | expirations, calls/puts side by side, click to chart | no data entitlement, filled |
| S22 | Market research: maps & data flow | menu | idea generation | tile/bubble market map with filters, real-time "what's happening now" flow, CSV export | loading, filled |
| S23 | Fundamentals panel | menu / widget | company financials | statements, ratios, estimates | ETF / no fundamentals, filled |
| S24 | Seasonality / other data overlays | "Other data" toggle | earnings, dividends, splits, short volume, dark pool, insider, congress trades on chart | picker, chart markers | none selected, filled |
| S25 | AI assistant chat | menu | ask questions, build scans/strategies from text | chat, model picker, usage count | empty, answering, limit reached |
| S26 | Account & settings | top-right menu | profile, data entitlements, notification channels (email, SMS, webhooks), hotkeys, sign out | forms | default |
| M01 | Mobile: home (split view) | app launch | glance at chart + list | chart top half, watchlist bottom, list switcher, alerts toggle | empty list, filled |
| M02 | Mobile: alerts tab | M01 control | see all alerts | list by status, "current symbol only" filter | empty, filled |
| M03 | Mobile: full-screen chart | square icon on M01 | real charting on phone | pan, pinch-zoom price axis, prev/next symbol, timeframe sheet (single/multiple), chart type, indicator list from the Mobile workspace, synced drawings | loading, filled |
| M04 | Mobile: symbol search | search icon | switch symbol, star to watchlist | search, star | empty, results |

## Flows

```
F01 Scan the market for a setup and open a hit
    S02 -> S11 (pick saved scan) -> Scan -> results -> click row -> S02 on that symbol
    happy path clicks: 4
    edge: scan over plan limit of results, zero results, market closed (current candle off), symbol with no data

F02 Build a new scan
    S02 -> S11 -> New scanner -> name -> universe -> chart type -> S12 add conditions -> Scan -> Save
    happy path clicks: ~10 (plus typing)
    edge: invalid condition, very slow universe, AI misreads the text request

F03 Schedule a scan
    S11 saved scan -> Schedule -> time + channels -> Save
    happy path clicks: 4
    edge: holiday, results unchanged, plan limit on scheduled scans

F04 Read a chart with auto analysis
    S02 -> search symbol (S03) -> toggle Trends, Fib, Heatmap, patterns -> tune via S04 -> MTFA on
    happy path clicks: 5
    edge: too many lines (quality filter), gaps (islands), log vs linear scale, thin history

F05 Alert on a trendline
    S02 auto trendline -> right-click -> Create alert -> S16 (bounce / touch / break) -> Save
    happy path clicks: 4
    edge: line re-drawn after new data (lock it first), alert expiry, after-hours trigger

F06 Multi-factor alert
    S17 -> New -> S15 (S12 conditions, timeframes, channels) -> Save -> notification -> S02
    happy path clicks: ~8
    edge: condition never true, flapping, channel failure (SMS/webhook)

F07 Backtest a strategy
    S02 -> S13 -> settings -> entry conditions -> exit rules -> Run -> S14 -> Save
    happy path clicks: ~10
    edge: no trades, depth too short for indicator warm-up, intraday data limits, look-ahead bias

F08 Turn a strategy into a bot
    S14 -> Create bot -> S18 form -> Start -> notifications / webhook to broker
    happy path clicks: 5
    edge: broker rejects order, duplicate signals, bot running while market closed

F09 Manage watchlists
    S09 watchlist widget -> new list -> add symbols via S03 -> reorder / remove
    happy path clicks: 4
    edge: duplicate symbol, delisted symbol

F10 Mobile check-in
    M01 -> switch watchlist -> tap symbol -> M03 full screen -> timeframe -> back -> M02 alerts
    happy path clicks: 6
    edge: offline, stale data, drawings not yet synced
```

## Components

| component | variants | states | used on |
| --- | --- | --- | --- |
| Price chart canvas | candles, Heikin Ashi, bars, line, area, volume-weighted candles (own design) | loading, live-updating, crosshair, zoom/pan, log/linear | S02, S06, S08, S14, M01, M03 |
| Indicator pane | overlay, separate pane | visible, hidden, settings open | S02, M03 |
| Analysis toggle + ⋮ menu | trends, fib, heatmap, indicators, candle patterns, chart patterns, MTFA, other data | on, off, configuring | S02 |
| Drawing tools | trendline, horizontal, fib, rectangle, text, position (entry/target/stop) | drawing, selected, locked | S02, M03 |
| Context menu | trendline, indicator, drawing | open | S02 |
| Symbol search | inline, modal | empty, typing, results, no results | S02, S03, S10, M04 |
| Timeframe picker | single, multiple | open, closed | S02, S13, M03 |
| Condition builder | condition row, group, template, AI input | empty, valid, invalid | S11, S13, S15 |
| Data table | scan results, alerts, positions, watchlist | empty, loading, sorted, filtered | S10, S11, S14, S17 |
| Sidebar widget frame | collapsible, removable | collapsed, expanded, empty | S09 |
| Bottom panel | scanner, strategy tester, options | collapsed, normal, maximized | S02 |
| Modal / popover | settings, confirm | open, closed | everywhere |
| Toast / notification | alert fired, error, saved | shown, dismissed | everywhere |
| Stats card + equity curve | backtest stats | empty, filled | S14 |
| Tabs | workspaces, panels | active, inactive | S07, S09 |
| Mobile bottom sheet | timeframe, chart type, indicators | open, closed | M03 |

## Inferred data model

```
User            id, email, name, timezone, notification_channels (email, sms phone, webhooks[])
                evidence: S26, bots article (SMS/email/webhook)   confidence: high

Symbol          ticker, name, asset_class (stock|etf|index|crypto|fx|future|option), exchange,
                sector, industry, has_fundamentals
                evidence: data sources article (symbology)          confidence: high

Candle          symbol, timeframe, ts, open, high, low, close, volume, session (regular|extended)
                evidence: chart, ext. hours settings, scanner "current candle"   confidence: high

Watchlist       id, user_id, name, kind (manual|smart), symbols[] (ordered), smart_rule
                evidence: S10, smart watch lists articles          confidence: high

Workspace       id, user_id, name, is_mobile, layout (1-4), type (chart|dashboard),
                panes[] {symbol, timeframe, chart_type, scale, indicators[], analysis_toggles, settings}
                evidence: S06, S07, mobile article ("Mobile" workspace)   confidence: high

Drawing         id, user_id, symbol, timeframe?, type, points[], style, locked
                evidence: drawing article title, mobile sync note    confidence: medium

IndicatorConfig type, params (json), style, source, alt_symbol, anchor_ts
                evidence: S05, anchored indicators, alt-symbol articles   confidence: high

Script          id, user_id, name, conditions (json tree: groups, rows, timeframes, lookback),
                kind (template)
                evidence: "write once, use everywhere", script manager   confidence: high

Scan            id, user_id, name, universe (watchlist_id | index), chart_type, ext_hours,
                current_candle, script (json), columns[], schedule (cron, channels), is_prebuilt
                evidence: S11 article                                confidence: high
ScanRun         id, scan_id, started_at, finished_at, results[] {symbol, column values}
                evidence: results panel, scheduled scans           confidence: medium

Strategy        id, user_id, name, timeframe, depth (candles | date range), chart_type, ext_hours,
                direction (long|short), cost_pct, entry (script | signal list),
                exits {script, take_profit, stop_loss, trailing_stop, invalidated, n_candles, signal list}
                evidence: S13 article                                confidence: high
Backtest        id, strategy_id, symbol(s), ran_at, stats (json), trades[] {entry_ts, exit_ts,
                trigger_ts, prices, pnl, exit_reason}
                evidence: results articles, CSV export of positions   confidence: high

Alert           id, user_id, kind (dynamic|multi_factor), symbol(s), target (line/indicator ref
                + mode break|touch|bounce) or script, timeframes, channels, message,
                status (active|triggered|expired|paused), expires_at, last_triggered_at
                evidence: S15-S17, alert types article               confidence: high
AlertEvent      id, alert_id, fired_at, price, delivered_to[]
                evidence: alerts log, "triggered" status             confidence: medium

Bot             id, user_id, name, strategy_id, symbol, timeframe, channels, webhooks,
                control_notifications (critical|verbose), state (running|stopped|error),
                position (flat|long|short)
                evidence: bots article                               confidence: high
BotEvent        id, bot_id, ts, kind (entry|exit|error|control), payload
                evidence: control notifications                      confidence: guess

Note            id, user_id, symbol, body, created_at
                evidence: notes widget title                          confidence: medium
AIConversation  id, user_id, messages[], model, tokens
                evidence: assistant pricing (message counts, models)  confidence: medium
```

Relationships: User 1-n Watchlist, Workspace, Drawing, Script, Scan, Strategy,
Alert, Bot, Note. Scan 1-n ScanRun. Strategy 1-n Backtest, 1-n Bot.
Alert 1-n AlertEvent. Bot 1-n BotEvent. Scan, Strategy and Alert each embed a
Script (or reference a saved one). Candle is shared market data, not per user.

## Feature matrix

See `features.csv`. Must: 22, should: 25, could: 18, skip: 12.

## Out of scope (cannot or should not be cloned)

- **TrendSpider's data contracts.** Its real-time feeds and its "other data"
  (Benzinga news and fundamentals, Quiver Quant congress trades, FINRA short
  and dark-pool data, OPRA options, CME futures) are licensed to TrendSpider.
  The clone needs its own sources: the Robinhood connector vcp_bot already
  uses, or a market-data API the user pays for (Polygon/Massive, Tiingo,
  Twelve Data, Alpaca), plus free public data (SEC EDGAR for insider trades
  and 13F, FRED, FINRA's public short-volume files).
- **Raindrop Charts®.** Their registered trademark, with a published white
  paper. The clone can have its own volume-weighted candle under its own
  name and design; not "Raindrops".
- **Their algorithms' exact output.** Auto trendlines, heatmap and pattern
  detection get rebuilt from first principles (pivot detection, line
  fitting, touch counting). Results will differ.
- **The add-on store, sharing to other traders, the community.** Their
  network. Not useful for a one-user clone.
- **SignalStack broker routing.** A partner deal. The clone talks to the
  user's broker directly (Robinhood connector, or Alpaca/IBKR APIs).
- **Plans, billing, trials, 1-on-1 training, support desk.** For a
  personal tool there is nothing to sell.
- **Sidekick's personalities and models.** The clone can have its own
  assistant on the user's own Claude API key; rebuilt, not copied.

## Size

Screens 30 (26 web + 4 mobile), flows 10, entities 17.

Hard parts:

1. **A fast interactive chart** with live candles, many indicators,
   drawings, multi-timeframe overlays and multi-chart layouts, on web and on
   phones. Use a charting library (e.g. TradingView's open-source
   Lightweight Charts, Apache-2.0, or a canvas engine), not a hand-rolled
   one.
2. **The auto-analysis engines**: trendlines, Fib, S/R heatmap, candlestick
   and chart patterns, each needing tuning and tests on real data.
3. **One condition language for scan, backtest, alert and bot**, evaluated
   fast across ~1,000 symbols and several timeframes, plus a backtester
   without look-ahead bias.

Also hard: market data (cost, licensing, rate limits, intraday history),
always-on alert and bot workers, broker execution.

Size: **XL** for all of it. Rescope into phases:

- **Phase 1 (L):** chart + indicators + auto trendlines + watchlists +
  scanner + multi-factor alerts + mobile watchlist/alerts/chart, reusing
  vcp_bot's Trend Template, VCP and flag logic as built-in scans.
- **Phase 2 (L):** strategy tester and bots (paper first, then Robinhood).
- **Phase 3 (M each):** heatmap, patterns, options, market maps, AI
  assistant, custom JS indicators.
