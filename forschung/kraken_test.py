"""Was bleibt vom Maximum-Bot uebrig, wenn er nur handeln darf, was die Boerse Kraken Kunden in der EU anbietet?

    python forschung/maxbot_test.py       # vorher: Noten aller Coins -> .cache/maxbot/noten.npz
    python forschung/kraken_test.py       # rund 1 Minute -> .cache/maxbot/kraken.json

Gerechnet wird mit den Kursen, Zinsen und Handelstagen von Kraken, auch fuer die vielen Kontrakte, die dort inzwischen
geloescht sind. Zinsen gibt es bei Kraken nur fuer das letzte Jahr, davor gelten die von Binance. Die Zahl der Coins je
Seite wurde nur mit Daten bis Ende 2024 gewaehlt.
"""
import json
import os
import sys
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

from bot import data  # noqa: E402
from forschung import maxbot_test as mt  # noqa: E402
from maxbot import daten, kern, kraken  # noqa: E402
from maxbot.daten import DAY, day_ms, day_text  # noqa: E402

HISTORIE, OUT = os.path.join(mt.CACHE, "kraken.npz"), os.path.join(mt.CACHE, "kraken.json")
START, SIEGEL = "2022-07-01", "2025-01-01"                       # vorher gab es auf Kraken zu wenige Coins
ZINS_GOLD = 0.094                                                # im Jahr, gemessen auf Kraken seit Dezember 2025


def historie(D, say=print):
    """Tageskerzen und Zinsen aller Kraken-Kontrakte, passend zu den Spalten von D. Wird zwischengespeichert."""
    if os.path.exists(HISTORIE):
        z = np.load(HISTORIE)
        if z["T"][-1] == D.T[-1] and list(z["syms"]) == D.syms:
            return types.SimpleNamespace(**{k: z[k] for k in z.files})
    t0, form = time.time(), (len(D.T), len(D.syms))
    K = {k: np.full(form, np.nan) for k in ("mark", "hoch", "tief", "menge", "zins")}
    namen = sorted({kraken.kontrakt(s) for s in D.syms if s.isascii()})

    def hol(s):
        mark = kraken.kerzen(s, "mark", D.T[0])
        if not mark:
            return s, None
        return s, (mark, kraken.kerzen(s, "trade", D.T[0]), kraken.zinsen(s))
    with ThreadPoolExecutor(12) as ex:
        alles = dict(ex.map(hol, namen))
    for j, s in enumerate(D.syms):
        if not alles.get(kraken.kontrakt(s)):
            continue
        mark, handel, zins = alles[kraken.kontrakt(s)]
        for i, t in enumerate(map(int, D.T)):
            if t in mark:
                K["hoch"][i, j], K["tief"][i, j], K["mark"][i, j], _ = mark[t]
                K["menge"][i, j] = handel.get(t, (0, 0, 0, 0))[3]
            if t in zins:
                K["zins"][i, j] = zins[t]
    np.savez_compressed(HISTORIE, T=D.T, syms=np.array(D.syms), **K)
    say(f"{sum(v is not None for v in alles.values())} Kontrakte von Kraken geladen, {time.time() - t0:.0f} s")
    return types.SimpleNamespace(T=D.T, syms=D.syms, **K)


def markt(D, H):
    """Alles, was die Abrechnung braucht, mit Kraken-Kursen. Zwei Spalten mehr: Gold und Nasdaq-100."""
    n, m = D.tr.shape
    danach = lambda x: np.vstack([x[1:], np.full((1, m), np.nan)])
    # Nur Tage, an denen der Preis zum Coin passt: sonst gilt die Bewegung bei Binance
    da = np.abs(np.min([np.abs(np.nan_to_num(np.log(H.mark / D.kurs) - np.log(f), nan=99)) for f in (1, 1e-3, 1e-6)], 0)) < 0.06
    beide = da & np.vstack([da[1:], np.zeros((1, m), bool)])
    nxt = np.where(beide, danach(H.mark) / H.mark - 1, D.nxt)
    zins = np.where(np.isfinite(danach(H.zins)) & beide, danach(H.zins), D.pay)
    lo, hi = (np.where(beide, danach(x) / H.mark - 1, y) for x, y in ((H.tief, D.lo), (H.hoch, D.hi)))
    neu = []
    for coin, kosten in (("PAXG", ZINS_GOLD / 365), ("QQQ", 0.0)):
        c = {int(b[0]): b[4] for b in data.load_cache(os.path.join(ROOT, ".cache"), "1d", coin)}
        x = np.array([c.get(int(t), np.nan) for t in D.T])
        x = x[np.maximum.accumulate(np.where(np.isfinite(x), np.arange(n), 0))]        # Wochenende: Kurs steht
        r = np.nan_to_num(np.append(x[1:] / x[:-1] - 1, 0))
        neu.append((r, r - kosten))
    dazu = lambda a, k: np.column_stack([np.nan_to_num(a)] + [v[k] for v in neu])
    return types.SimpleNamespace(T=D.T, nxt=dazu(nxt, 0), tr=dazu(nxt - zins, 1), lo=dazu(lo, 0), hi=dazu(hi, 0))


def ruhig_spalten(D, T, names, A):
    """Der ruhige Teil fuer jeden Tag, als Anteile je Spalte (Coins, Gold, Nasdaq)."""
    erste = {s: len(D.syms) - 1 - D.syms[::-1].index(s) for s in kraken.GROSSE}
    W = np.zeros((len(T), len(D.syms) + 2))
    W[:, -2:] = 1 / 3
    j = [names.index(s) for s in kraken.GROSSE]
    for t in range(100, len(T)):
        for s, x in kraken.grosse_coins(T, A[3][:, j], A[4][:, j], t).items():
            W[t, erste[s]] = x / 3
    return W


def main():
    t0 = time.time()
    T, names, A, _ = daten.load()
    D = kern.bereit(T, names, A, daten.known_coins())
    z = np.load(os.path.join(mt.CACHE, "noten.npz"))
    assert list(z["syms"]) == D.syms and len(z["T"]) == len(D.T), "zuerst forschung/maxbot_test.py laufen lassen"
    H = historie(D)
    nur = kraken.handelbar(H.mark, H.menge, D.kurs)
    days, topf = list(range(len(D.T))), kern.auswahl(D, 200) & nur
    K, ruhig = markt(D, H), ruhig_spalten(D, T, names, A)
    leer = np.zeros((len(T), 2))
    wette = lambda je=kraken.SEITE: np.column_stack([mt.verteilt(kern.tagesdepot(D, days, z["E"], je, nur)), leer])
    voll = kraken.WETTEN + kraken.RUHIG
    W = (kraken.WETTEN * wette() + kraken.RUHIG * ruhig) / voll  # Summe hoechstens 1, der Hebel kommt beim Abrechnen dazu
    ende = day_text(D.T[-1] + DAY)
    zeit = {"bekannt": (START, SIEGEL), "unbekannt": (SIEGEL, ende)}
    rechne = lambda W, hebel, kosten=kern.KOSTEN, tage=1: [mt.zahlen(*mt.lauf(K, mt.spaeter(W, tage), a, b, hebel, kosten)) for a, b in zeit.values()]
    out = {"ende": ende, "topf": {d: int(topf[kern.index(D, day_ms(d))].sum()) for d in ("2022-12-31", "2023-12-31", "2024-12-31", "2025-12-31", day_text(D.T[-1]))},
           "stufen": [[s] + rechne(W, voll * s / 3) for s in (1, 2, 3)], "proben": [], "seite": [], "jahre": {}}
    for je in (5, 8, 10, 15):
        out["seite"].append([je] + rechne(wette(je), 1))
    w = wette()
    for name, x, h, k, d in (("volle Stufe, so wie sie laufen würde", W, voll, 0.0015, 1), ("sofort gehandelt statt einen Tag später", W, voll, 0.0015, 0),
                             ("drei Tage zu spät gehandelt", W, voll, 0.0015, 3), ("Kosten 0,25 % je Order", W, voll, 0.0025, 1), ("Kosten 0,40 % je Order", W, voll, 0.0040, 1),
                             ("nur die Wetten, 3-fach", w, 3, 0.0015, 1), ("nur der ruhige Teil", ruhig, 1, 0.0015, 1)):
        out["proben"].append([name] + rechne(x, h, k, d))
    i, j = kern.index(D, day_ms(SIEGEL)) - 1, len(D.T) - 1
    ohne = mt.spaeter(W).copy()
    for a, b in ((kern.index(D, day_ms(START)) - 1, i), (i, j)):
        ohne[a:b, np.argsort(-(mt.spaeter(W)[a:b] * K.tr[a:b]).sum(0))[:10]] = 0
    out["proben"].append(["ohne seine 10 besten Coins"] + rechne(ohne, voll, tage=0))
    v = mt.spaeter(W)[i:j]
    out["depot"] = {"coins": float((np.abs(v) > 0).sum(1).mean()), "umschlag": float(voll * np.abs(np.diff(v, axis=0)).sum(1).mean()), "brutto": float(voll * np.abs(v).sum(1).mean())}
    x, t = mt.lauf(K, mt.spaeter(W), START, ende, voll)
    out["kurve"] = [[int(a), float(b)] for a, b in zip(t, 1000 * np.cumprod(1 + x))]
    out["kosten"] = {"maximum_kraken": {f"{100 * c:.2f}": float(np.prod(1 + mt.lauf(K, mt.spaeter(W), "2023-01-01", ende, voll, c)[0]) - 1) for c in (0.001, 0.0025, 0.005)}}
    data.save_cache(os.path.join(ROOT, ".cache"), "1d", "MAXIMUM-KRAKEN",           # Tageskerzen fuer backtest.py
                    [(d, o, max(o, v), min(o, v), v, 0.0) for (d, v), o in zip(out["kurve"], [1000.0] + [v for _, v in out["kurve"]])])
    json.dump(out, open(OUT, "w"))
    f = lambda r: "PLEITE" if r["pleite"] else f"{r['year']:+5.0%} tief {r['low']:.0%} Sharpe {r['sharpe']:.2f}"
    print("Coins im Topf:", out["topf"])
    for s, a, b in out["stufen"]:
        print(f"Stufe {s}: {f(a)} | {f(b)} | " + " ".join(f"{y} {v:+.0%}" for r in (a, b) for y, v in r["years"].items()))
        print(f"         2025/26: Tag {b['day']:+.2%} Mitte {b['mid_day']:+.2%}, Plus-Tage {b['plus_days']:.0%}, schlimmster Tag {b['worst_day']:.0%} | Monate im Plus {b['plus_months'] * b['months']:.0f}/{b['months']}, bester {b['best_month']:+.0%}, schlimmster {b['worst_month']:+.0%}")
    for n, a, b in out["seite"]:
        print(f"{n:2d} je Seite, nur Wetten ohne Hebel: {f(a)} | {f(b)}")
    for n, a, b in out["proben"]:
        print(f"{n:42s} {f(a)} | {f(b)}")
    print(out["depot"], f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
