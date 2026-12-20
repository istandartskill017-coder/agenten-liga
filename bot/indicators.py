"""Indikatoren in reinem Python. Jede Funktion liefert eine Liste gleicher Laenge, None = noch nicht berechenbar.

Absichtlich mit endlichen Fenstern (SMA statt EMA bei Trendfiltern), damit Backtest und Live-Lauf
mit kuerzerer Historie exakt dasselbe Signal rechnen.
"""
import math
from collections import deque


def sma(x, n):
    out = [None] * len(x)
    s = 0.0
    for i, v in enumerate(x):
        s += v
        if i >= n:
            s -= x[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def rolling_max(x, n):
    out, dq = [None] * len(x), deque()
    for i, v in enumerate(x):
        while dq and x[dq[-1]] <= v:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - n:
            dq.popleft()
        if i >= n - 1:
            out[i] = x[dq[0]]
    return out


def rolling_min(x, n):
    out, dq = [None] * len(x), deque()
    for i, v in enumerate(x):
        while dq and x[dq[-1]] >= v:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - n:
            dq.popleft()
        if i >= n - 1:
            out[i] = x[dq[0]]
    return out


def shift(x, k):
    """Wert von vor k Kerzen (k > 0)."""
    return [None] * k + list(x[:-k]) if k > 0 else list(x)


def pct_change(x, n):
    out = [None] * len(x)
    for i in range(n, len(x)):
        if x[i - n] > 0:
            out[i] = x[i] / x[i - n] - 1.0
    return out


def volatility(x, n, periods_per_year):
    """Annualisierte Schwankung (Standardabweichung der Log-Renditen ueber n Kerzen)."""
    out = [None] * len(x)
    r = [0.0] + [math.log(x[i] / x[i - 1]) if x[i - 1] > 0 and x[i] > 0 else 0.0 for i in range(1, len(x))]
    s = s2 = 0.0
    for i in range(1, len(x)):
        s += r[i]
        s2 += r[i] * r[i]
        if i > n:
            s -= r[i - n]
            s2 -= r[i - n] * r[i - n]
        if i >= n:
            mean = s / n
            var = max(s2 / n - mean * mean, 0.0) * n / (n - 1)
            out[i] = math.sqrt(var) * math.sqrt(periods_per_year)
    return out


def atr(h, l, c, n=14):
    """Average True Range nach Wilder."""
    out = [None] * len(c)
    if len(c) < n + 1:
        return out
    tr = [h[0] - l[0]] + [max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1])) for i in range(1, len(c))]
    a = sum(tr[1:n + 1]) / n
    out[n] = a
    for i in range(n + 1, len(c)):
        a = (a * (n - 1) + tr[i]) / n
        out[i] = a
    return out


def rsi(c, n=14):
    """RSI nach Wilder."""
    out = [None] * len(c)
    if len(c) <= n:
        return out
    up = dn = 0.0
    for i in range(1, n + 1):
        d = c[i] - c[i - 1]
        up += max(d, 0.0)
        dn += max(-d, 0.0)
    au, ad = up / n, dn / n
    out[n] = 100.0 if ad == 0 else 100.0 - 100.0 / (1.0 + au / ad)
    for i in range(n + 1, len(c)):
        d = c[i] - c[i - 1]
        au = (au * (n - 1) + max(d, 0.0)) / n
        ad = (ad * (n - 1) + max(-d, 0.0)) / n
        out[i] = 100.0 if ad == 0 else 100.0 - 100.0 / (1.0 + au / ad)
    return out


def ichimoku(h, l, c, tenkan=9, kijun=26, senkou=52, disp=26):
    """Ichimoku wie im alten Bot: Wolke unter der heutigen Kerze = vor `disp` Kerzen berechnet."""
    def mid(n):
        hi, lo = rolling_max(h, n), rolling_min(l, n)
        return [None if a is None else (a + b) / 2.0 for a, b in zip(hi, lo)]

    tk, kj, sb_now = mid(tenkan), mid(kijun), mid(senkou)
    sa_now = [None if a is None or b is None else (a + b) / 2.0 for a, b in zip(tk, kj)]
    sa, sb = shift(sa_now, disp), shift(sb_now, disp)
    top = [None if a is None or b is None else max(a, b) for a, b in zip(sa, sb)]
    c_back = shift(c, disp)
    chikou_ok = [None if b is None else a > b for a, b in zip(c, c_back)]
    return {"tenkan": tk, "kijun": kj, "cloud_top": top, "chikou_ok": chikou_ok}
