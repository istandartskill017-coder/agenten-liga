"""Runde 3: Bringt Gold-Daytrading etwas? Neun verbreitete Regeln auf 15-Minuten-Kerzen von PAXG (Gold-Coin).

Alle Werte sind vor dem Lauf festgelegt. Einstieg zur Eroeffnung der naechsten Kerze, Kauf und Leerverkauf, ohne Hebel.
Liegen Stopp und Ziel in derselben Kerze, zaehlt der Stopp (vorsichtig gerechnet). Kosten je Seite: 0,01 % (billiger
CFD-Broker) und 0,05 % (billige Krypto-Boerse). Zinsen fuer Positionen ueber Nacht sind NICHT eingerechnet.

Braucht numpy (nur lokal, die Liga selbst nicht).  Aufruf im Hauptordner:  python -m forschung.gold_daytrading
"""
import calendar
import json
import os
import time

import numpy as np

from bot import data

CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache")
SPLIT = calendar.timegm((2024, 1, 1, 0, 0, 0)) * 1000
COSTS = (0.0001, 0.0005)


def load():
    data.INTERVAL_MS["15m"] = 900_000
    bars = data.update_cache(CACHE, "15m", "PAXG", calendar.timegm((2020, 8, 1, 0, 0, 0)) * 1000)
    return [np.array(x, float) for x in zip(*[b[:5] for b in bars])]


def sma(x, n):
    s, out = np.cumsum(np.insert(x, 0, 0.0)), np.full(len(x), np.nan)
    out[n - 1:] = (s[n:] - s[:-n]) / n
    return out


def ema(x, n):
    k, out = 2 / (n + 1), np.empty(len(x))
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = out[i - 1] + k * (x[i] - out[i - 1])
    return out


def rsi(x, n):
    d = np.diff(x, prepend=x[0])
    up = dn = 0.0
    out = np.empty(len(x))
    for i, v in enumerate(d):
        up, dn = (up * (n - 1) + max(v, 0)) / n, (dn * (n - 1) + max(-v, 0)) / n
        out[i] = 100 - 100 / (1 + up / max(dn, 1e-12))
    return out


class Market:
    def __init__(self, T, O, H, L, C):
        self.T, self.O, self.H, self.L, self.C, self.n = T.astype(np.int64), O, H, L, C, len(C)
        self.tod, self.day = (self.T // 60_000) % 1440, self.T // 86_400_000
        self.wd = (self.day + 3) % 7                       # 0 = Montag
        pc = np.roll(C, 1)
        pc[0] = C[0]
        self.atr = sma(np.maximum(H - L, np.maximum(abs(H - pc), abs(L - pc))), 14)

    def trades(self, sig, stop, target, max_bars, end_tod=None):
        """sig[i] = +1/-1 am Schluss von Kerze i; stop/target = Abstand im Preis. Liefert [(zeit, rendite)]."""
        O, H, L, C, out, i = self.O, self.H, self.L, self.C, [], 0
        while i < self.n - 1:
            s = sig[i]
            if s == 0 or np.isnan(stop[i]):
                i += 1
                continue
            entry = O[i + 1]
            st, tg, j, x = entry - s * stop[i], entry + s * target[i], i + 1, None
            while j < self.n:
                if (s > 0 and L[j] <= st) or (s < 0 and H[j] >= st):
                    x = min(st, O[j]) if s > 0 else max(st, O[j])
                elif (s > 0 and H[j] >= tg) or (s < 0 and L[j] <= tg):
                    x = tg
                elif j - i >= max_bars or (end_tod is not None and self.tod[j] >= end_tod):
                    x = C[j]
                if x is not None:
                    break
                j += 1
            j = min(j, self.n - 1)
            out.append((int(self.T[i + 1]), s * ((C[j] if x is None else x) / entry - 1)))
            i = j
        return out

    def range_break(self, start, end, last, mult, close):
        """Ausbruch aus der Spanne zwischen start und end (Minuten seit 00:00 UTC), ein Trade pro Werktag."""
        sig, stop, tgt = np.zeros(self.n, int), np.full(self.n, np.nan), np.full(self.n, np.nan)
        cur, hi, lo, done = -1, None, None, True
        for i in range(self.n):
            if self.day[i] != cur:
                cur, hi, lo, done = self.day[i], None, None, self.wd[i] >= 5
            if start <= self.tod[i] < end:
                hi = self.H[i] if hi is None else max(hi, self.H[i])
                lo = self.L[i] if lo is None else min(lo, self.L[i])
            elif not done and hi is not None and end <= self.tod[i] < last:
                if self.C[i] > hi:
                    sig[i], stop[i], tgt[i], done = 1, self.C[i] - lo, mult * (hi - lo), True
                elif self.C[i] < lo:
                    sig[i], stop[i], tgt[i], done = -1, hi - self.C[i], mult * (hi - lo), True
        return self.trades(sig, stop, tgt, 96, close)


def rules(m):
    C, atr, n, far = m.C, m.atr, m.n, np.full(m.n, 1e9)
    yield "Londoner Ausbruch (Spanne 0 bis 7 Uhr)", m.range_break(0, 420, 720, 1.0, 1200)
    yield "New Yorker Ausbruch (Spanne 13:30 bis 14:30 Uhr)", m.range_break(810, 870, 1020, 2.0, 1200)
    fast, slow, trend = ema(C, 9), ema(C, 21), ema(C, 200)
    above = fast > slow
    was = np.roll(above, 1)
    sig = np.where(above & ~was & (C > trend), 1, np.where(~above & was & (C < trend), -1, 0))
    sig[:200] = 0
    yield "Durchschnitte 9/21 kreuzen sich, Ziel 2:1", m.trades(sig, 1.5 * atr, 3 * atr, 96)
    r = rsi(C, 14)
    pr = np.roll(r, 1)
    sig = np.where((pr < 30) & (r >= 30), 1, np.where((pr > 70) & (r <= 70), -1, 0))
    sig[:200] = 0
    yield "RSI-Umkehr bei 30/70, Ziel 1:1", m.trades(sig, 2 * atr, 2 * atr, 96)
    mid = sma(C, 20)
    sd = np.sqrt(np.maximum(sma(C * C, 20) - mid * mid, 0))
    z = (C - mid) / np.where(sd == 0, np.nan, sd)
    sig = np.where(z < -2, 1, np.where(z > 2, -1, 0))
    sig[:200] = 0
    yield "Bollinger-Umkehr, Ziel 1:1", m.trades(sig, 2 * atr, 2 * atr, 48)
    hh = np.array([m.H[max(0, i - 4):i].max() if i else m.H[0] for i in range(n)])
    ll = np.array([m.L[max(0, i - 4):i].min() if i else m.L[0] for i in range(n)])
    sig = np.where(C > hh, 1, np.where(C < ll, -1, 0))
    sig[:200] = 0
    yield "Scalping: Ausbruch, 0,2 % Stopp und 0,2 % Ziel", m.trades(sig, 0.002 * C, 0.002 * C, 96)
    opens, cur = np.empty(n), -1
    for i in range(n):
        if m.day[i] != cur:
            cur, o = m.day[i], m.O[i]
        opens[i] = o
    sig = np.where((m.tod == 855) & (m.wd < 5), np.sign(C - opens), 0).astype(int)
    yield "Tagesrichtung ab 14:30 Uhr mitgehen", m.trades(sig, 3 * atr, far, 96, 1200)
    yield "Nur tagsüber halten (7 bis 20 Uhr)", m.trades(np.where((m.tod == 405) & (m.wd < 5), 1, 0), far, far, 52)
    yield "Nur über Nacht halten (20 bis 7 Uhr)", m.trades(np.where((m.tod == 1185) & (m.wd < 5), 1, 0), far, far, 44)


def main():
    m = Market(*load())
    years, out = (m.T[-1] - m.T[0]) / (365.25 * 86_400_000), []
    for name, tr in rules(m):
        t, r = np.array([x[0] for x in tr]), np.array([x[1] for x in tr])
        row = {"name": name, "per_year": len(r) / years, "hits": float(np.mean(r > 0))}
        for c in COSTS:
            net = r - 2 * c
            eq = np.cumprod(1 + net)
            row[f"{c:.4f}"] = {"total": float(eq[-1] - 1), "dd": float((eq / np.maximum.accumulate(eq) - 1).min()),
                               "before": float(np.prod(1 + net[t < SPLIT]) - 1), "after": float(np.prod(1 + net[t >= SPLIT]) - 1)}
        out.append(row)
        a, b = row["0.0001"], row["0.0005"]
        print(f"{name:52s} {row['per_year']:5.0f}/Jahr Treffer {row['hits']:.0%} | billig {a['total']:+.0%} "
              f"(bis 2023 {a['before']:+.0%}, ab 2024 {a['after']:+.0%}, Rueckgang {a['dd']:.0%}) | 0,05 % {b['total']:+.0%}", flush=True)
    with open(os.path.join(CACHE, "gold_daytrading.json"), "w", encoding="utf-8") as f:
        json.dump({"start": int(m.T[0]), "end": int(m.T[-1]), "hold": float(m.C[-1] / m.C[0] - 1), "generated": int(time.time()),
                   "rules": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
