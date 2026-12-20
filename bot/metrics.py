"""Kennzahlen aus einer Kapitalkurve. Alles auf Tagesbasis, damit Stunden- und Tagesagenten vergleichbar sind."""
import math
import time

DAY_MS = 86_400_000


def daily(curve):
    """Letzter Wert je UTC-Tag -> [(tag_ms, equity)]."""
    out = {}
    for t, eq in curve:
        out[t // DAY_MS * DAY_MS] = eq
    return sorted(out.items())


def max_drawdown(values):
    peak, mdd = -1.0, 0.0
    for v in values:
        peak = max(peak, v)
        if peak > 0:
            mdd = min(mdd, v / peak - 1.0)
    return mdd


def stats(curve, trades=(), fees=0.0, exposure=None):
    d = daily(curve)
    if len(d) < 2:
        return {}
    v0, v1 = d[0][1], d[-1][1]
    years = (d[-1][0] - d[0][0]) / (365.25 * DAY_MS)
    rets = [d[i][1] / d[i - 1][1] - 1.0 for i in range(1, len(d)) if d[i - 1][1] > 0]
    mean = sum(rets) / len(rets)
    sd = math.sqrt(sum((r - mean) ** 2 for r in rets) / max(len(rets) - 1, 1))
    wins = [tr["pnl"] for tr in trades if tr["pnl"] > 0]
    losses = [tr["pnl"] for tr in trades if tr["pnl"] <= 0]
    years_ret = {}
    by_year = {}
    for t, eq in d:
        by_year.setdefault(time.gmtime(t / 1000).tm_year, []).append(eq)
    prev_end = v0
    for y in sorted(by_year):
        years_ret[y] = by_year[y][-1] / prev_end - 1.0
        prev_end = by_year[y][-1]
    return {
        "start": d[0][0], "end": d[-1][0], "years": years,
        "end_value": v1, "total": v1 / v0 - 1.0,
        "cagr": (v1 / v0) ** (1 / years) - 1.0 if years > 0.25 and v1 > 0 else None,
        "max_dd": max_drawdown([v for _, v in d]),
        "sharpe": mean / sd * math.sqrt(365) if sd > 0 else 0.0,
        "trades": len(trades),
        "win_rate": len(wins) / len(trades) if trades else None,
        "profit_factor": (sum(wins) / -sum(losses)) if losses and sum(losses) < 0 else None,
        "fees": fees,
        "exposure": (sum(exposure) / len(exposure)) if exposure else None,
        "by_year": years_ret,
    }


def window(curve, start_t, end_t=None):
    """Kurve ab start_t, normiert ist nicht noetig (stats rechnet relativ)."""
    return [(t, v) for t, v in curve if t >= start_t and (end_t is None or t <= end_t)]
