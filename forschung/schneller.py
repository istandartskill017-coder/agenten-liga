"""Geht noch mehr? Zwei Versuche, den Maximum-Bot zu schlagen: alle 4 Stunden handeln statt einmal am Tag, und ruhiger umschichten.

    python forschung/schneller.py      # erst maxbot_test.py; beim ersten Mal rund 8 Minuten (laedt 22.000 Monatsdateien mit Stundenkursen)

Ausgesucht wurde alles mit den Jahren bis 2024, danach einmal mit 2025 und 2026 geprueft -> .cache/maxbot/schneller.json
"""
import json
import os
import sys
import time
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from multiprocessing import Pool  # noqa: E402

from forschung.maxbot_test import CACHE, SIEGEL, START, laden, lauf, spaeter, verteilt, zahlen  # noqa: E402
from maxbot import daten, kern  # noqa: E402
from maxbot.daten import DAY, day_ms, day_text  # noqa: E402

STUNDE, HB, JE_TAG = 3_600_000, 4, 6                              # Kerzen von 4 Stunden
SLOTS, BLICK, HALB = 200, 6, 24                                   # Coins je Kerze; Blick auf 24 Stunden; altes Wissen zaehlt nach 24 Monaten halb
AB, DATEI = "2020-01-01", os.path.join(CACHE, "stunden.npy")


# ------------------------------------------------------------------------------------- Stundenkurse
def _monate(jobs):
    def one(job):
        s, m = job
        r = daten.rows(f"{daten.UM}monthly/klines/{s}/1h/{s}-1h-{m}.zip")
        return r and (s, np.array([[x[0], x[1], x[2], x[3], x[4], x[7], x[10]] for x in r], np.float64))
    with ThreadPoolExecutor(12) as ex:
        return [x for x in ex.map(one, jobs) if x]


def stunden(D1):
    """Stundenkurse aller Coins: (T, Namen, [open, high, low, close, umsatz, kaeufer]). Nur ganze Monate."""
    bis = day_text(D1.T[-1] + DAY)[:7]
    month = D1.T.astype("datetime64[ms]").astype("datetime64[M]").astype(str)
    names = sorted(set(D1.syms))
    n = (day_ms(bis + "-01") - day_ms(AB)) // STUNDE
    if not os.path.exists(DATEI):
        jobs = sorted({(s, m) for j, s in enumerate(D1.syms) for m in np.unique(month[D1.live[:, j]]) if AB[:7] <= m < bis})
        np.random.default_rng(0).shuffle(jobs)
        A, pos = np.full((6, n, len(names)), np.nan, np.float32), {s: j for j, s in enumerate(names)}
        with Pool(6) as pool:
            for part in pool.imap_unordered(_monate, [[tuple(map(str, x)) for x in jobs[i:i + 120]] for i in range(0, len(jobs), 120)]):
                for s, x in part:
                    i = ((x[:, 0] - day_ms(AB)) // STUNDE).astype(int)
                    ok = (i >= 0) & (i < n)
                    A[:, i[ok], pos[s]] = x[ok, 1:].T
        np.save(DATEI, A)
    A = np.load(DATEI, mmap_mode="r")
    return day_ms(AB) + STUNDE * np.arange(A.shape[1]), names, A


def kerzen(D1):
    """4-Stunden-Kerzen mit allen Kennzahlen, dazu Zinsen und der Kurs, zu dem wirklich gehandelt wird: eine Stunde nach Kerzenschluss."""
    T, names, S = stunden(D1)
    n = len(T) // HB
    A = np.asarray(S[:, :n * HB]).reshape(6, n, HB, -1)
    ok = np.isfinite(A[3])
    some, first, last = ok.any(1), ok.argmax(1), HB - 1 - ok[:, ::-1].argmax(1)
    at = lambda x, i: np.take_along_axis(x, i[:, None], 1)[:, 0]
    out = np.full((7, n, len(names)), np.nan, np.float32)
    out[0], out[3] = at(A[0], first), at(A[3], last)
    out[1], out[2] = np.where(ok, A[1], -np.inf).max(1), np.where(ok, A[2], np.inf).min(1)
    out[4], out[5] = np.where(ok, A[4], 0).sum(1), np.where(ok, A[5], 0).sum(1)
    t = T[0] + HB * STUNDE * np.arange(n)
    roh = np.zeros((len(D1.T), len(names)))                        # Zinsen je Tag und Symbol
    pos = {s: j for j, s in enumerate(names)}
    F = np.vstack([np.zeros((1, D1.pay.shape[1])), D1.pay[:-1]])
    for j, s in enumerate(D1.syms):
        roh[:, pos[s]] += np.where(D1.live[:, j], F[:, j], 0)
    zahltag = np.isin(t // STUNDE % 24, (0, 8, 16))[:, None] / 3
    tag = lambda ms: np.clip((ms - D1.T[0]) // DAY, 0, len(roh) - 1).astype(int)
    out[6] = roh[tag(t - DAY)] * zahltag                           # Wissen: nur Zinsen fertiger Tage. Mit denen von heute saehe man in die Zukunft!
    out[:, ~some] = np.nan
    zahlung = roh[tag(t - 1)] * zahltag                            # Abrechnung: was am Beginn der Kerze wirklich faellig wird
    syms, B = kern.leben(t, names, out, {s: True for s in names}, 3 * JE_TAG)
    D = kern.kennzahlen(t, syms, B, JE_TAG)
    col = [pos[s] for s in syms]
    C = np.asarray(S[3])
    g = np.maximum.accumulate(np.where(np.isfinite(C), np.arange(len(C))[:, None], 0), 0)
    px = np.take_along_axis(C, g, 0)[np.minimum((np.arange(n) + 1) * HB, len(C) - 1)][:, col]
    D.nxt = np.nan_to_num(np.vstack([px[1:] / px[:-1] - 1, np.zeros((1, len(col)))]))
    D.pay = np.where(D.live, np.vstack([zahlung[2:], np.zeros((2, len(names)))])[:, col], 0)
    D.tr = D.nxt - D.pay
    return D


# ------------------------------------------------------------------------------------- Lernen
def raenge(X, idx, ok):
    v = np.take_along_axis(X, idx, 1)
    good = ok & np.isfinite(v)
    n = good.sum(1, keepdims=True)
    r = np.argsort(np.argsort(np.where(good, v, np.inf), 1, kind="stable"), 1, kind="stable")
    return np.where(good & (n > 9), (r + 0.5) / np.maximum(n, 1) - 0.5, 0).astype(np.float32)


def vorbereiten(D, D1):
    """Je Kerze die 200 groessten Coins mit 200 Raengen: 100 Kennzahlen aus 4-Stunden-Kerzen, 100 vom letzten fertigen Tag."""
    M = kern.auswahl(D, SLOTS, kern.MIN_UMSATZ / JE_TAG, kern.MIN_ALTER * JE_TAG)
    idx = np.argsort(~M, 1, kind="stable")[:, :SLOTS]
    ok = np.take_along_axis(M, idx, 1)
    d = ((D.T + HB * STUNDE - D1.T[0]) // DAY - 1).astype(int)
    spalte = np.full(len(D.syms), -1)
    for j, s in enumerate(D.syms):                                 # dieselbe Lebenszeit des Coins in den Tagesdaten finden
        c = [q for q, x in enumerate(D1.syms) if x == s]
        spalte[j] = c[int(np.argmax([(D1.live[d, q] & D.live[:, j]).sum() for q in c]))]
    R = np.empty((*idx.shape, len(D.X) + len(D1.X)), np.float32)
    for k in range(len(D.X)):
        R[:, :, k] = raenge(D.X[k], idx, ok)
        R[:, :, len(D.X) + k] = raenge(D1.X[k][d[:, None], spalte[idx]], np.broadcast_to(np.arange(SLOTS), idx.shape), ok)
    return types.SimpleNamespace(M=M, idx=idx, ok=ok, R=R, tag=d, spalte=spalte)


def lernen(D, S):
    """Jeden Monat neu lernen und benoten, nur aus Kerzen, deren Ergebnis schon feststand."""
    n_keys, W = S.R.shape[2], None
    W = (np.random.default_rng(0).standard_normal((kern.MINI // 2, n_keys)) * kern.MISCHUNG * (100 / n_keys) ** 0.5).astype(np.float32)

    def phi(x):
        p = x @ W.T
        return np.concatenate([np.cos(p), np.sin(p)], 1) * np.float32((2 / kern.MINI) ** 0.5)
    y = np.take_along_axis(kern.ziel(D, S.M, BLICK), S.idx, 1)
    count = S.ok.sum(1)
    w = np.where(count >= 15, np.maximum(count, 1) ** -0.5, 0).astype(np.float32)
    month = (D.T + HB * STUNDE).astype("datetime64[ms]").astype("datetime64[M]").astype(str)
    G, B, n, done = np.zeros((kern.MINI, kern.MINI), np.float32), np.zeros(kern.MINI, np.float32), 0.0, (day_ms("2020-03-01") - D.T[0]) // (HB * STUNDE)
    E, f = np.zeros(D.tr.shape, np.float32), np.float32(0.5 ** (1 / HALB))
    for m in np.unique(month[month >= START[:7]]):
        rows = np.flatnonzero(month == m)
        G, B, n = G * f, B * f, n * f
        end = rows[0] - BLICK - 1
        for s in range(done, end, 200):
            q = slice(s, min(s + 200, end))
            ok = S.ok[q] & (w[q][:, None] > 0)
            ww = np.broadcast_to(w[q][:, None], ok.shape)[ok]
            Z = phi(S.R[q][ok]) * ww[:, None]
            G += Z.T @ Z
            B += Z.T @ (y[q][ok] * ww)
            n += int((w[q] > 0).sum())
        done, g = max(done, end), G / n
        c = np.linalg.solve(g + np.float32(np.trace(g) / kern.MINI) * np.eye(kern.MINI, dtype=np.float32), B / n)
        ok, e = S.ok[rows], np.zeros((len(rows), SLOTS), np.float32)
        e[ok] = phi(S.R[rows][ok]) @ c
        part = np.zeros((len(rows), E.shape[1]), np.float32)
        np.put_along_axis(part, S.idx[rows], e, 1)
        E[rows] = np.where(S.M[rows], part, 0)
    return kern.note(E)


# ------------------------------------------------------------------------------------- Depot und Abrechnung
def ruhig(E, vol, zone):
    """Alle Coins im Verhaeltnis zur Note. Ruhezone: Die gehaltene Note folgt der neuen erst, wenn sie um mehr als `zone` abweicht."""
    P, m = np.zeros(E.shape), np.zeros(E.shape[1])
    for t in range(len(E)):
        on = E[t] != 0
        m = np.where(on, np.clip(m, E[t] - zone, E[t] + zone), 0)
        w = (m - m.sum() / max(on.sum(), 1)) * on * np.where(vol[t] > 0, 1 / np.maximum(vol[t], 0.02), 0)
        up, dn = np.clip(w, 0, None), np.clip(-w, 0, None)
        P[t] = 0.5 * up / max(up.sum(), 1e-9) - 0.5 * dn / max(dn.sum(), 1e-9)
    return P


def je_tag(D, P, kosten=kern.KOSTEN):
    """Tagesergebnisse des 4-Stunden-Depots nach Kosten, Schluessel = Tag."""
    held = np.vstack([np.zeros((1, P.shape[1])), P[:-1] * (1 + D.nxt[:-1])])
    r = (P * D.tr).sum(1) - kosten * np.abs(P - held).sum(1)
    k = len(r) // JE_TAG
    return dict(zip(D.T[::JE_TAG][:k].tolist(), np.prod(1 + r[:k * JE_TAG].reshape(k, JE_TAG), 1) - 1))


def main():
    t0 = time.time()
    D1 = laden()
    E1 = np.load(os.path.join(CACHE, "noten.npz"))["E"]            # Abstimmung der 12.000 Mini-Strategien, Tag fuer Tag
    D = kerzen(D1)
    S = vorbereiten(D, D1)
    print(f"vorbereitet: {S.R.shape}, {time.time() - t0:.0f} s", flush=True)
    E = lernen(D, S)
    print(f"gelernt, {time.time() - t0:.0f} s", flush=True)
    tagnote = np.where(S.M, E1[S.tag[:, None], S.spalte], 0)
    vol = np.where(D.live, D1.vol[S.tag[:, None], S.spalte], 0)
    schnell = je_tag(D, ruhig(kern.note(E + 2 * kern.note(tagnote)), vol, 0.75))
    end = day_text(D.T[-1] + HB * STUNDE)
    x1, t = lauf(D1, spaeter(verteilt(kern.tagesdepot(D1, list(range(len(D1.T))), E1))), START, end)
    x2, _ = lauf(D1, spaeter(ruhig(E1, D1.vol, 0.5)), START, end)
    runs = {"liga": x1, "ruhig": x2, "schnell": np.array([schnell.get(int(d), 0.0) for d in t])}
    runs["alle"] = sum(runs.values()) / 3
    cut = int(np.searchsorted(t, day_ms(SIEGEL)))
    out = {"end": end, "gleichlauf": float(np.corrcoef(runs["liga"], runs["schnell"])[0, 1])}
    for k, x in runs.items():
        out[k] = {"bekannt": zahlen(x[:cut], t[:cut]), "unbekannt": zahlen(x[cut:], t[cut:])}
        a, b = out[k]["bekannt"], out[k]["unbekannt"]
        print(f"{k:8s} 2021-24 {a['year']:+.0%} tief {a['low']:.0%} Sharpe {a['sharpe']:.2f} | ab 2025 {b['year']:+.0%} tief {b['low']:.0%} Sharpe {b['sharpe']:.2f}")
    json.dump(out, open(os.path.join(CACHE, "schneller.json"), "w"))
    print(f"Gleichlauf {out['gleichlauf']:.2f}, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
