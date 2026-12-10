/*
Demo: runs the dashboard against a local anvil chain with a mock Uniswap V2 DEX.

    npm run demo        -> http://127.0.0.1:3000, then press Start

Needs Foundry (anvil + forge) on PATH or in ~/.foundry/bin. It starts anvil on port 8545,
deploys 4 tokens and 6 pools, points the dashboard at them, and nudges pool prices every
couple of seconds so triangular spreads open and close. Nothing here touches a real chain.
*/
const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { ethers } = require('ethers');

const DEMO_DIR = __dirname;
const RPC_PORT = Number(process.env.DEMO_RPC_PORT || 8545);
const RPC = `http://127.0.0.1:${RPC_PORT}`;
// anvil's first well-known development account; it only exists on the local test chain.
const DEV_KEY = '0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80';
const TICK_MS = Number(process.env.DEMO_TICK_MS || 2000);

function findBin(name) {
  const local = path.join(os.homedir(), '.foundry', 'bin', name);
  if (fs.existsSync(local)) return local;
  return name; // rely on PATH
}

async function waitForRpc(provider) {
  for (let i = 0; i < 50; i++) {
    try {
      return await provider.getBlockNumber();
    } catch (_) {
      await new Promise((r) => setTimeout(r, 200));
    }
  }
  throw new Error(`anvil did not answer on ${RPC}`);
}

function artifact(name) {
  const file = path.join(DEMO_DIR, 'out', 'MockDex.sol', `${name}.json`);
  const json = JSON.parse(fs.readFileSync(file, 'utf-8'));
  return { abi: json.abi, bytecode: json.bytecode.object };
}

async function main() {
  console.log('Compiling mock DEX contracts…');
  execFileSync(findBin('forge'), ['build', '--root', DEMO_DIR], { stdio: ['ignore', 'ignore', 'inherit'] });

  console.log(`Starting anvil on ${RPC}…`);
  const anvil = spawn(findBin('anvil'), ['--port', String(RPC_PORT), '--silent'], { stdio: 'inherit' });
  anvil.on('exit', (code) => {
    console.log(`anvil exited (${code})`);
    process.exit(code || 0);
  });
  const stop = () => {
    anvil.kill();
    process.exit(0);
  };
  process.on('SIGINT', stop);
  process.on('SIGTERM', stop);

  const provider = new ethers.providers.StaticJsonRpcProvider(RPC);
  provider.pollingInterval = 200;
  await waitForRpc(provider);
  const wallet = new ethers.Wallet(DEV_KEY, provider);

  const deploy = async (name, ...args) => {
    const { abi, bytecode } = artifact(name);
    const c = await new ethers.ContractFactory(abi, bytecode, wallet).deploy(...args);
    await c.deployed();
    return c;
  };

  // Token prices in USD, used to seed and drift pool reserves.
  const specs = [
    { symbol: 'USDC', decimals: 6, price: 1 },
    { symbol: 'WETH', decimals: 18, price: 3000 },
    { symbol: 'WBTC', decimals: 8, price: 60000 },
    { symbol: 'LINK', decimals: 18, price: 15 },
  ];
  const tokens = {};
  for (const s of specs) {
    const c = await deploy('MockToken', s.symbol, s.decimals);
    tokens[s.symbol] = { ...s, address: c.address };
  }
  const factory = await deploy('MockFactory');
  const pairAbi = artifact('MockPair').abi;

  const pairs = [];
  const names = Object.keys(tokens);
  for (let i = 0; i < names.length; i++) {
    for (let j = i + 1; j < names.length; j++) {
      const a = tokens[names[i]];
      const b = tokens[names[j]];
      const rc = await (await factory.createPair(a.address, b.address)).wait();
      const ev = rc.events.find((e) => e.event === 'PairCreated');
      const [t0, t1] = a.address.toLowerCase() < b.address.toLowerCase() ? [a, b] : [b, a];
      pairs.push({ contract: new ethers.Contract(ev.args.pair, pairAbi, wallet), t0, t1, liquidityUsd: 2e6 + Math.random() * 3e6 });
    }
  }

  const reservesFor = (p, skew = 0) => {
    const side = p.liquidityUsd / 2;
    const r0 = (side / p.t0.price) * (1 + skew);
    const r1 = (side / p.t1.price) * (1 - skew);
    return [
      ethers.utils.parseUnits(r0.toFixed(p.t0.decimals), p.t0.decimals),
      ethers.utils.parseUnits(r1.toFixed(p.t1.decimals), p.t1.decimals),
    ];
  };
  for (const p of pairs) await (await p.contract.setReserves(...reservesFor(p))).wait();

  const config = {
    httpsUrl: RPC,
    wssUrl: `ws://127.0.0.1:${RPC_PORT}`,
    factories: [{ address: factory.address, fromBlock: 0, fee: 300 }],
    baseToken: tokens.USDC.address,
    baseDecimals: 6,
    blacklist: [],
    logChunk: 50000,
    minSpread: 0,
    maxAmountIn: 50000,
    amountStep: 250,
  };
  const configFile = path.join(DEMO_DIR, 'config.demo.json');
  fs.writeFileSync(configFile, JSON.stringify(config, null, 2));
  // A fresh anvil chain reuses the same addresses, so drop any pool cache from an earlier run.
  fs.rmSync(path.join(DEMO_DIR, '..', '..', '.cache', `pools-31337-${factory.address}.json`), { force: true });

  console.log(`Deployed ${names.length} tokens and ${pairs.length} pools (factory ${factory.address})`);

  // Start the dashboard in this process with the demo settings.
  process.env.DASHBOARD_CONFIG = configFile;
  process.env.HTTPS_URL = '';
  process.env.WSS_URL = '';
  require('../server');

  // Market noise: every tick, move one pool's price by up to ±1.5% so 3-hop loops drift
  // in and out of profit (they need more than ~0.9% to cover three 0.3% fees).
  let busy = false;
  setInterval(async () => {
    if (busy) return;
    busy = true;
    try {
      const p = pairs[Math.floor(Math.random() * pairs.length)];
      const skew = (Math.random() * 2 - 1) * 0.015;
      await (await p.contract.setReserves(...reservesFor(p, skew))).wait();
    } catch (err) {
      console.warn(`demo tick failed: ${err.message}`);
    } finally {
      busy = false;
    }
  }, TICK_MS);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
