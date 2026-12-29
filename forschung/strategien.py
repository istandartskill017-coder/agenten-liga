"""360.000 Strategien ausprobieren: Hilft es, immer die beste der Vergangenheit zu nehmen?

    python forschung/strategien.py         # rund 2 Minuten, braucht .cache/maxbot/basis.npz -> .cache/maxbot/strategien.json

Eine Strategie = eine Kennzahl (100) x hoch oder niedrig x Coin-Auswahl (4) x Anzahl Coins (6) x Haltedauer (5) x Art (5:
kaufen, auf fallende Kurse wetten, beides, gegen Bitcoin, Bitcoin dagegen) x Bitcoin-Filter (3). Nur Daten bis Ende 2024.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from multiprocessing import Pool  # noqa: E402

from forschung.maxbot_test import CACHE, laden  # noqa: E402
from maxbot import kern  # noqa: E402
from maxbot.daten import DAY, day_ms  # noqa: E402

UNI, KS, HS = (20, 50, 100, 200), (1, 2, 3, 5, 10, 20), (1, 3, 7, 14, 30)
START, STOP, KOSTEN = "2020-07-01", "2025-01-01", 0.0010          # guenstiger als beim Maximum-Bot, damit keine Regel zu kurz kommt
D = P = None


def init():
    """Jeder Prozess laedt die Kennzahlen einmal und legt die Coin-Auswahl fest."""
    global D, P
    D, P = laden(), {}
    ok = D.live & (D.umsatz > 2e6)
    v = np.where(ok, D.umsatz, -1.0)
    P["rank"], P["ok"] = np.argsort(np.argsort(-v, 1, kind="stable"), 1, kind="stable"), ok
    j = D.syms.index("BTCUSDT")
    c = np.concatenate([[1.0], np.cumprod(1 + D.nxt[:-1, j])])
    avg = np.convolve(c, np.ones(100) / 100, "full")[:len(c)]
    avg[:99] = np.inf
    P["btc"], P["up"] = D.tr[:, j], c > avg
    P["a"], P["b"] = kern.index(D, day_ms(START)), kern.index(D, day_ms(STOP)) - 1
    m = (D.T[P["a"]:P["b"]] + DAY).astype("datetime64[ms]").astype("datetime64[M]")
    P["months"], P["i"] = np.unique(m, return_index=True)


def koerbe(f):
    """Tagesergebnis und Umschlag aller Koerbe einer Kennzahl: (Auswahl, Richtung, Anzahl, Haltedauer, Tage)."""
    x, n = D.X[f, :P["b"]], P["b"]
    R = np.zeros((len(UNI), 2, len(KS), len(HS), n), np.float32)
    U = np.zeros_like(R)
    for u, size in enumerate(UNI):
        m = P["ok"][:n] & (P["rank"][:n] < size) & np.isfinite(x)
        count = m.sum(1)
        for s, sign in enumerate((1, -1)):
            order = np.argsort(-np.where(m, sign * x, -np.inf), 1, kind="stable")[:, :max(KS)]
            for a, k in enumerate(KS):
                idx, good = order[:, :k], count >= max(3 * k, 10)    # genug Auswahl, sonst bleibt der Korb leer
                per = np.zeros((max(HS), n), np.float32)             # per[d][t] = Ergebnis am Tag t des Korbs von vor d Tagen
                for d in range(max(HS)):
                    per[d, d:] = np.where(good[:n - d], np.take_along_axis(D.tr[d:n], idx[:n - d], 1).mean(1), 0)
                total = np.cumsum(per, 0)
                for b, h in enumerate(HS):
                    same = np.zeros(n, np.float32)
                    same[h:] = (idx[h:, :, None] == idx[:-h, None, :]).any(2).mean(1) * good[h:] * good[:-h]
                    R[u, s, a, b], U[u, s, a, b] = total[h - 1] / h, np.where(good, 1 - same, 0) / h
    return R[..., P["a"]:], U[..., P["a"]:]


def serien(f):
    """Tagesergebnis nach Kosten aller 3.600 Strategien einer Kennzahl."""
    R, U = koerbe(f)
    cost, on = 2 * KOSTEN * U + 0.03 * KOSTEN * (R != 0), R != 0
    L, S, btc, up = R - cost, -R - cost, P["btc"][P["a"]:P["b"]].astype(np.float32), P["up"][P["a"]:P["b"]]
    out = np.stack([L, S, (0.5 * L + 0.5 * S[:, ::-1]) * (on & on[:, ::-1]), (0.5 * L - 0.5 * btc) * on, (0.5 * S + 0.5 * btc) * on], 4)
    switch = np.concatenate([[False], up[1:] != up[:-1]]) * KOSTEN
    out = np.stack([out, out * up - switch * (out != 0), out * ~up - switch * (out != 0)], 5)
    return np.maximum(out, -0.99).reshape(-1, out.shape[-1])


def je_monat(f):
    r = serien(f)
    add = lambda x: np.add.reduceat(x, P["i"], -1)
    return f, add(r), add(r * r), add(np.log1p(r))


def nachspielen(job):
    """Tagesergebnisse der ausgewaehlten Strategien einer Kennzahl in dem Monat nach ihrer Auswahl."""
    f, picks = job
    r, ends = serien(f), np.append(P["i"], P["b"] - P["a"])
    return [(rule, m, r[s, ends[m]:ends[m + 1]] * w) for rule, m, s, w in picks]


def main():
    t0 = time.time()
    init()
    n_f, months, i, days = len(D.X), P["months"], P["i"], P["b"] - P["a"]
    with Pool(6, init) as pool:
        S1, S2, LG = (np.zeros((n_f * 3600, len(months)), np.float32) for _ in range(3))
        for f, a, b, c in pool.imap_unordered(je_monat, range(n_f)):
            s = slice(f * 3600, (f + 1) * 3600)
            S1[s], S2[s], LG[s] = a, b, c
        good = (S2 != 0).sum(1) >= 0.6 * len(months)
        year = np.expm1(LG.sum(1) / (days / 365.25))[good]
        out = {"alle": len(S1), "genug": int(good.sum()), "plus": float((year > 0).mean()), "mitte": float(np.median(year)), "beste": float(year.max()), "regeln": []}
        length = np.diff(np.append(i, days))
        c1, c2, cl, cn = (np.concatenate([np.zeros((len(x), 1)), np.cumsum(x, 1, dtype=np.float64)], 1) for x in (S1, S2, LG, S2 != 0))
        rules, jobs = [(kind, look, top) for kind in ("Ertrag", "Sharpe") for look in (12, 24, 60) for top in (1, 10, 300)], {}
        for q, (kind, look, top) in enumerate(rules):
            for m in range(12, len(months)):                      # jeden Monat neu waehlen, nur aus den Monaten davor
                a = max(0, m - look)
                d, mu = length[a:m].sum(), (c1[:, m] - c1[:, a]) / length[a:m].sum()
                sd = np.sqrt(np.maximum((c2[:, m] - c2[:, a]) / d - mu * mu, 1e-10))
                score = np.where((cn[:, m] - cn[:, a] >= 0.6 * (m - a)) & (sd > 1e-4), mu / sd if kind == "Sharpe" else cl[:, m] - cl[:, a], -np.inf)
                for s in np.argpartition(-score, top)[:top]:
                    jobs.setdefault(int(s) // 3600, []).append((q, m, int(s) % 3600, 1 / top))
        daily = np.zeros((len(rules), days))
        ends = np.append(i, days)
        for part in pool.imap_unordered(nachspielen, jobs.items()):
            for q, m, r in part:
                daily[q, ends[m]:ends[m + 1]] += r
    for (kind, look, top), r in zip(rules, daily[:, i[12]:]):
        e = np.cumprod(1 + np.maximum(r, -0.99))
        out["regeln"].append({"nach": kind, "monate": look, "anzahl": top, "year": float(e[-1] ** (365.25 / len(r)) - 1), "end": float(1000 * e[-1]),
                              "low": float((e / np.maximum.accumulate(e) - 1).min()), "sharpe": float(r.mean() / r.std() * 365 ** 0.5)})
    out["jahre"] = float((days - i[12]) / 365.25)
    json.dump(out, open(os.path.join(CACHE, "strategien.json"), "w"))
    print(f"{out['alle']:,} Strategien, {out['genug']:,} mit genug Daten, {out['plus']:.0%} im Plus, Mitte {out['mitte']:+.0%}, beste {out['beste']:+.0%} im Jahr, {time.time() - t0:.0f} s")
    for r in out["regeln"]:
        print(f"nach {r['nach']:6s} der letzten {r['monate']} Monate, beste {r['anzahl']:3d}: {r['year']:+.0%}/Jahr tief {r['low']:.0%} Sharpe {r['sharpe']:.2f} 1.000 -> {r['end']:,.0f}")


if __name__ == "__main__":
    main()
