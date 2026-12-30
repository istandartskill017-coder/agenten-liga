"""Geht auf Kraken noch mehr? Mehr Coins zur Auswahl, andere Aufteilung, mehr Einsatz, billigere Orders.

    python forschung/kraken_test.py      # vorher
    python forschung/kraken_mehr.py      # rund 5 Minuten, 4 Prozesse -> .cache/maxbot/mehr.json

Der Bot waehlt aus den 200 groessten Coins, davon gibt es auf Kraken nur 87. Hier waehlt er zum Vergleich aus 300 oder 400.
Entschieden wird nur mit den Jahren bis Ende 2024 (Zeile mit dem besten Sharpe), 2025 und 2026 zeigen, ob es haelt.
"""
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402
from multiprocessing import Pool  # noqa: E402

from forschung import kraken_test as kt, maxbot_test as mt  # noqa: E402
from maxbot import daten, kern, kraken  # noqa: E402
from maxbot.daten import DAY, day_text  # noqa: E402

OUT = os.path.join(mt.CACHE, "mehr.json")
HEUTE = kern.MODELLE
TOEPFE = {200: HEUTE, 300: ((300, 3, 0), (100, 3, 0), (300, 3, 1), (300, 7, 0)), 400: ((400, 3, 0), (100, 3, 0), (400, 3, 1), (400, 7, 0))}


def noten(modell):
    kern.MODELLE = (modell,)
    return mt.modell_lauf(0)[0]


def main():
    t0 = time.time()
    neu = sorted({m for n in (300, 400) for m in TOEPFE[n]})
    with Pool(4) as p:
        S = dict(zip(neu, p.map(noten, neu, chunksize=1)))
    T, names, A, _ = daten.load()
    D = kern.bereit(T, names, A, daten.known_coins())
    H, tage, ende = kt.historie(D), list(range(len(D.T))), day_text(D.T[-1] + DAY)
    nur, K, ruhig, leer = kraken.handelbar(H.mark, H.menge, D.kurs), kt.markt(D, H), kt.ruhig_spalten(D, T, names, A), np.zeros((len(D.T), 2))
    E = {200: np.load(os.path.join(mt.CACHE, "noten.npz"))["E"]}
    for n in (300, 400):
        E[n] = sum(S[m] for m in TOEPFE[n]) / 4 * kern.auswahl(D, n)
    zeit = ((kt.START, kt.SIEGEL), (kt.SIEGEL, ende))

    def depot(n, je):
        kern.MODELLE = TOEPFE[n]
        w = kraken.WETTEN * np.column_stack([mt.verteilt(kern.tagesdepot(D, tage, E[n], je, nur)), leer]) + kraken.RUHIG * ruhig
        kern.MODELLE = HEUTE
        return mt.spaeter(w) / 4
    rechne = lambda W, hebel=4.0, kosten=kern.KOSTEN: [{k: r[k] for k in ("year", "low", "sharpe", "years", "pleite")} for r in (mt.zahlen(*mt.lauf(K, W, a, b, hebel, kosten)) for a, b in zeit)]
    f = lambda r: "PLEITE" if r["pleite"] else f"{r['year']:+5.0%} tief {r['low']:.0%} Sharpe {r['sharpe']:.2f} " + " ".join(f"{y} {v:+.0%}" for y, v in r["years"].items())
    out = {"ende": ende, "auswahl": [], "einsatz": [], "kosten": []}
    for n in TOEPFE:
        coins = int((kern.auswahl(D, n) & nur)[-1].sum())
        for je in (6, 8, 10, 12):
            W = depot(n, je)
            out["auswahl"].append([n, coins, je] + rechne(W) + rechne(W, kosten=0.0025))
            print(f"aus {n} ({coins} auf Kraken), {je:2d} je Seite: " + " | ".join(map(f, out["auswahl"][-1][3:5])) + f" | Kosten 0,25 %: {out['auswahl'][-1][5]['year']:+.0%}, {out['auswahl'][-1][6]['year']:+.0%}")
    W = depot(200, kraken.SEITE)
    for x in (1 / 3, 2 / 3, 1, 4 / 3, 5 / 3, 2, 8 / 3):
        out["einsatz"].append([x] + rechne(W, 4 * x))
        print(f"Einsatz {3 * x:.0f}-fach: " + " | ".join(map(f, out["einsatz"][-1][1:])))
    for k in (0.0005, 0.0010, 0.0015):
        out["kosten"].append([k] + rechne(W, kosten=k))
        print(f"Kosten {k:.2%}: " + " | ".join(map(f, out["kosten"][-1][1:])))
    json.dump(out, open(OUT, "w"))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
