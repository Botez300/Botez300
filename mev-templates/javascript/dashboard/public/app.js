const $ = (id) => document.getElementById(id);

const EXPLORERS = {
  1: 'https://etherscan.io',
  10: 'https://optimistic.etherscan.io',
  56: 'https://bscscan.com',
  137: 'https://polygonscan.com',
  8453: 'https://basescan.org',
  42161: 'https://arbiscan.io',
};
const CHAINS = { 1: 'Ethereum', 10: 'Optimism', 56: 'BNB Chain', 137: 'Polygon', 8453: 'Base', 42161: 'Arbitrum', 31337: 'Local (anvil)' };

let state = 'idle';
let stats = {};
let blocks = [];
let seenOpps = new Set();

// ---------- helpers ----------
const fmtInt = (n) => (n == null ? '—' : Number(n).toLocaleString());
const fmtNum = (n, d = 2) => (n == null || !Number.isFinite(n) ? '—' : Number(n).toLocaleString(undefined, { maximumFractionDigits: d, minimumFractionDigits: d }));
const short = (a) => `${a.slice(0, 6)}…${a.slice(-4)}`;
function ago(ts) {
  if (!ts) return '';
  const s = Math.max(0, Math.round((Date.now() - ts) / 1000));
  return s < 60 ? `${s}s ago` : `${Math.floor(s / 60)}m ${s % 60}s ago`;
}
function el(tag, attrs = {}, ...children) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') e.className = v;
    else e.setAttribute(k, v);
  }
  for (const c of children) e.append(c instanceof Node ? c : document.createTextNode(String(c)));
  return e;
}
function addrLink(a) {
  const base = EXPLORERS[stats.chainId];
  const text = short(a);
  if (!base) return el('span', { title: a }, text);
  return el('a', { href: `${base}/address/${a}`, target: '_blank', rel: 'noopener', title: a }, text);
}
async function api(method, url, body) {
  const res = await fetch(url, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

// ---------- state / controls ----------
function renderState(s, error) {
  state = s;
  const pill = $('state');
  pill.className = `pill pill-${s}`;
  pill.textContent = { idle: 'Idle', loading: 'Loading', running: 'Running', error: 'Error' }[s] || s;
  const btn = $('toggle');
  const active = s === 'loading' || s === 'running';
  btn.textContent = active ? 'Stop' : 'Start';
  btn.className = `btn ${active ? 'btn-danger' : 'btn-primary'}`;
  btn.disabled = false;
  $('cfg-fields').disabled = active;
  $('cfg-lock').hidden = !active;
  $('banner').hidden = !(s === 'error' && error);
  if (error) $('banner').textContent = `The bot stopped: ${error}`;
  if (s !== 'loading') $('progress').hidden = true;
  if (s === 'loading') renderProgress(stats.loadProgress);
}

$('toggle').addEventListener('click', async () => {
  const btn = $('toggle');
  btn.disabled = true;
  try {
    if (state === 'loading' || state === 'running') await api('POST', '/api/stop');
    else {
      await saveConfig(true);
      await api('POST', '/api/start');
    }
  } catch (err) {
    $('banner').hidden = false;
    $('banner').textContent = err.message;
    btn.disabled = false;
  }
});

// ---------- stats ----------
function renderStats(s) {
  stats = s;
  $('chain').hidden = !s.chainId;
  if (s.chainId) $('chain').textContent = `${CHAINS[s.chainId] || 'Chain'} · ${s.chainId}`;
  $('t-block').textContent = s.lastBlock == null ? '—' : `#${fmtInt(s.lastBlock)}`;
  $('t-block-age').textContent = ago(s.lastBlockAt);
  $('t-pools').textContent = fmtInt(s.poolsTracked || null);
  $('t-pools-loaded').textContent = s.poolsLoaded ? `of ${fmtInt(s.poolsLoaded)} loaded` : '';
  $('t-paths').textContent = fmtInt(s.paths || null);
  $('t-ms').textContent = s.lastBlockMs == null ? '—' : `${fmtInt(s.lastBlockMs)} ms`;
  $('t-touched').textContent = s.lastBlockMs == null ? '' : `${s.lastTouched} tracked pools moved`;
  $('t-opps').textContent = fmtInt(s.startedAt ? s.opportunitiesSeen : null);
  $('t-blocks').textContent = s.blocksProcessed ? `over ${fmtInt(s.blocksProcessed)} blocks` : '';
  $('t-best').textContent = s.bestSpread == null ? '—' : `${fmtNum(s.bestSpread, 3)}%`;
  if (state === 'loading') renderProgress(s.loadProgress);
}
setInterval(() => { if (stats.lastBlockAt) $('t-block-age').textContent = ago(stats.lastBlockAt); }, 1000);

function renderProgress(p) {
  $('progress').hidden = false;
  const bar = $('progress-bar');
  if (p && p.total) {
    bar.classList.remove('indeterminate');
    bar.style.width = `${(100 * p.done) / p.total}%`;
    $('progress-text').textContent = `Scanning factory ${short(p.factory)} for pools: chunk ${fmtInt(p.done)} of ${fmtInt(p.total)}`;
  } else {
    bar.classList.add('indeterminate');
    bar.style.width = '';
    $('progress-text').textContent = 'Connecting, building paths and fetching reserves…';
  }
}

// ---------- opportunities ----------
function renderOpps(list) {
  const body = $('opp-body');
  body.replaceChildren();
  $('opp-count').textContent = `${list.length}${list.length === 50 ? '+' : ''} path${list.length === 1 ? '' : 's'} above threshold`;
  if (list.length === 0) {
    const msg = state === 'running' ? 'No path is above the minimum spread right now. Watching new blocks…'
      : state === 'loading' ? 'Loading…' : 'Start the bot to scan for opportunities.';
    body.append(el('tr', { class: 'empty' }, el('td', { colspan: 6 }, msg)));
    return;
  }
  const next = new Set();
  for (const o of list) {
    const key = `${o.id}:${o.block}:${o.spread.toFixed(6)}`;
    next.add(key);
    const syms = o.symbols || o.tokens.map(short);
    const route = el('td', { class: 'route' });
    [...syms, syms[0]].forEach((s, i) => {
      if (i) route.append(el('span', { class: 'arrow' }, '→'));
      route.append(s);
    });
    const pools = el('td', { class: 'addr' });
    o.pools.forEach((p, i) => { if (i) pools.append(' '); pools.append(addrLink(p)); });
    const tr = el('tr', seenOpps.has(key) || seenOpps.size === 0 ? {} : { class: 'fresh' },
      route,
      el('td', { class: 'num pos' }, `${fmtNum(o.spread, 3)}%`),
      el('td', { class: 'num' }, o.amountIn ? `${fmtNum(o.amountIn, 2)} ${syms[0]}` : '—'),
      el('td', { class: 'num' }, o.profit ? `${fmtNum(o.profit, 4)} ${syms[0]}` : '—'),
      el('td', { class: 'num addr' }, o.block == null ? '—' : `#${o.block}`),
      pools,
    );
    body.append(tr);
  }
  seenOpps = next;
}

// ---------- blocks ----------
function renderBlocks() {
  const list = $('blocks');
  list.replaceChildren();
  if (blocks.length === 0) list.append(el('li', { class: 'none' }, 'No blocks processed yet.'));
  for (const b of [...blocks].reverse().slice(0, 30)) {
    list.append(el('li', {},
      el('span', { class: 'n' }, `#${b.number}`),
      el('span', { class: 'muted' }, `${b.pathsChecked} paths · ${b.ms} ms`),
      el('span', { class: b.found ? 'found' : 'muted' }, b.found ? `${b.found} found` : '—'),
    ));
  }
  const svg = $('spark');
  svg.replaceChildren();
  const data = blocks.slice(-60);
  if (data.length < 2) return;
  const max = Math.max(1, ...data.map((b) => b.pathsChecked));
  const step = 300 / (data.length - 1);
  const pts = data.map((b, i) => [i * step, 56 - (b.pathsChecked / max) * 52]);
  const ns = 'http://www.w3.org/2000/svg';
  const area = document.createElementNS(ns, 'path');
  area.setAttribute('d', `M${pts[0][0]},58 ${pts.map((p) => `L${p[0]},${p[1]}`).join(' ')} L${pts[pts.length - 1][0]},58 Z`);
  area.setAttribute('fill', 'color-mix(in srgb, var(--accent) 18%, transparent)');
  const line = document.createElementNS(ns, 'polyline');
  line.setAttribute('points', pts.map((p) => p.join(',')).join(' '));
  line.setAttribute('fill', 'none');
  line.setAttribute('stroke', 'var(--accent)');
  line.setAttribute('stroke-width', '1.5');
  line.setAttribute('vector-effect', 'non-scaling-stroke');
  svg.append(area, line);
  data.forEach((b, i) => {
    if (!b.found) return;
    const c = document.createElementNS(ns, 'circle');
    c.setAttribute('cx', pts[i][0]); c.setAttribute('cy', pts[i][1]); c.setAttribute('r', 2.5);
    c.setAttribute('fill', 'var(--good)');
    svg.append(c);
  });
}

// ---------- logs ----------
function addLog(entry) {
  const box = $('logs');
  const t = new Date(entry.ts).toLocaleTimeString();
  box.append(el('div', { class: entry.level }, el('span', { class: 'ts' }, t), entry.message));
  while (box.childElementCount > 300) box.firstChild.remove();
  if ($('autoscroll').checked) box.scrollTop = box.scrollHeight;
}

// ---------- settings ----------
function factoryRow(f = {}) {
  const row = $('factory-row').content.firstElementChild.cloneNode(true);
  for (const input of row.querySelectorAll('input')) input.value = f[input.dataset.k] ?? (input.dataset.k === 'fee' ? 300 : '');
  row.querySelector('.remove').addEventListener('click', () => row.remove());
  return row;
}
$('add-factory').addEventListener('click', () => $('factories').append(factoryRow()));

function fillForm(cfg) {
  const f = $('cfg');
  for (const k of ['httpsUrl', 'wssUrl', 'baseToken', 'baseDecimals', 'minSpread', 'maxAmountIn', 'amountStep', 'logChunk']) {
    f.elements[k].value = cfg[k] ?? '';
  }
  f.elements.blacklist.value = (cfg.blacklist || []).join('\n');
  $('factories').replaceChildren(...(cfg.factories || []).map(factoryRow));
}

function readForm() {
  const f = $('cfg');
  const v = (k) => f.elements[k].value.trim();
  return {
    httpsUrl: v('httpsUrl'),
    wssUrl: v('wssUrl'),
    baseToken: v('baseToken'),
    baseDecimals: Number(v('baseDecimals')),
    minSpread: Number(v('minSpread')),
    maxAmountIn: Number(v('maxAmountIn')),
    amountStep: Number(v('amountStep')),
    logChunk: Number(v('logChunk')),
    blacklist: v('blacklist').split(/[\s,]+/).filter(Boolean),
    factories: [...$('factories').children].map((row) => {
      const g = (k) => row.querySelector(`[data-k="${k}"]`).value.trim();
      return { address: g('address'), fromBlock: Number(g('fromBlock')), fee: Number(g('fee')) };
    }),
  };
}

async function saveConfig(quiet) {
  const msg = $('cfg-msg');
  try {
    const cfg = await api('PUT', '/api/config', readForm());
    fillForm(cfg);
    msg.className = 'ok';
    msg.textContent = quiet ? '' : 'Saved';
    if (!quiet) setTimeout(() => { if (msg.textContent === 'Saved') msg.textContent = ''; }, 2500);
  } catch (err) {
    msg.className = 'err';
    msg.textContent = err.message;
    throw err;
  }
}
$('cfg').addEventListener('submit', (e) => {
  e.preventDefault();
  saveConfig(false).catch(() => {});
});

// ---------- boot ----------
async function boot() {
  const [snap, cfg] = await Promise.all([api('GET', '/api/state'), api('GET', '/api/config')]);
  fillForm(cfg);
  stats = snap.stats;
  renderState(snap.state, snap.error);
  renderStats(snap.stats);
  renderOpps(snap.opportunities);
  blocks = snap.blocks;
  renderBlocks();
  $('logs').replaceChildren();
  snap.logs.forEach(addLog);
}

function connect() {
  const es = new EventSource('/api/events');
  es.addEventListener('state', (e) => { const d = JSON.parse(e.data); renderState(d.state, d.error); });
  es.addEventListener('stats', (e) => renderStats(JSON.parse(e.data)));
  es.addEventListener('opportunities', (e) => renderOpps(JSON.parse(e.data)));
  es.addEventListener('log', (e) => addLog(JSON.parse(e.data)));
  es.addEventListener('block', (e) => {
    blocks.push(JSON.parse(e.data));
    if (blocks.length > 60) blocks.shift();
    renderBlocks();
  });
  es.onopen = () => boot().catch((err) => addLog({ ts: Date.now(), level: 'error', message: err.message }));
  es.onerror = () => {
    $('state').className = 'pill pill-error';
    $('state').textContent = 'Disconnected';
  };
}

connect();
