// Candle Ticker: a simulated stock ("SIM") drawn as a candlestick chart. A new 5-minute candle forms by itself
// from the clock, so the chart moves up and down with no data from the net. "New market" picks another price path.
const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const system = ({ ground = { light: "#FFFFFF", dark: "#1F1F1F" }, well = { light: "#F4F4F4", dark: "#2C2C2C" }, ink = { light: "#1A1A1A", dark: "#EFEFEF" }, gray = { light: "#1A1A1AB3", dark: "#EFEFEFB3" }, accent = ink, muted = { light: "#1A1A1A9E", dark: "#EFEFEF8C" } } = {}) => {
  const t = (s, font, weight, o = {}) => Text(String(s), { font, weight, color: ink, lineLimit: 1, ...o }), pill = (label, color, { icon, font = 15, ...o }) => HStack({ spacing: 6, clip: "capsule", ...o }, icon ? Icon(icon, { font: 17, weight: "semibold", color }) : null, t(label, font, "semibold", { color, padding: { trailing: icon ? 4 : 0 } }));
  return { ground, well, ink, gray, accent, muted, t, second: (s, font = 15, o = {}) => t(s, font, "regular", { color: gray, ...o }),
    main: (label, action, args, o = {}) => Button({ action, args }, pill(label, ground, { height: 40, padding: { horizontal: 16 }, background: ink, ...o })),
    quiet: (label, action, args, o = {}) => Button({ action, args }, pill(label, ink, { height: 32, padding: { horizontal: 12 }, border: { color: { color: ink, opacity: 0.2 }, width: 1 }, ...o })),
    round: (icon, label, action, args, o = {}) => Button({ action, args }, Icon(icon, { label, font: 17, color: gray, width: 32, height: 32, ...o })),
    tile: (name, o = {}) => Icon(name, { font: 20, color: accent, width: 36, height: 36, background: well, cornerRadius: 12, ...o }),
    hero: (label, value, font = 34, o = {}) => VStack({ align: "leading", spacing: 2 }, t(label, 15, "regular", { color: gray }), t(value, font, "bold", { contentTransition: "numericText", accentable: true, ...o })),
    pair: (title, line, font = 15, o = {}) => VStack({ align: "leading", spacing: font > 13 ? 6 : 4, maxWidth: "infinity", frameAlign: "leading" }, t(title, font, "semibold", o), line ? t(line, font, "regular", { color: gray, ...o }) : null),
    chip: (value, font = 15, o = {}) => t(value, font, "bold", { color: ground, background: accent, cornerRadius: 10, height: 36, padding: { horizontal: 8 }, ...o }),
    box: (o, ...kids) => VStack({ align: "leading", spacing: 6, padding: 12, background: well, cornerRadius: 16, ...o }, kids),
    root: { containerBackground: { linear: [ground, ground] }, tint: accent, color: ink, lineGap: 3, padding: 4, ...FULL } }; };

const GREEN = "#22C55E", RED = "#EF4444", UPTXT = "#4ADE80", DNTXT = "#F87171", LEFT = { maxWidth: "infinity", frameAlign: "leading" };
const { t, second, quiet, round, root } = system({ ground: "#0E1420", well: "#1A2333", ink: "#FFFFFF", gray: "#FFFFFFB3", muted: "#FFFFFF8C", accent: GREEN });

// The market: each 5-minute candle k is worked out from k and the seed alone, so every picture ahead is exact.
const P = 5 * 60000;
const rnd = (n, s) => { const x = Math.sin(n * 12.9898 + s * 78.233) * 43758.5453; return x - Math.floor(x); };
const base = s => 80 + ((s * 37) % 140);
const closeAt = (k, s) => base(s) * Math.exp(0.06 * Math.sin(k / 41 + s) + 0.035 * Math.sin(k / 13.7 + 2 * s) + 0.02 * Math.sin(k / 5.3 + 3 * s) + 0.024 * (rnd(k, s) - 0.5));
const candle = (k, s) => { const o = closeAt(k - 1, s), c = closeAt(k, s); return { k, o, c, h: Math.max(o, c) * (1.0008 + 0.004 * rnd(k + 0.5, s)), l: Math.min(o, c) * (0.9992 - 0.004 * rnd(k + 0.25, s)) }; };
const series = (now, n, s) => { const K = Math.floor(now / P); return Array.from({ length: n }, (_, i) => candle(K - n + 1 + i, s)); };
const r3 = v => Math.round(v * 1000) / 1000;
const money = v => v.toFixed(2);
const span = n => (n * 5) % 60 === 0 ? "Last " + (n * 5) / 60 + " h" : "Last " + n * 5 + " min";

// The motif: green and red candles as filled Paths, with a dashed line at the last close.
const candles = (cs, w, h) => {
  const hi = Math.max(...cs.map(c => c.h)), lo = Math.min(...cs.map(c => c.l)), pad = (hi - lo) * 0.06 || 1, top = hi + pad, bot = lo - pad;
  const y = p => r3((top - p) / (top - bot)), N = cs.length, ww = Math.max(0.75, w / N * 0.06) / w, mh = 1.5 / h, up = [], dn = [];
  cs.forEach((c, i) => {
    const x0 = r3((i + 0.18) / N), x1 = r3((i + 0.82) / N), xc = (i + 0.5) / N, a = y(Math.max(c.o, c.c)), b = Math.max(y(Math.min(c.o, c.c)), r3(a + mh)), wl = r3(xc - ww), wr = r3(xc + ww);
    (c.c >= c.o ? up : dn).push([["M", x0, a], ["L", x1, a], ["L", x1, b], ["L", x0, b], ["Z"], ["M", wl, y(c.h)], ["L", wr, y(c.h)], ["L", wr, y(c.l)], ["L", wl, y(c.l)], ["Z"]]);
  });
  const paths = (list, fill, accentable) => { const out = []; for (let i = 0; i < list.length; i += 19) out.push(Path({ d: list.slice(i, i + 19).flat(), fill, accentable, width: w, height: h })); return out; };
  const ly = y(cs[N - 1].c), rising = cs[N - 1].c >= cs[0].o;
  return ZStack({ align: "topLeading", width: w, height: h, label: "Candlestick chart, " + (rising ? "rising" : "falling") },
    Path({ d: [["M", 0, ly], ["L", 1, ly]], stroke: "#FFFFFF4D", lineWidth: 1, dash: [3, 3], width: w, height: h }),
    paths(dn, RED, false), paths(up, GREEN, true));
};

const change = (cs, font = 15, icon = true) => { const p = (cs[cs.length - 1].c / cs[0].o - 1) * 100, u = p >= 0, color = u ? UPTXT : DNTXT;
  return HStack({ spacing: 4 }, t((u ? "+" : "\u2212") + Math.abs(p).toFixed(2) + "%", font, "semibold", { color, monospacedDigit: true, fixedSize: true, contentTransition: "numericText" }),
    icon ? Icon(u ? "trend-up" : "trend-down", { font: 17, style: "bold", color, label: u ? "Up" : "Down" }) : null); };
const lead = (cs, font) => VStack({ align: "leading", spacing: 2 }, HStack({ spacing: 8 }, second(span(cs.length), 15, { fixedSize: true }), change(cs)),
  t(money(cs[cs.length - 1].c), font, "bold", { contentTransition: "numericText", accentable: true }));
const stats = c => HStack({ spacing: 8, maxWidth: "infinity" }, [["Open", c.o], ["High", c.h], ["Low", c.l], ["Now", c.c]].map(([k, v], i) =>
  VStack({ align: i === 3 ? "trailing" : "leading", spacing: 4, maxWidth: "infinity", frameAlign: i === 3 ? "trailing" : "leading" }, second(k, 13), t(money(v), 15, "semibold", { monospacedDigit: true }))));
const clock = (ctx, ms) => new Intl.DateTimeFormat(ctx.locale, { hour: "numeric", minute: "2-digit", hour12: ctx.units?.hours === 12, timeZone: ctx.timeZone }).format(new Date(ms));
const recent = (ctx, cs, n, rh) => List({ id: "candles", spacing: 0 }, cs.slice(-n).reverse().map(c => { const u = c.c >= c.o, p = (c.c / c.o - 1) * 100;
  return HStack({ spacing: 8, height: rh, maxWidth: "infinity" }, second(clock(ctx, c.k * P), 15, { width: 76, frameAlign: "leading" }), t(money(c.c), 15, "semibold", { monospacedDigit: true, ...LEFT }),
    t((u ? "+" : "\u2212") + Math.abs(p).toFixed(2) + "%", 15, "semibold", { color: u ? UPTXT : DNTXT, monospacedDigit: true, fixedSize: true }),
    Icon(u ? "caret-up" : "caret-down", { font: 17, style: "fill", color: u ? UPTXT : DNTXT, label: u ? "Up" : "Down" })); }));
const head = (title, w) => HStack({ spacing: 8, height: 32, maxWidth: w ?? "infinity" }, t(title, 17, "semibold", { ...LEFT, minScale: 0.8 }), round("shuffle", "New market", "shuffle", null, { frameAlign: "topTrailing" }));

widget = {
  layout: 2,
  initialState: { seed: 7 },
  refreshMinutes: 60,
  timeline(ctx) { const K = Math.floor(ctx.now / P); return Array.from({ length: 30 }, (_, j) => ({ at: (K + 1 + j) * P + 1000, state: {} })); },
  actions: { async shuffle(ctx) { ctx.state.seed = ((ctx.state.seed ?? 7) % 997) + 1; } },
  leftOut: { small: ["shuffle"] },
  extraWide: ctx => widget.render(ctx),
  render(ctx) {
    const f = ctx.family, s = ctx.state.seed ?? 7, W = ctx.width, H = ctx.height, cw = W - 40, ch = H - 40, col = { ...root, align: "leading", spacing: 0 };
    if (f === "small") { const cs = series(ctx.now, 12, s);
      return VStack(col, HStack({ spacing: 8, height: 18, maxWidth: "infinity" }, t("SIM", 15, "semibold", LEFT), change(cs, 13, false)),
        t(money(cs[11].c), 28, "bold", { contentTransition: "numericText", accentable: true, height: 34, margin: { top: 4 } }),
        Spacer({ minLength: 8 }), candles(cs, cw, ch - 64)); }
    if (f === "medium") { const cs = series(ctx.now, 18, s), lw = 150, gw = cw - lw - 12, hi = Math.max(...cs.map(c => c.h)), lo = Math.min(...cs.map(c => c.l));
      return HStack({ ...root, align: "top", spacing: 12 },
        VStack({ align: "leading", spacing: 0, width: lw, maxHeight: "infinity" }, second("SIM stock", 15), t(money(cs[17].c), 34, "bold", { contentTransition: "numericText", accentable: true, height: 41, margin: { top: 2 } }),
          change(cs), Spacer({ minLength: 8 }), quiet("New market", "shuffle", null, { icon: "shuffle", margin: { leading: -4 } })),
        VStack({ align: "leading", spacing: 4, width: gw, maxHeight: "infinity" }, candles(cs, gw, ch - 20),
          HStack({ spacing: 8, height: 16, maxWidth: "infinity" }, second("H " + money(hi), 13, { monospacedDigit: true, ...LEFT }), second("L " + money(lo), 13, { monospacedDigit: true, fixedSize: true })))); }
    const cs = series(ctx.now, 24, s), last = cs[23];
    if (f === "extraWide") { const half = (cw - 32) / 2;
      return HStack({ ...root, align: "top", spacing: 32 },
        VStack({ align: "leading", spacing: 0, width: half, maxHeight: "infinity" }, head("SIM \u00B7 simulated stock"), Spacer({ minLength: 12, maxHeight: 12 }), lead(cs, 48), Spacer({ minLength: 16, maxHeight: 16 }), candles(cs, half, ch - 32 - 12 - 78 - 16 - 4)),
        VStack({ align: "leading", spacing: 0, width: half, maxHeight: "infinity" }, t("This candle", 17, "semibold", { height: 32 }), Spacer({ minLength: 12, maxHeight: 12 }), stats(last), Spacer({ minLength: 16, maxHeight: 16 }), recent(ctx, cs, 6, 34))); }
    const xl = f === "extraLarge", chartH = xl ? 138 : ch - 32 - 12 - 78 - 16 - 12 - 38 - 2;
    return VStack(col, head("SIM \u00B7 simulated stock"), Spacer({ minLength: 12, maxHeight: 12 }), lead(cs, 48), Spacer({ minLength: 16, maxHeight: 16 }),
      candles(cs, cw, chartH), Spacer({ minLength: 12, maxHeight: 12 }), stats(last),
      xl ? Spacer({ minLength: 16, maxHeight: 16 }) : null, xl ? recent(ctx, cs, 5, 32) : null);
  },
};
