"""Runde 3: Was steckt hinter Goldbots, die fast jeden Tag ein Plus zeigen? Nachbau eines Rasterbots mit Nachkaufen.

Regel: Es ist immer eine Kaufposition offen. Faellt Gold um ABSTAND, wird nachgekauft (FAKTOR = um wie viel groesser jeder
Nachkauf ist). Steigt der Kurs ZIEL ueber den Durchschnittspreis, wird alles mit Gewinn verkauft und neu begonnen.
Es gibt keinen Stopp. Absturz = der Broker schliesst zwangsweise, weil weniger als 50 % der Sicherheitsleistung uebrig sind.
Hebel 20 ist die Grenze fuer Gold in der EU, 500 bieten Broker ausserhalb der EU an.

Teil 1: 36 Einstellungen, je 60 zufaellige Startzeitpunkte (fester Startwert), ein Jahr, 15-Minuten-Kerzen von PAXG, ohne Zinsen.
Teil 2: Die vier ruhigsten Einstellungen (Hebel 20, kein Vergroessern) mit dem Goldpreis seit 2001 (Gold-Future von Yahoo,
        Tageskerzen), Start in jedem Jahr von 2001 bis 2020, Laufzeit bis heute, 4 % Zinsen pro Jahr auf die Position (Annahme).

Braucht numpy.  Aufruf im Hauptordner:  python -m forschung.rasterbot   (vorher: python -m forschung.gold_daytrading)
"""
import json
import os
import time
import urllib.request
from multiprocessing import Pool

import numpy as np

from bot import data

CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache")
DAY, YEAR, STARTS, SPREAD, YEAR_MS = 96, 365, 60, 0.0001, 365.25 * 86_400_000
_bars = {}


def bars(kind):
    """(Zeit, Eroeffnung, Hoch, Tief, Schluss) der 15-Minuten-Kerzen von PAXG oder der Tageskerzen des Gold-Futures."""
    if kind not in _bars:
        if kind == "15m":
            rows = [b[:5] for b in data.load_cache(CACHE, "15m", "PAXG")]
        else:
            r = json.load(open(gold_file()))["chart"]["result"][0]
            q = r["indicators"]["quote"][0]
            rows = [(t * 1000, *x) for t, *x in zip(r["timestamp"], q["open"], q["high"], q["low"], q["close"]) if None not in x]
        _bars[kind] = [np.array(x, float) for x in zip(*rows)]
    return _bars[kind]


def gold_file():
    path = os.path.join(CACHE, "gold_tag.json")
    if not os.path.exists(path):
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/GC=F?period1=946684800&period2={int(time.time())}&interval=1d"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r:
            open(path, "wb").write(r.read())
    return path


def run(B, i0, i1, size, step, goal, factor, lev, interest=0.0, every=1):
    """Ein Konto mit 1 Euro ab Kerze i0. Liefert (Kerze des Absturzes oder None, Endwert, groesster Rueckgang, Kontostaende).

    Weg in der Kerze: bei steigender Kerze erst zum Tief, dann zum Hoch, bei fallender umgekehrt, danach zum Schluss."""
    T, O, H, L, C = B

    def first(price):
        lot = size * cash / price
        return price, lot, lot * price * (1 + SPREAD), lot * factor

    cash, peak, worst, values = 1.0, 1.0, 0.0, [1.0]
    last, qty, cost, nxt = first(C[i0])
    keep = 1 - 0.5 / lev                                                       # Zwangsschliessung bei 50 % der Sicherheit
    for i in range(i0 + 1, i1):
        if interest:
            cash -= qty * C[i - 1] * interest * (T[i] - T[i - 1]) / YEAR_MS
        for price in ((L[i], H[i], C[i]) if C[i] >= O[i] else (H[i], L[i], C[i])):
            while price >= cost / qty * (1 + goal):                            # Ziel: alles verkaufen, neu anfangen
                goal_price = cost / qty * (1 + goal)
                cash += qty * goal_price * (1 - SPREAD) - cost
                last, qty, cost, nxt = first(goal_price)
            while True:
                forced, level = (cost - cash) / (qty * keep), last * (1 - step)
                if price <= forced and forced >= level:
                    left = cash + qty * forced - cost
                    return i, left, min(worst, left / peak - 1), values
                if price > level:
                    break
                last = level                                                   # nachkaufen, solange Sicherheit frei ist
                if (qty + nxt) * level / lev <= cash + qty * level - cost:
                    qty, cost, nxt = qty + nxt, cost + nxt * level * (1 + SPREAD), nxt * factor
            now = cash + qty * price - cost
            worst = min(worst, now / peak - 1)
        peak = max(peak, now)
        if (i - i0) % every == 0:
            values.append(now)
    return None, now, worst, values


def one_year(p):
    B = bars("15m")
    starts = np.sort(np.random.default_rng(7).integers(0, len(B[0]) - YEAR * DAY, STARTS))
    res = [(int(i), *run(B, int(i), int(i) + YEAR * DAY, *p, every=DAY)) for i in starts]
    d = np.concatenate([np.array(r[4][1:]) / np.array(r[4][:-1]) - 1 for r in res if len(r[4]) > 1] or [np.zeros(1)])
    crash, end = [(r[1] - r[0]) / DAY for r in res if r[1] is not None], np.array([r[2] for r in res])
    return {"size": p[0], "step": p[1], "goal": p[2], "factor": p[3], "lev": p[4], "plus_days": float(np.mean(d > 0)),
            "median_day": float(np.median(d)), "crashed": len(crash) / len(res),
            "crash_days": float(np.median(crash)) if crash else None, "end_median": float(np.median(end)),
            "worst_median": float(np.median([r[3] for r in res])),
            "below_start": float(np.mean(end < 1)), "lost_half": float(np.mean(end < 0.5))}


def since_2001(job):
    year, interest, p = job
    B = bars("1d")
    i0 = int(np.searchsorted(B[0], time.mktime((year, 1, 1, 0, 0, 0, 0, 0, 0)) * 1000))
    i, end, worst, _ = run(B, i0, len(B[0]), *p, interest=interest)
    return {"year": year, "interest": interest, "size": p[0], "step": p[1], "end": float(end), "worst": float(worst),
            "crash": None if i is None else time.strftime("%Y-%m-%d", time.gmtime(B[0][i] / 1000))}


def main():
    pairs = ((0.003, 0.003), (0.01, 0.005))
    grid = [(size, step, goal, factor, lev) for lev in (500, 20) for size in (0.1, 0.3, 1.0)
            for step, goal in pairs for factor in (1.0, 1.5, 2.0)]
    quiet = [(size, step, goal, 1.0, 20) for size in (0.1, 0.3) for step, goal in pairs]
    gold_file()
    with Pool(min(6, os.cpu_count() or 1)) as pool:
        out = pool.map(one_year, grid, chunksize=1)
        old = pool.map(since_2001, [(y, z, p) for z in (0.04, 0.0) for y in range(2001, 2021) for p in quiet], chunksize=4)
    for r in sorted(out, key=lambda r: -r["plus_days"]):
        print(f"Hebel {r['lev']:3d} Groesse {r['size']:.1f} Abstand {r['step']:.1%} Faktor {r['factor']:.1f} | Plus-Tage {r['plus_days']:.0%}, "
              f"mittlerer Tag {r['median_day']:+.2%} | im 1. Jahr abgestuerzt {r['crashed']:.0%} | Ende im Mittel {r['end_median']:.2f}, "
              f"Rueckgang im Mittel {r['worst_median']:.0%}, unter Startgeld {r['below_start']:.0%}, mehr als halbiert {r['lost_half']:.0%}")
    top = [r for r in out if r["plus_days"] >= 0.75]
    print(f"mindestens 75 % Plus-Tage: {len(top)} von {len(out)} Einstellungen, abgestuerzt {np.mean([r['crashed'] for r in top]):.0%}, "
          f"mehr als halbiert {np.mean([r['lost_half'] for r in top]):.0%}, unter Startgeld {np.mean([r['below_start'] for r in top]):.0%}, "
          f"Tage bis zum Absturz {np.median([r['crash_days'] for r in top]):.0f}")
    for z in (0.04, 0.0):
        part = [r for r in old if r["interest"] == z]
        print(f"ruhige Raster seit 2001, {z:.0%} Zinsen: {sum(r['crash'] is not None for r in part)} von {len(part)} abgestuerzt, "
              f"am Ende unter Startgeld {sum(r['end'] < 1 for r in part)}, mehr als halbiert {sum(r['end'] < .5 for r in part)}; "
              f"Abstuerze nach Jahr: { {y: sum((r['crash'] or '')[:4] == y for r in part) for y in sorted({r['crash'][:4] for r in part if r['crash']})} }")
        for r in part:
            if r["crash"] is None:
                print("   ueberlebt:", r)
    with open(os.path.join(CACHE, "rasterbot.json"), "w", encoding="utf-8") as f:
        json.dump({"one_year": out, "since_2001": old}, f)


if __name__ == "__main__":
    main()
