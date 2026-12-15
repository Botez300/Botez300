# MEV Arb Scanner dashboard

A local web interface for the JavaScript template's triangular arbitrage strategy. It runs the
same scan as `src/strategy.js` (load Uniswap V2 pools, build 3-hop paths from a base token, re-check the
paths whose pools moved in each new block) and shows the result live in the browser.

**It's scan only.** It finds, sizes and ranks opportunities, but it never signs or sends a
transaction, and it doesn't read `PRIVATE_KEY` or `SIGNING_KEY`.

## Try it on a local demo chain

You need [Foundry](https://book.getfoundry.sh/) (`anvil` and `forge`).

```bash
cd mev-templates/javascript
npm install
npm run demo
```

Open http://127.0.0.1:3000 and press **Start**. The demo starts anvil on port 8545, deploys 4 mock
tokens (USDC, WETH, WBTC, LINK) and 6 mock V2 pools, and nudges one pool's price every 2 seconds,
so spreads keep opening and closing. Set `DEMO_TICK_MS` to change that interval.

## Run it against a real chain

```bash
cd mev-templates/javascript
npm install
npm run dashboard
```

Open http://127.0.0.1:3000, fill in **Settings**, then press **Start**:

| Setting | Meaning |
|---|---|
| HTTPS RPC URL | Your node endpoint. It's prefilled from `HTTPS_URL` in `.env`. |
| WebSocket URL | Optional. Used to stream new blocks; without it the bot polls every 2 s. Prefilled from `WSS_URL`. |
| Base token / decimals | The token each path starts and ends in. The default is USDC on Polygon. |
| V2 factories | Factory address, the block it was deployed at, and the pool fee (300 = 0.3%). The default is SushiSwap on Polygon. |
| Blacklisted tokens | Pools holding these tokens are skipped. |
| Min spread % | Only paths above this spread are listed. |
| Max size / size step | Range searched for the most profitable input size, in base-token units. |
| Log chunk | Number of blocks per `getLogs` call while finding pools. Lower it if your node rejects large ranges. |

The first start on a chain scans every `PairCreated` event since the factory's start block, which can
take a long time on a busy factory. The pools are cached in `.cache/`, so later starts only scan the
new blocks.

Settings are saved to `dashboard/config.json`, which git ignores because RPC URLs often contain API keys.

## Reading the table

- **Spread**: return on 1 unit of the base token through the 3 pools, after the pools' swap fees and
  **before gas**.
- **Best size**: the input size with the highest profit, found by stepping up from 0 by *size step*
  until profit stops rising (or *max size* is reached).
- **Est. profit**: the profit at that size, in the base token, before gas and any builder tip.

Reserves come from on-chain `Sync` events, so a listed spread may already be gone by the time a
transaction could land. Treat the table as a signal, not a guaranteed trade.

## Options

| Environment variable | Default | |
|---|---|---|
| `DASHBOARD_PORT` | `3000` | |
| `DASHBOARD_HOST` | `127.0.0.1` | The dashboard has no login. Only expose it on a network you trust. |
| `DASHBOARD_CONFIG` | `dashboard/config.json` | |

## Files

- `src/engine.js`: the scanner, written as a start/stop-able engine that reports events.
- `dashboard/server.js`: HTTP API, plus Server-Sent Events for live updates. It has no new dependencies.
- `dashboard/public/`: the page (plain HTML, CSS and JavaScript).
- `dashboard/demo/`: mock DEX contracts and the demo runner.
