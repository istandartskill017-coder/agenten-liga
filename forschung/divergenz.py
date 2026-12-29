"""Runde 4: Bringt die Regel des Trading-WM-Siegers etwas, wenn man sie einem Programm gibt?

David Trullas Vila hat bei der "World Cup Trading Championship" sechs Quartale in Folge gewonnen (Futures, 2025 und 2026). Seine Regel, so
wie sie oeffentlich beschrieben ist (https://www.binance.com/en/square/post/382028636347244): Der Kurs macht ein neues Hoch, der MACD (ein Schwung-Anzeiger) macht aber keines mehr. Dann laeuft die Bewegung
aus, und der Kurs holt oft zwei Drittel davon zurueck. Umgekehrt genauso bei neuen Tiefs. Er entscheidet dabei selbst, was er
handelt. Hier wird nur die Regel getestet, nicht der Haendler.

Nachbau: neues Hoch der letzten `look` Kerzen, MACD (12/26) dabei tiefer als bei einem frueheren Hoch in diesem Zeitraum, Einstieg,
sobald der MACD unter seine Signallinie faellt (hoechstens 6 Kerzen spaeter). Stopp knapp ueber dem Hoch, Ziel zwei Drittel der
Bewegung. Liegen beide in einer Kerze, zaehlt der Stopp. Alle Werte vor dem Lauf festgelegt.

Braucht numpy.  Aufruf im Hauptordner:  python -m forschung.divergenz   (laedt beim ersten Mal rund 10 Minuten lang Kurse)
"""
import calendar
import json
import os
from multiprocessing import Pool

import numpy as np

from bot import data
from forschung.gold_daytrading import CACHE, SPLIT, Market, ema, rsi

SINCE = calendar.timegm((2020, 8, 28, 0, 0, 0)) * 1000
COSTS = (0.0, 0.0001, 0.0005)
FUTURE = "https://query1.finance.yahoo.com/v8/finance/chart/{}?interval=1h&range=730d"


def load(market):
    """Spalten T O H L C. Vom Nasdaq-Future gibt es nur die Stundenkerzen der letzten zwei Jahre."""
    if market in ("PAXG", "BTC"):
        data.INTERVAL_MS["15m"] = 900_000
        rows = [b[:5] for b in data.update_cache(CACHE, "15m", market, SINCE)]
        return [np.array(x, float) for x in zip(*rows)]
    d = data._get_json(FUTURE.format(market))["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    rows = [(t * 1000, o, h, l, c) for t, o, h, l, c in zip(d["timestamp"], q["open"], q["high"], q["low"], q["close"]) if None not in (o, h, l, c)]
    return [np.array(x, float) for x in zip(*rows)]


def coarser(cols, n):
    """Je n Kerzen zu einer zusammenfassen."""
    T, O, H, L, C = cols
    k = len(T) // n * n
    return [T[:k:n], O[:k:n], H[:k].reshape(-1, n).max(1), L[:k].reshape(-1, n).min(1), C[n - 1:k:n]]


def signals(m, look, with_rsi):
    line = ema(m.C, 12) - ema(m.C, 26)
    trigger, strength = ema(line, 9), rsi(m.C, 14)
    sig, stop, target = np.zeros(m.n, int), np.full(m.n, np.nan), np.full(m.n, np.nan)
    found = {1: None, -1: None}                              # letzte Divergenz je Richtung: (Kerze, Wendepunkt, Ziel)
    for i in range(max(200, look), m.n):
        a = i - look
        for s, new, old_line, old_rsi in ((-1, m.H[i] >= m.H[a:i].max(), line[a:i - 5].max(), strength[a:i - 5].max()),
                                          (1, m.L[i] <= m.L[a:i].min(), line[a:i - 5].min(), strength[a:i - 5].min())):
            if new:                                          # neues Hoch (s = -1) oder Tief (s = 1)
                weaker = line[i] < old_line if s < 0 else line[i] > old_line
                weaker_rsi = strength[i] < old_rsi if s < 0 else strength[i] > old_rsi
                start = m.L[a:i].min() if s < 0 else m.H[a:i].max()
                tip = m.H[i] if s < 0 else m.L[i]
                found[s] = (i, tip, tip + (start - tip) * 2 / 3) if weaker and (weaker_rsi or not with_rsi) else None
            f = found[s]
            if f and i - f[0] <= 6 and (line[i] - trigger[i]) * s > 0:
                risk, gain = (m.C[i] - f[1]) * s + 0.25 * m.atr[i], (f[2] - m.C[i]) * s
                if risk > 0 and gain > risk:                 # nur wenn mehr zu holen als zu verlieren ist
                    sig[i], stop[i], target[i] = s, risk, gain
                found[s] = None
    return sig, stop, target


def one(job):
    market, label, cols, minutes, look, with_rsi = job
    m = Market(*cols)
    tr = m.trades(*signals(m, look, with_rsi), 4 * look)
    t, r = np.array([x[0] for x in tr]), np.array([x[1] for x in tr])
    years = (m.T[-1] - m.T[0]) / (365.25 * 86_400_000)
    row = {"market": label, "minutes": minutes, "look": look, "rsi": with_rsi, "years": years, "trades": len(r), "hits": float(np.mean(r > 0)),
           "mean": float(r.mean()), "t": float(r.mean() / r.std() * len(r) ** 0.5), "before": float(r[t < SPLIT].mean()) if (t < SPLIT).any() else None,
           "after": float(r[t >= SPLIT].mean())}
    for c in COSTS:
        eq = np.cumprod(1 + r - 2 * c)
        row[f"{c:.4f}"] = {"total": float(eq[-1] - 1), "dd": float((eq / np.maximum.accumulate(eq) - 1).min())}
    return row


def main():
    jobs = []
    for market, label, base, steps in (("PAXG", "Gold", 15, (1, 4, 16)), ("BTC", "Bitcoin", 15, (1, 4, 16)), ("NQ%3DF", "Nasdaq-Future", 60, (1, 4))):
        cols = load(market)
        for n in steps:
            c = coarser(cols, n) if n > 1 else cols
            jobs += [(market, label, c, base * n, look, with_rsi) for look in (50, 100) for with_rsi in (False, True)]
    with Pool(6) as pool:
        out = pool.map(one, jobs, chunksize=1)
    for r in out:
        half = "" if r["before"] is None else f"bis 2023 {r['before']:+.3%}, ab 2024 {r['after']:+.3%}"
        print(f"{r['market']:14s} {r['minutes']:4d} min, {r['look']:3d} Kerzen, {'mit RSI ' if r['rsi'] else 'ohne RSI'} | {r['trades']:5d} Trades in {r['years']:.1f} J, Treffer {r['hits']:.0%}, "
              f"je Trade {r['mean']:+.3%} (t={r['t']:+.1f}; {half}) | ohne Kosten {r['0.0000']['total']:+.0%}, 0,01 % {r['0.0001']['total']:+.0%} (tief {r['0.0001']['dd']:.0%}), 0,05 % {r['0.0005']['total']:+.0%}")
    json.dump(out, open(os.path.join(CACHE, "max", "divergenz.json"), "w"))


if __name__ == "__main__":
    main()
