/*
ArbEngine: the template's triangular-arbitrage scanner (see strategy.js),
wrapped so it can be started, stopped, configured and observed by the dashboard.

It is scan-only: it finds and ranks opportunities, it never signs or sends
transactions, so it needs no private key.
*/
const EventEmitter = require('events');
const fs = require('fs');
const path = require('path');
const { ethers } = require('ethers');

const { ArbPath } = require('./paths');
const { getUniswapV2Reserves } = require('./multi');
const { getTouchedPoolReserves } = require('./utils');
const { MULTICALL_ADDRESS } = require('./constants');

const CACHE_DIR = path.join(__dirname, '..', '.cache');

const FACTORY_ABI = [
    'event PairCreated(address indexed token0, address indexed token1, address pair, uint)',
];
const ERC20_ABI = [
    'function decimals() view returns (uint8)',
    'function symbol() view returns (string)',
];
const PAIR_ABI = [
    'function getReserves() view returns (uint112 reserve0, uint112 reserve1, uint32 blockTimestampLast)',
];

const DEFAULT_CONFIG = {
    httpsUrl: '',
    wssUrl: '',
    factories: [
        // SushiSwap V2 factory on Polygon, from the original strategy.js
        { address: '0xc35DADB65012eC5796536bD9864eD8773aBc74C4', fromBlock: 11333218, fee: 300 },
    ],
    baseToken: '0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174', // USDC on Polygon
    baseDecimals: 6,
    blacklist: ['0x9469603F3Efbcf17e4A5868d81C701BDbD222555'],
    logChunk: 50000,
    minSpread: 0, // percent
    maxAmountIn: 10000, // in base-token units, for the size optimizer
    amountStep: 100,
};

async function mapLimit(items, limit, fn) {
    const out = new Array(items.length);
    let next = 0;
    const workers = Array.from({ length: Math.min(limit, items.length) }, async () => {
        while (next < items.length) {
            const i = next++;
            out[i] = await fn(items[i], i);
        }
    });
    await Promise.all(workers);
    return out;
}

class ArbEngine extends EventEmitter {
    constructor() {
        super();
        this.config = { ...DEFAULT_CONFIG };
        this.state = 'idle';
        this.error = null;
        this._reset();
    }

    _reset() {
        this.pools = {};
        this.paths = [];
        this.reserves = {};
        this.symbols = {};
        this.opportunities = new Map(); // path index -> latest opportunity
        this.stats = {
            chainId: null,
            startedAt: null,
            poolsLoaded: 0,
            poolsTracked: 0,
            paths: 0,
            lastBlock: null,
            lastBlockAt: null,
            blocksProcessed: 0,
            lastBlockMs: null,
            lastTouched: 0,
            opportunitiesSeen: 0,
            bestSpread: null,
            loadProgress: null,
        };
    }

    setConfig(patch) {
        if (this.state !== 'idle' && this.state !== 'error') {
            throw new Error('Stop the bot before changing settings');
        }
        this.config = { ...this.config, ...patch };
        return this.config;
    }

    snapshot() {
        return {
            state: this.state,
            error: this.error,
            stats: this.stats,
            opportunities: this.topOpportunities(),
        };
    }

    topOpportunities(n = 50) {
        return [...this.opportunities.values()]
            .sort((a, b) => b.spread - a.spread)
            .slice(0, n);
    }

    log(level, message) {
        this.emit('log', { ts: Date.now(), level, message });
    }

    _setState(state, error = null) {
        this.state = state;
        this.error = error;
        this.emit('state', { state, error });
    }

    _emitStats() {
        this.emit('stats', this.stats);
    }

    async start() {
        if (this.state !== 'idle' && this.state !== 'error') {
            throw new Error(`Bot is already ${this.state}`);
        }
        const cfg = this.config;
        if (!cfg.httpsUrl) throw new Error('Set an HTTPS RPC URL first');
        if (!ethers.utils.isAddress(cfg.baseToken)) throw new Error('Base token is not a valid address');

        this._reset();
        this._stopping = false;
        this._setState('loading');
        this.stats.startedAt = Date.now();

        // Run the loading phase in the background so the HTTP request returns at once.
        this._run().catch((err) => {
            if (this._stopping) return;
            this.log('error', err.message || String(err));
            this._teardown();
            this._setState('error', err.message || String(err));
        });
    }

    async _run() {
        const cfg = this.config;
        this.provider = new ethers.providers.StaticJsonRpcProvider(cfg.httpsUrl);
        const network = await this.provider.getNetwork();
        this.stats.chainId = network.chainId;
        this.log('info', `Connected to chain ${network.chainId} via ${redact(cfg.httpsUrl)}`);

        const pools = await this._loadPools(network.chainId);
        this._checkStop();
        this.stats.poolsLoaded = Object.keys(pools).length;
        this.log('info', `Loaded ${this.stats.poolsLoaded} pools`);

        this.paths = this._generatePaths(pools, ethers.utils.getAddress(cfg.baseToken));
        this.stats.paths = this.paths.length;
        this.log('info', `Generated ${this.paths.length} 3-hop paths starting from the base token`);

        this.pools = {};
        for (const p of this.paths) {
            this.pools[p.pool1.address] = p.pool1;
            this.pools[p.pool2.address] = p.pool2;
            this.pools[p.pool3.address] = p.pool3;
        }
        this.stats.poolsTracked = Object.keys(this.pools).length;

        const t0 = Date.now();
        this.reserves = await this._fetchReserves(Object.keys(this.pools));
        this._checkStop();
        this.log('info', `Fetched reserves for ${Object.keys(this.reserves).length} pools in ${((Date.now() - t0) / 1000).toFixed(2)}s`);
        this.stats.loadProgress = null;
        this._emitStats();

        // Score every path once so the table is filled before the first new block.
        this._scorePaths(this.paths.map((_, i) => i), this.stats.lastBlock);
        await this._resolveSymbols();
        this.emit('opportunities', this.topOpportunities());

        this._subscribeBlocks();
        this._setState('running');
        this.log('info', 'Watching new blocks');
    }

    _checkStop() {
        if (this._stopping) throw new Error('stopped');
    }

    async _loadPools(chainId) {
        const cfg = this.config;
        const blacklist = new Set(cfg.blacklist.map((a) => a.toLowerCase()));
        const latest = await this.provider.getBlockNumber();
        this.stats.lastBlock = latest;
        const pools = {};
        const decimals = {};

        fs.mkdirSync(CACHE_DIR, { recursive: true });

        for (const factory of cfg.factories) {
            const address = ethers.utils.getAddress(factory.address);
            const cacheFile = path.join(CACHE_DIR, `pools-${chainId}-${address}.json`);
            let cache = { lastBlock: Number(factory.fromBlock) - 1, pools: [] };
            if (fs.existsSync(cacheFile)) {
                try {
                    cache = JSON.parse(fs.readFileSync(cacheFile, 'utf-8'));
                    this.log('info', `Using cached pools for ${short(address)} up to block ${cache.lastBlock}`);
                } catch (_) {
                    this.log('warn', `Ignoring unreadable cache ${cacheFile}`);
                }
            }
            for (const p of cache.pools) {
                decimals[p.token0] = p.decimals0;
                decimals[p.token1] = p.decimals1;
            }

            const contract = new ethers.Contract(address, FACTORY_ABI, this.provider);
            const from = cache.lastBlock + 1;
            const chunk = Number(cfg.logChunk) || 50000;
            const ranges = [];
            for (let b = from; b <= latest; b += chunk) ranges.push([b, Math.min(b + chunk - 1, latest)]);

            for (let i = 0; i < ranges.length; i++) {
                this._checkStop();
                const [a, b] = ranges[i];
                const events = await contract.queryFilter(contract.filters.PairCreated(), a, b);
                const tokens = new Set();
                for (const ev of events) {
                    if (!(ev.args[0] in decimals)) tokens.add(ev.args[0]);
                    if (!(ev.args[1] in decimals)) tokens.add(ev.args[1]);
                }
                await mapLimit([...tokens], 10, async (t) => {
                    try {
                        decimals[t] = await new ethers.Contract(t, ERC20_ABI, this.provider).decimals();
                    } catch (_) {
                        decimals[t] = null; // token contract gone or not ERC20
                    }
                });
                for (const ev of events) {
                    const [token0, token1, pair] = ev.args;
                    if (decimals[token0] == null || decimals[token1] == null) continue;
                    cache.pools.push({
                        address: pair,
                        token0,
                        token1,
                        decimals0: decimals[token0],
                        decimals1: decimals[token1],
                        fee: Number(factory.fee) || 300,
                    });
                }
                cache.lastBlock = b;
                this.stats.loadProgress = { factory: address, done: i + 1, total: ranges.length };
                this._emitStats();
                if ((i + 1) % 20 === 0 || i === ranges.length - 1) {
                    fs.writeFileSync(cacheFile, JSON.stringify(cache));
                    this.log('info', `Scanned ${short(address)} up to block ${b} (${i + 1}/${ranges.length} chunks, ${cache.pools.length} pools)`);
                }
            }
            if (ranges.length === 0) fs.writeFileSync(cacheFile, JSON.stringify(cache));

            for (const p of cache.pools) {
                if (blacklist.has(p.token0.toLowerCase()) || blacklist.has(p.token1.toLowerCase())) continue;
                pools[p.address] = { ...p, version: 2 };
            }
        }
        return pools;
    }

    _generatePaths(pools, baseToken) {
        // Same paths as generateTriangularPaths in paths.js, built from a token index instead of
        // three nested loops over every pool.
        const byToken = {};
        for (const p of Object.values(pools)) {
            (byToken[p.token0] = byToken[p.token0] || []).push(p);
            (byToken[p.token1] = byToken[p.token1] || []).push(p);
        }
        const other = (p, t) => (p.token0 === t ? p.token1 : p.token0);
        const paths = [];
        for (const p1 of byToken[baseToken] || []) {
            const t1 = other(p1, baseToken);
            for (const p2 of byToken[t1] || []) {
                if (p2 === p1) continue;
                const t2 = other(p2, t1);
                if (t2 === baseToken) continue;
                for (const p3 of byToken[t2] || []) {
                    if (p3 === p1 || p3 === p2) continue;
                    if (other(p3, t2) !== baseToken) continue;
                    paths.push(new ArbPath(p1, p2, p3,
                        p1.token0 === baseToken, p2.token0 === t1, p3.token0 === t2));
                }
            }
        }
        return paths;
    }

    async _fetchReserves(addresses) {
        const code = await this.provider.getCode(MULTICALL_ADDRESS);
        const reserves = {};
        const batches = [];
        for (let i = 0; i < addresses.length; i += 200) batches.push(addresses.slice(i, i + 200));
        if (code && code !== '0x') {
            await mapLimit(batches, 4, async (batch) => {
                Object.assign(reserves, await getUniswapV2Reserves(this.config.httpsUrl, batch));
            });
        } else {
            this.log('warn', 'Multicall3 is not deployed on this chain; fetching reserves one pool at a time');
            await mapLimit(addresses, 10, async (a) => {
                try {
                    const r = await new ethers.Contract(a, PAIR_ABI, this.provider).getReserves();
                    reserves[a] = [BigInt(r[0]), BigInt(r[1])];
                } catch (_) { /* pool without reserves */ }
            });
        }
        return reserves;
    }

    _subscribeBlocks() {
        const cfg = this.config;
        if (cfg.wssUrl) {
            this.blockSource = new ethers.providers.WebSocketProvider(cfg.wssUrl);
            this.log('info', `Streaming blocks over ${redact(cfg.wssUrl)}`);
        } else {
            this.blockSource = new ethers.providers.StaticJsonRpcProvider(cfg.httpsUrl);
            this.blockSource.pollingInterval = 2000;
            this.log('info', 'No WebSocket URL set; polling for new blocks over HTTPS every 2s');
        }
        this._pendingBlock = null;
        this._busy = false;
        this.blockSource.on('block', (n) => {
            this._pendingBlock = Math.max(this._pendingBlock || 0, n);
            this._drain();
        });
    }

    async _drain() {
        if (this._busy) return;
        this._busy = true;
        try {
            while (this._pendingBlock != null && !this._stopping) {
                const n = this._pendingBlock;
                this._pendingBlock = null;
                await this._onBlock(n);
            }
        } finally {
            this._busy = false;
        }
    }

    async _onBlock(blockNumber) {
        const t0 = Date.now();
        let touched;
        try {
            touched = await getTouchedPoolReserves(this.provider, blockNumber);
        } catch (err) {
            this.log('warn', `Block ${blockNumber}: could not read Sync logs (${err.message})`);
            return;
        }
        const touchedPools = [];
        for (const address in touched) {
            if (address in this.pools) {
                this.reserves[address] = touched[address];
                touchedPools.push(address);
            }
        }
        const touchedSet = new Set(touchedPools);
        const idxs = [];
        if (touchedSet.size > 0) {
            this.paths.forEach((p, i) => {
                if (touchedSet.has(p.pool1.address) || touchedSet.has(p.pool2.address) || touchedSet.has(p.pool3.address)) idxs.push(i);
            });
        }
        const found = this._scorePaths(idxs, blockNumber);
        if (found > 0) await this._resolveSymbols();

        const ms = Date.now() - t0;
        Object.assign(this.stats, {
            lastBlock: blockNumber,
            lastBlockAt: Date.now(),
            blocksProcessed: this.stats.blocksProcessed + 1,
            lastBlockMs: ms,
            lastTouched: touchedPools.length,
        });
        this.emit('block', { number: blockNumber, touched: touchedPools.length, pathsChecked: idxs.length, found, ms });
        this._emitStats();
        if (idxs.length > 0) this.emit('opportunities', this.topOpportunities());
    }

    _scorePaths(idxs, blockNumber) {
        const cfg = this.config;
        const dec = Number(cfg.baseDecimals);
        let found = 0;
        for (const i of idxs) {
            const p = this.paths[i];
            if (!(p.pool1.address in this.reserves && p.pool2.address in this.reserves && p.pool3.address in this.reserves)) continue;
            let spread;
            try {
                spread = (p.simulateV2Path(1, this.reserves) / 10 ** dec - 1) * 100;
            } catch (_) {
                continue;
            }
            if (!(spread > Number(cfg.minSpread))) {
                this.opportunities.delete(i);
                continue;
            }
            let amountIn = 0;
            let profit = 0;
            try {
                [amountIn, profit] = p.optimizeAmountIn(Number(cfg.maxAmountIn), Number(cfg.amountStep), this.reserves);
            } catch (_) { /* leave sizing empty */ }
            const tokens = [
                p.zeroForOne1 ? p.pool1.token0 : p.pool1.token1,
                p.zeroForOne2 ? p.pool2.token0 : p.pool2.token1,
                p.zeroForOne3 ? p.pool3.token0 : p.pool3.token1,
            ];
            this.opportunities.set(i, {
                id: i,
                tokens,
                pools: [p.pool1.address, p.pool2.address, p.pool3.address],
                spread,
                amountIn,
                profit,
                block: blockNumber,
                at: Date.now(),
            });
            found++;
            this.stats.opportunitiesSeen++;
            if (this.stats.bestSpread == null || spread > this.stats.bestSpread) this.stats.bestSpread = spread;
        }
        return found;
    }

    async _resolveSymbols() {
        const missing = new Set();
        for (const o of this.opportunities.values()) for (const t of o.tokens) if (!(t in this.symbols)) missing.add(t);
        await mapLimit([...missing], 8, async (t) => {
            try {
                this.symbols[t] = await new ethers.Contract(t, ERC20_ABI, this.provider).symbol();
            } catch (_) {
                this.symbols[t] = short(t);
            }
        });
        for (const o of this.opportunities.values()) o.symbols = o.tokens.map((t) => this.symbols[t] || short(t));
    }

    _teardown() {
        if (this.blockSource) {
            this.blockSource.removeAllListeners();
            if (this.blockSource.destroy) this.blockSource.destroy().catch(() => {});
            this.blockSource = null;
        }
    }

    async stop() {
        if (this.state === 'idle') return;
        this._stopping = true;
        this._teardown();
        this.log('info', 'Bot stopped');
        this._setState('idle');
    }
}

function short(a) {
    return a ? `${a.slice(0, 6)}…${a.slice(-4)}` : a;
}

function redact(url) {
    // Hide API keys that node providers put in the URL path or query.
    try {
        const u = new URL(url);
        const p = u.pathname.length > 12 ? `${u.pathname.slice(0, 6)}…` : u.pathname;
        return `${u.protocol}//${u.host}${p}`;
    } catch (_) {
        return 'RPC';
    }
}

module.exports = { ArbEngine, DEFAULT_CONFIG };
