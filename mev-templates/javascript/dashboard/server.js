/*
Local web dashboard for the arbitrage scanner.

    npm run dashboard            -> http://127.0.0.1:3000

Settings are saved to dashboard/config.json (RPC URLs, factories, base token, thresholds).
No private keys are read or stored: the engine only scans for opportunities.
*/
const http = require('http');
const fs = require('fs');
const path = require('path');

require('dotenv').config({ path: path.join(__dirname, '..', '.env') });

const { ethers } = require('ethers');
const { ArbEngine, DEFAULT_CONFIG } = require('../src/engine');

const HOST = process.env.DASHBOARD_HOST || '127.0.0.1';
const PORT = Number(process.env.DASHBOARD_PORT || 3000);
const CONFIG_FILE = process.env.DASHBOARD_CONFIG || path.join(__dirname, 'config.json');
const PUBLIC_DIR = path.join(__dirname, 'public');
const LOG_LIMIT = 300;

const engine = new ArbEngine();
engine.setConfig(loadConfig());

const clients = new Set();
const recentLogs = [];
const recentBlocks = [];

function loadConfig() {
    let saved = {};
    if (fs.existsSync(CONFIG_FILE)) {
        try {
            saved = JSON.parse(fs.readFileSync(CONFIG_FILE, 'utf-8'));
        } catch (err) {
            console.warn(`Ignoring unreadable ${CONFIG_FILE}: ${err.message}`);
        }
    }
    return {
        ...DEFAULT_CONFIG,
        httpsUrl: process.env.HTTPS_URL || '',
        wssUrl: process.env.WSS_URL || '',
        ...saved,
    };
}

function validateConfig(body) {
    const cfg = {};
    const errors = [];
    const str = (v) => (typeof v === 'string' ? v.trim() : '');
    const num = (k, min) => {
        const n = Number(body[k]);
        if (!Number.isFinite(n) || n < min) errors.push(`${k} must be a number ≥ ${min}`);
        return n;
    };

    cfg.httpsUrl = str(body.httpsUrl);
    if (!/^https?:\/\//.test(cfg.httpsUrl)) errors.push('HTTPS URL must start with http:// or https://');
    cfg.wssUrl = str(body.wssUrl);
    if (cfg.wssUrl && !/^wss?:\/\//.test(cfg.wssUrl)) errors.push('WebSocket URL must start with ws:// or wss://');

    cfg.baseToken = str(body.baseToken);
    if (!ethers.utils.isAddress(cfg.baseToken)) errors.push('Base token is not a valid address');
    else cfg.baseToken = ethers.utils.getAddress(cfg.baseToken);
    cfg.baseDecimals = num('baseDecimals', 0);

    cfg.factories = [];
    for (const f of Array.isArray(body.factories) ? body.factories : []) {
        if (!ethers.utils.isAddress(str(f.address))) {
            errors.push(`Factory ${f.address} is not a valid address`);
            continue;
        }
        const fromBlock = Number(f.fromBlock);
        const fee = Number(f.fee ?? 300);
        if (!Number.isInteger(fromBlock) || fromBlock < 0) errors.push(`Factory ${f.address}: start block must be a whole number`);
        if (!Number.isFinite(fee) || fee < 0 || fee >= 10000) errors.push(`Factory ${f.address}: fee must be 0–9999 (300 = 0.3%)`);
        cfg.factories.push({ address: ethers.utils.getAddress(str(f.address)), fromBlock, fee });
    }
    if (cfg.factories.length === 0) errors.push('Add at least one factory');

    cfg.blacklist = [];
    for (const a of Array.isArray(body.blacklist) ? body.blacklist : []) {
        if (!str(a)) continue;
        if (!ethers.utils.isAddress(str(a))) errors.push(`Blacklist entry ${a} is not a valid address`);
        else cfg.blacklist.push(ethers.utils.getAddress(str(a)));
    }

    cfg.logChunk = num('logChunk', 1);
    cfg.minSpread = Number(body.minSpread);
    if (!Number.isFinite(cfg.minSpread)) errors.push('Minimum spread must be a number');
    cfg.maxAmountIn = num('maxAmountIn', 0);
    cfg.amountStep = num('amountStep', 0.000001);
    return { cfg, errors };
}

function broadcast(type, data) {
    const msg = `event: ${type}\ndata: ${JSON.stringify(data)}\n\n`;
    for (const res of clients) res.write(msg);
}

engine.on('log', (entry) => {
    recentLogs.push(entry);
    if (recentLogs.length > LOG_LIMIT) recentLogs.shift();
    console.log(`${new Date(entry.ts).toISOString()} [${entry.level.toUpperCase()}] ${entry.message}`);
    broadcast('log', entry);
});
engine.on('state', (s) => broadcast('state', s));
engine.on('stats', (s) => broadcast('stats', s));
engine.on('opportunities', (o) => broadcast('opportunities', o));
engine.on('block', (b) => {
    recentBlocks.push(b);
    if (recentBlocks.length > 60) recentBlocks.shift();
    broadcast('block', b);
});

function sendJson(res, status, data) {
    res.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' });
    res.end(JSON.stringify(data));
}

function readBody(req) {
    return new Promise((resolve, reject) => {
        let data = '';
        req.on('data', (c) => {
            data += c;
            if (data.length > 1e6) reject(new Error('Body too large'));
        });
        req.on('end', () => {
            try {
                resolve(data ? JSON.parse(data) : {});
            } catch (_) {
                reject(new Error('Invalid JSON'));
            }
        });
    });
}

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml' };

function serveStatic(req, res) {
    const rel = req.url === '/' ? 'index.html' : decodeURIComponent(req.url.split('?')[0]).replace(/^\/+/, '');
    const file = path.normalize(path.join(PUBLIC_DIR, rel));
    if (!file.startsWith(PUBLIC_DIR) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
        res.writeHead(404);
        return res.end('Not found');
    }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
}

// Reject cross-site requests so a web page in the same browser can't drive the bot.
function sameOrigin(req) {
    const origin = req.headers.origin;
    if (!origin) return true;
    try {
        return new URL(origin).host === req.headers.host;
    } catch (_) {
        return false;
    }
}

const server = http.createServer(async (req, res) => {
    const url = req.url.split('?')[0];
    try {
        if (req.method !== 'GET' && !sameOrigin(req)) return sendJson(res, 403, { error: 'Cross-origin request refused' });

        if (req.method === 'GET' && url === '/api/state') {
            return sendJson(res, 200, { ...engine.snapshot(), logs: recentLogs, blocks: recentBlocks });
        }
        if (req.method === 'GET' && url === '/api/config') {
            return sendJson(res, 200, engine.config);
        }
        if (req.method === 'PUT' && url === '/api/config') {
            const { cfg, errors } = validateConfig(await readBody(req));
            if (errors.length) return sendJson(res, 400, { error: errors.join('; ') });
            engine.setConfig(cfg);
            fs.writeFileSync(CONFIG_FILE, JSON.stringify(cfg, null, 2));
            return sendJson(res, 200, engine.config);
        }
        if (req.method === 'POST' && url === '/api/start') {
            await engine.start();
            return sendJson(res, 200, { state: engine.state });
        }
        if (req.method === 'POST' && url === '/api/stop') {
            await engine.stop();
            return sendJson(res, 200, { state: engine.state });
        }
        if (req.method === 'GET' && url === '/api/events') {
            res.writeHead(200, {
                'Content-Type': 'text/event-stream',
                'Cache-Control': 'no-store',
                Connection: 'keep-alive',
            });
            res.write(': connected\n\n');
            clients.add(res);
            const ping = setInterval(() => res.write(': ping\n\n'), 15000);
            req.on('close', () => {
                clearInterval(ping);
                clients.delete(res);
            });
            return;
        }
        if (req.method === 'GET') return serveStatic(req, res);
        sendJson(res, 404, { error: 'Not found' });
    } catch (err) {
        sendJson(res, 400, { error: err.message });
    }
});

server.listen(PORT, HOST, () => {
    console.log(`MEV dashboard on http://${HOST}:${PORT}`);
    if (HOST !== '127.0.0.1' && HOST !== 'localhost') {
        console.warn('Warning: the dashboard has no login. Anyone who can reach this address can start and stop the bot.');
    }
});

const shutdown = async () => {
    await engine.stop();
    process.exit(0);
};
process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);
