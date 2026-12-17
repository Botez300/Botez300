"""CANSLIM gate for the hybrid CANSLIM + VCP bot (added Dec 17, 2026).

The VCP / flag code finds the chart setup and the entry; this module decides
whether the company behind it qualifies on O'Neil's CANSLIM letters. All growth
and ownership inputs are ratios as the Robinhood scanner returns them
(0.25 = 25%), read from the scan columns:

  EPS Q growth       fundamental.quarterlyEpsGrowth     (C)
  EPS annual growth  fundamental.annualEpsGrowth        (A)
  Revenue Q growth   fundamental.quarterlyRevenueGrowth (C, sales)
  ROE                fundamental.returnOnEquity         (A, quality)
  Float              fundamental.sharesFloat            (S)
  Inst owned         fundamental.institutionPercentOwned (I)

Hard gates (a name failing any is not actionable): C, A, N, L, M.
S and I are reported as flags only: float has no hard O'Neil cutoff, and the
scanner leaves institutional ownership blank for some names (unknown is not a
fail). The gate applies to new entries and unfilled buy orders only. A held
position is never sold because its fundamentals changed; exits stay on stops.
"""
from __future__ import annotations

MIN_Q_EPS_GROWTH = 0.25      # C: latest quarter EPS vs same quarter a year ago
MIN_ANNUAL_EPS_GROWTH = 0.25 # A: current year EPS vs prior year
MIN_Q_SALES_GROWTH = 0.20    # C: sales growth; below this is a flag, not a fail
MIN_ROE = 0.17               # A: O'Neil's 17% ROE; below is a flag
MAX_BELOW_HIGH_PCT = 15.0    # N: close within 15% of the 52-week high
MAX_FLOAT = 1.0e9            # S: larger float is flagged (harder to move)
INST_RANGE = (0.20, 0.95)    # I: outside this band is flagged

COLUMNS = {
    "q_eps": "EPS Q growth",
    "a_eps": "EPS annual growth",
    "q_sales": "Revenue Q growth",
    "roe": ("ROE", "Return on equity"),
    "float": "Float",
    "inst": "Inst owned",
}


def num(v):
    """Scanner value to float; blank / null / junk -> None."""
    if v is None:
        return None
    try:
        s = str(v).strip()
        return float(s) if s and s.lower() not in ("null", "none", "nan") else None
    except ValueError:
        return None


def from_columns(cols):
    out = {}
    for key, names in COLUMNS.items():
        names = names if isinstance(names, tuple) else (names,)
        out[key] = next((num(cols[n]) for n in names if n in cols and num(cols[n]) is not None), None)
    return out


def pct(x):
    return None if x is None else round(x * 100, 1)


def evaluate(fund, close=None, hi52=None, sector_ok=True, rs_ok=None, market_ok=None):
    """Score one name. fund: dict from from_columns(). Returns letters, pass, flags."""
    fund = fund or {}
    flags = []
    letters = {}

    q, a, s = fund.get("q_eps"), fund.get("a_eps"), fund.get("q_sales")
    letters["C"] = q is not None and q >= MIN_Q_EPS_GROWTH
    if s is not None and s < MIN_Q_SALES_GROWTH:
        flags.append(f"sales growth {pct(s)}% < {pct(MIN_Q_SALES_GROWTH)}%")
    letters["A"] = a is not None and a >= MIN_ANNUAL_EPS_GROWTH
    roe = fund.get("roe")
    if roe is not None and roe < MIN_ROE:
        flags.append(f"ROE {pct(roe)}% < {pct(MIN_ROE)}%")

    if close is not None and hi52:
        below = (1 - close / hi52) * 100
        letters["N"] = below <= MAX_BELOW_HIGH_PCT
    else:
        letters["N"] = False

    fl = fund.get("float")
    if fl is not None and fl > MAX_FLOAT:
        flags.append(f"large float {fl / 1e9:.2f}B")
    letters["S"] = True  # supply/demand: volume dry-up + breakout trigger handled by the setup code

    letters["L"] = bool(sector_ok) and bool(rs_ok)

    inst = fund.get("inst")
    if inst is None:
        flags.append("institutional ownership unknown")
        letters["I"] = True
    else:
        letters["I"] = True
        if not (INST_RANGE[0] <= inst <= INST_RANGE[1]):
            flags.append(f"institutional ownership {pct(inst)}% outside {pct(INST_RANGE[0])}-{pct(INST_RANGE[1])}%")

    letters["M"] = True if market_ok is None else bool(market_ok)

    hard = ("C", "A", "N", "L", "M")
    failed = [k for k in hard if not letters[k]]
    return {
        "canslim_ok": not failed,
        "canslim_failed": failed,
        "canslim_flags": flags,
        "eps_q_pct": pct(q), "eps_a_pct": pct(a), "sales_q_pct": pct(s),
        "roe_pct": pct(roe), "inst_pct": pct(inst),
    }
