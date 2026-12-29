"""Rueckblick des Maximum-Bots, genau so gerechnet, wie er in der Cloud laeuft (jeden Monat neu gelernt, einen Tag spaeter gehandelt).

    python -m maxbot.daten                 # einmal: Kurse sammeln
    python forschung/maxbot_test.py        # rund 2 Minuten, 4 Prozesse -> .cache/maxbot/rueckblick.json

Alle Einstellungen wurden nur mit Daten bis Ende 2024 gewaehlt. 2025 und 2026 blieben bis zum Schluss verschlossen.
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

from bot import data  # noqa: E402
from maxbot import daten, gehirn, kern  # noqa: E402
from maxbot.daten import DAY, day_ms, day_text  # noqa: E402

CACHE = os.path.join(ROOT, ".cache", "maxbot")
OUT = os.path.join(CACHE, "rueckblick.json")
START, SIEGEL = "2021-01-01", "2025-01-01"


def laden():
    T, names, A, _ = daten.load()
    return kern.bereit(T, names, A, daten.known_coins())


def modell_lauf(k):
    """Ein Modell Monat fuer Monat: lernen, naechsten Monat benoten. Dazu die Fassung, die nach Ende 2024 nie mehr lernt."""
    D, modell = laden(), kern.MODELLE[k]
    M = kern.auswahl(D, modell[0])
    R = kern.raenge(D, M, list(range(len(D.T))))
    lern, phi = kern.Lerner(D, modell, M, R), kern.mischer(len(D.X), modell[2])
    S, fest = np.zeros((2, len(D.T), len(D.syms)), np.float32), None
    monate = np.array([gehirn.monat(D, t) for t in range(len(D.T))])
    for m in np.unique(monate[monate >= START[:7]]):
        days = np.flatnonzero(monate == m)
        c = lern.bis(days[0] - modell[1]).gewichte()
        fest = c if m <= SIEGEL[:7] else fest
        for t in days:
            i = np.flatnonzero(M[t])
            if len(i):
                z = phi(R[:, t, i].T)
                S[0, t, i], S[1, t, i] = z @ c, z @ fest
    return np.stack([kern.note(S[0]), kern.note(S[1])]).astype(np.float32)


def verteilt(W, days=kern.TAGE):
    c = np.cumsum(W, 0)
    c[days:] = c[days:] - c[:-days]
    return c / days


def spaeter(W, days=1):
    return np.vstack([np.zeros((days, W.shape[1])), W[:-days]]) if days else W


def lauf(D, W, a, b, hebel=1, kosten=kern.KOSTEN, extra=None):
    """Tagesergebnisse vom Tag a bis vor Tag b. W[t] gilt vom Schluss des Tages t bis zum naechsten Schluss, sein Ergebnis gehoert also zum Tag t + 1."""
    i, j = kern.index(D, day_ms(a)) - 1, min(kern.index(D, day_ms(b)), len(D.T)) - 1
    w = W[i:j]
    prev = np.vstack([np.zeros((1, w.shape[1])), w[:-1] * (1 + D.nxt[i:j - 1])])
    x = hebel * ((w * D.tr[i:j]).sum(1) - kosten * np.abs(w - prev).sum(1)) + (0 if extra is None else extra[i:j])
    worst = (np.clip(w, 0, None) * D.lo[i:j] + np.clip(w, None, 0) * D.hi[i:j]).sum(1)
    out = []
    for r, q in zip(x, worst):
        out.append(kern.konto_tag(r, q, hebel))
        if out[-1] <= -1:
            break
    return np.array(out), D.T[i:i + len(out)] + DAY


def zahlen(x, t):
    e = np.cumprod(1 + x)
    top = np.maximum.accumulate(np.maximum(e, 1))
    month, year = np.array([day_text(d)[:7] for d in t]), np.array([day_text(d)[:4] for d in t])
    mm = [float(np.prod(1 + x[month == m]) - 1) for m in np.unique(month)]
    return {"pleite": bool(x.min() <= -1), "year": float(e[-1] ** (365.25 / len(x)) - 1) if e[-1] > 0 else -1.0, "low": float((e / top - 1).min()),
            "sharpe": float(x.mean() / x.std() * 365 ** 0.5), "end": float(1000 * e[-1]), "day": float(x.mean()), "mid_day": float(np.median(x)),
            "plus_days": float((x > 0).mean()), "worst_day": float(x.min()), "months": len(mm), "plus_months": float(np.mean(np.array(mm) > 0)),
            "mid_month": float(np.median(mm)), "worst_month": min(mm), "best_month": max(mm),
            "years": {y: float(np.prod(1 + x[year == y]) - 1) for y in np.unique(year)}}


def drei_maerkte(D):
    """Tagesergebnisse des Drei-Maerkte-Agenten, passend zu den Tagen von D."""
    from bot import agents
    from forschung import maximum as m
    t, v, _ = m.play(agents.TeamAgent("", "", "", agents.three_markets()), m.league_bars(), "2021-04-01")
    d = {b: v[k + 1] / v[k] - 1 for k, b in enumerate(t[1:])}
    return np.array([d.get(int(x) + DAY, 0.0) for x in D.T])


def main():
    t0 = time.time()
    with Pool(4) as p:
        runs = p.map(modell_lauf, range(len(kern.MODELLE)), chunksize=1)
    D = laden()
    days, base = list(range(len(D.T))), kern.auswahl(D, max(m[0] for m in kern.MODELLE))
    E, fest = (sum(r[k] for r in runs) / len(runs) * base for k in (0, 1))
    np.savez_compressed(os.path.join(CACHE, "noten.npz"), T=D.T, syms=np.array(D.syms), E=E.astype(np.float32))
    depot = lambda E, k=kern.SEITE: verteilt(kern.tagesdepot(D, days, E, k))
    end, drei = day_text(D.T[-1] + DAY), drei_maerkte(D)
    W = depot(E)
    zeit = {"bekannt": (START, SIEGEL), "unbekannt": (SIEGEL, end), "alles": (START, end)}
    out = {"end": end, "end_ms": int(D.T[-1]), "coins": len(set(D.syms)), "modelle": len(kern.MODELLE), "mini": kern.MINI, "fassungen": {}, "hebel": [], "proben": [], "kurven": {}}
    fass = {"ohne Hebel": (1, None), "3-fach": (3, None), "Maximum-Bot": (3, drei)}
    for name, (h, ex) in fass.items():
        out["fassungen"][name] = {z: zahlen(*lauf(D, spaeter(W), a, b, h, extra=ex)) for z, (a, b) in zeit.items()}
        x, t = lauf(D, spaeter(W), START, end, h, extra=ex)
        out["kurven"][name] = [[int(a), float(b)] for a, b in zip(t, 1000 * np.cumprod(1 + x))]
    for h in (1, 2, 3, 4, 5, 6, 10):
        out["hebel"].append([h] + [zahlen(*lauf(D, spaeter(W), *zeit[z], h, extra=drei)) for z in ("bekannt", "unbekannt")])

    def probe(name, W, kosten=kern.KOSTEN, tage=1):
        out["proben"].append([name] + [zahlen(*lauf(D, spaeter(W, tage), *zeit[z], 1, kosten)) for z in ("bekannt", "unbekannt")])
    probe("so wie in der Liga (ohne Hebel)", W)
    probe("sofort gehandelt statt einen Tag später", W, tage=0)
    probe("drei Tage zu spät gehandelt", W, tage=3)
    probe("Kosten 0,25 % je Order", W, 0.0025)
    probe("Kosten 0,40 % je Order", W, 0.0040)
    probe("nur 5 Coins je Seite", depot(E, 5))
    probe("nur 30 Coins je Seite", depot(E, 30))
    big = D.umsatz > 2e7
    M0, kern.MIN_UMSATZ = kern.MIN_UMSATZ, 2e7
    probe("nur Coins ab 20 Mio. $ Umsatz am Tag", depot(np.where(big, E, 0)))
    kern.MIN_UMSATZ = M0
    i, j = kern.index(D, day_ms(SIEGEL)) - 1, len(D.T) - 1
    ohne = spaeter(W).copy()
    for a, b in ((kern.index(D, day_ms(START)) - 1, i), (i, j)):
        ohne[a:b, np.argsort(-(spaeter(W)[a:b] * D.tr[a:b]).sum(0))[:10]] = 0
    probe("ohne seine 10 besten Coins", ohne, tage=0)
    probe("ab 2025 nie mehr dazugelernt", depot(fest))
    nur_kauf = 2 * np.clip(W, 0, None)
    trend = np.nan_to_num(D.X[D.keys.index("sma100"), :, D.syms.index("BTCUSDT")])[:, None] > 0
    probe("nur kaufen, keine Wetten auf fallende Kurse, Kosten 0,25 %", nur_kauf, 0.0025)
    probe("nur kaufen, solange Bitcoin über seinem 100-Tage-Schnitt liegt, Kosten 0,25 %", nur_kauf * trend, 0.0025)
    Q = np.random.default_rng(5).standard_normal(E.shape)
    for _ in range(3):
        Q[1:] = Q[:-1] * 0.8 + Q[1:] * 0.6
    probe("Coins zufällig ausgewählt", depot(np.where(base, Q, 0)))
    w = spaeter(W)[i:j]
    out["depot"] = {"coins": float((np.abs(w) > 0).sum(1).mean()), "umschlag": float(np.abs(np.diff(w, axis=0)).sum(1).mean()), "btc": float(np.corrcoef((w * D.tr[i:j]).sum(1), D.tr[i:j, D.syms.index("BTCUSDT")])[0, 1])}
    out["jetzt"] = {D.syms[k]: float(W[-1, k]) for k in np.flatnonzero(np.abs(W[-1]) > 1e-6)}
    out["kosten"] = {key: {f"{100 * c:.2f}": float(np.prod(1 + lauf(D, spaeter(W), "2023-01-01", end, h, c, ex)[0]) - 1) for c in (0.001, 0.0025, 0.005)}
                     for key, (h, ex) in {"maximum": (3, drei), "maximum_1x": (1, None)}.items()}
    json.dump(out, open(OUT, "w"))
    for coin, name in (("MAXIMUM", "Maximum-Bot"), ("MAXIMUM-1X", "ohne Hebel")):       # Tageskerzen fuer backtest.py
        c = out["kurven"][name]
        rows = [(t, o, max(o, v), min(o, v), v, 0.0) for (t, v), o in zip(c, [1000.0] + [v for _, v in c])]
        data.save_cache(os.path.join(ROOT, ".cache"), "1d", coin, rows)
    for n, f in out["fassungen"].items():
        for z in ("bekannt", "unbekannt"):
            r = f[z]
            print(f"{n:12s} {z:10s} {r['year']:+8.0%}/Jahr tief {r['low']:.0%} Sharpe {r['sharpe']:.2f} | Tag {r['day']:+.2%} | Monate im Plus {r['plus_months']:.0%}, schlimmster {r['worst_month']:+.0%} | " + " ".join(f"{y} {v:+.0%}" for y, v in r["years"].items()))
    for h, a, b in out["hebel"]:
        print(f"Hebel {h:2d} " + " | ".join("PLEITE" if r["pleite"] else f"{r['year']:+.0%} tief {r['low']:.0%}" for r in (a, b)))
    for n, a, b in out["proben"]:
        print(f"{n:42s} " + " | ".join(f"{r['year']:+5.0%} tief {r['low']:.0%} Sharpe {r['sharpe']:5.2f}" for r in (a, b)))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
