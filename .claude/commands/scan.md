---
description: Run the market-scanner agent. Optional arguments - tickers, a watchlist name, or a lens (insiders, congress, short, edge).
argument-hint: "[tickers | watchlist name | insiders | congress | short | edge]"
---

Use the `market-scanner` subagent to run a market scan.

Scope from the user: $ARGUMENTS

If no scope was given, scan all of my Vela watchlists across every lens, and fall back to the latest insider, congressional and short-volume feeds if I have no watchlists. Return the ranked report in the agent's standard format. Do not create alerts or open charts unless I ask.
