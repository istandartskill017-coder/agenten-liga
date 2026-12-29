"""Rechenkern des Maximum-Bots: 100 Kennzahlen je Coin und Tag, 4 Modelle mit je 3.000 Mini-Strategien, ein Depot daraus.

Jede Mini-Strategie ist eine zufaellige Mischung aller Kennzahlen (Random Fourier Features). Gelernt wird nur, wie viel
jede davon zaehlt: jeden Monat neu und nur aus Tagen, die vorher schon fertig waren. Dieselbe Rechnung laeuft im
Rueckblick (forschung/maxbot_test.py) und jeden Tag in der Cloud (maxbot/gehirn.py).
"""
import types
import warnings

import numpy as np
import pandas as pd

from .daten import DAY, day_ms

warnings.filterwarnings("ignore", category=RuntimeWarning)
MODELLE = ((200, 3, 0), (100, 3, 0), (200, 3, 1), (200, 7, 0))   # (groesste n Coins, Blick auf die naechsten Tage, Zufallszahl)
MINI, MISCHUNG, BREMSE = 3000, 0.3, 1.0                          # Mini-Strategien je Modell, Streuung, Lernbremse
SEITE, TAGE = 15, 5                                              # Coins je Seite und Tag; Umbau verteilt auf 5 Tage
MIN_UMSATZ, MIN_ALTER = 2e6, 30                                  # $ am Tag im Monatsschnitt; Tage seit dem ersten Handel
KOSTEN = 0.0015                                                  # je Order: 0,05 % Gebuehr + 0,10 % Schlupf
LERNSTART = "2020-03-01"


# ------------------------------------------------------------------------------------- Daten vorbereiten
def leben(T, names, A, coins, pause=3):
    """Rohdaten -> je Coin eine Spalte pro Leben: Nach mehr als 3 Tagen Pause gilt er als neuer Coin (Umstellungen)."""
    cols, syms = [], []
    for j, s in enumerate(names):
        if not coins.get(s):
            continue
        i = np.flatnonzero(np.isfinite(A[3, :, j]))
        for part in np.split(i, np.flatnonzero(np.diff(i) > pause) + 1) if len(i) else []:
            q = np.nan_to_num(A[4, part, j])
            if len(part) < 5 or not (q > 0).any():
                continue
            k = np.flatnonzero(q > 0)
            a, b = part[k[0]], part[k[-1]]
            x = np.full((7, len(T)), np.nan)
            x[:, a:b + 1] = A[:, a:b + 1, j]
            c, gap = x[3, a:b + 1], np.isnan(x[3, a:b + 1])
            if gap.any():                                        # einzelne fehlende Tage: Kurs steht still
                c = c[np.maximum.accumulate(np.where(~gap, np.arange(len(c)), 0))]
                x[3, a:b + 1] = c
                for m in (0, 1, 2):
                    x[m, a:b + 1] = np.where(np.isnan(x[m, a:b + 1]), c, x[m, a:b + 1])
            for m in (4, 5, 6):
                x[m, a:b + 1] = np.nan_to_num(x[m, a:b + 1])
            cols.append(x)
            syms.append(s)
    return syms, np.stack(cols, 2)


def kennzahlen(T, syms, A, rhythmus=7):
    """Rund 100 Kennzahlen je Coin und Tag, nur mit Wissen bis zum Tagesschluss. rhythmus = Tage einer Woche."""
    O, H, L, C, Q, B, F = A
    P, n_coins = pd.DataFrame, C.shape[1]
    r = np.vstack([np.full((1, n_coins), np.nan), C[1:] / C[:-1] - 1])
    btc = r[:, syms.index("BTCUSDT")]
    c, rr, q, hi, lo, f, S = P(C), P(r), P(Q), P(H), P(L), P(np.where(np.isnan(C), np.nan, F)), {}
    mean, std = lambda x, n: x.rolling(n, min_periods=n).mean(), lambda x, n: x.rolling(n, min_periods=n).std()
    for n in (1, 2, 3, 5, 7, 10, 14, 20, 30, 45, 60, 90, 120, 180):
        S[f"mom{n}"] = c / c.shift(n) - 1
    for n in (30, 60, 90):
        S[f"momskip{n}"] = c.shift(7) / c.shift(7 + n) - 1
    for n in (7, 14, 30, 60, 90):
        S[f"sharpe{n}"] = mean(rr, n) / std(rr, n)
        S[f"vol{n}"] = std(rr, n)
    for n in (10, 20, 50, 100, 200):
        S[f"hoch{n}"] = c / hi.rolling(n, min_periods=n).max()
    for n in (10, 20, 50, 100):
        S[f"tief{n}"] = c / lo.rolling(n, min_periods=n).min()
    for n in (5, 10, 20, 50, 100, 200):
        S[f"sma{n}"] = c / mean(c, n) - 1
    for n in (7, 14, 30, 60):
        S[f"max{n}"] = rr.rolling(n, min_periods=n).max()
    for n in (7, 30):
        S[f"min{n}"] = rr.rolling(n, min_periods=n).min()
    for n in (30, 60, 90):
        S[f"schiefe{n}"] = rr.rolling(n, min_periods=n).skew()
    for a, b in ((1, 30), (3, 14), (7, 30), (30, 90)):
        S[f"umsatz{a}_{b}"] = mean(q, a) / mean(q, b)
    for n in (30, 90):
        S[f"groesse{n}"] = np.log(mean(q, n) + 1)
        S[f"duenn{n}"] = mean(rr.abs() / (q + 1), n)
    age = np.where(np.isnan(C), np.nan, np.arange(len(T))[:, None] - np.argmax(~np.isnan(C), 0)[None, :])
    S["alter"] = P(age)
    for n in (1, 3, 7, 14, 30, 60):
        S[f"zins{n}"] = mean(f, n)
    share = P(B / np.where(Q > 0, Q, np.nan))
    for n in (1, 3, 7, 30):
        S[f"kaeufer{n}"] = mean(share, n)
    pos = (c - lo) / (hi - lo).replace(0, np.nan)
    S["lage1"], S["lage5"] = pos, mean(pos.fillna(0.5).where(c.notna()), 5)
    S["stoch14"] = (c - lo.rolling(14).min()) / (hi.rolling(14).max() - lo.rolling(14).min())
    b = P(np.repeat(btc[:, None], n_coins, 1)).where(rr.notna())
    for n in (30, 60, 90):
        mb, mr = mean(b, n), mean(rr, n)
        cov, vb, vr = mean(b * rr, n) - mb * mr, mean(b * b, n) - mb * mb, mean(rr * rr, n) - mr * mr
        beta = cov / vb
        S[f"beta{n}"], S[f"kor{n}"] = beta, cov / np.sqrt(vb * vr)
        S[f"eigenvol{n}"], S[f"eigenmom{n}"] = np.sqrt((vr - beta * beta * vb).clip(lower=0)), mr - beta * mb
    for n in (7, 14, 28):
        up = rr.clip(lower=0).ewm(alpha=1 / n, min_periods=n).mean()
        dn = (-rr.clip(upper=0)).ewm(alpha=1 / n, min_periods=n).mean()
        S[f"rsi{n}"] = up / (up + dn)
    for a, z, s in ((12, 26, 9), (24, 52, 18)):
        m = c.ewm(span=a, min_periods=z).mean() - c.ewm(span=z, min_periods=z).mean()
        S[f"macd{a}"], S[f"macdh{a}"] = m / c, (m - m.ewm(span=s, min_periods=s).mean()) / c
    park = np.log(hi / lo) ** 2
    for n in (14, 30):
        S[f"spanne{n}"] = np.sqrt(mean(park, n))
    S["preis"], S["vonhoch"] = np.log(c), c / hi.cummax()
    for n in (8, 20):                                            # Ergebnis am selben Wochentag wie morgen
        S[f"wochentag{n}"] = sum(rr.shift(rhythmus * k - 1) for k in range(1, n + 1)) / n
    S["tempo10"] = (c / c.shift(10) - 1) - (c / c.shift(30) - 1) / 3
    S["tempo30"] = (c / c.shift(30) - 1) - (c / c.shift(90) - 1) / 3
    keys = list(S)
    X = np.empty((len(S), *C.shape), np.float32)
    for k, key in enumerate(keys):
        v = S.pop(key).to_numpy(np.float64)
        X[k] = np.where(np.isfinite(v) & ~np.isnan(C), v, np.nan)
    nan = np.full((1, n_coins), np.nan)
    after = lambda x: np.vstack([x[1:], nan])
    return types.SimpleNamespace(
        T=T, syms=syms, keys=keys, X=X, kurs=C, live=~np.isnan(C), age=np.nan_to_num(age, nan=-1), vol=np.nan_to_num(std(rr, 30).to_numpy()),
        umsatz=np.nan_to_num(mean(q, 30).to_numpy()), nxt=np.nan_to_num(after(r)), pay=np.nan_to_num(after(F)),
        lo=np.nan_to_num(after(L) / C - 1), hi=np.nan_to_num(after(H) / C - 1))


def bereit(T, names, A, coins):
    """Rohdaten -> alles, was Modelle und Abrechnung brauchen. D.tr = Ergebnis je Coin am naechsten Tag (Kurs minus Zinsen)."""
    D = kennzahlen(T, *leben(T, names, A, coins))
    D.tr = D.nxt - D.pay
    return D


def index(D, t):
    return int((t - D.T[0]) // DAY)


# ------------------------------------------------------------------------------------- Lernen und abstimmen
def auswahl(D, n, min_umsatz=MIN_UMSATZ, min_alter=MIN_ALTER):
    """Die n meistgehandelten Coins, die alt und gross genug sind."""
    ok = D.live & (D.umsatz > min_umsatz) & (D.age >= min_alter) & (D.vol > 0)
    v = np.where(ok, D.umsatz, -1)
    return ok & (np.argsort(np.argsort(-v, 1, kind="stable"), 1, kind="stable") < n)


def raenge(D, M, days):
    """Jede Kennzahl als Rang innerhalb der Auswahl, von -0,5 bis 0,5. Fehlende Werte = 0 (keine Meinung)."""
    out = np.empty((len(D.X), len(days), M.shape[1]), np.float32)
    for k in range(len(D.X)):
        v = D.X[k, days]
        ok = M[days] & np.isfinite(v)
        n = ok.sum(1, keepdims=True)
        r = np.argsort(np.argsort(np.where(ok, v, np.inf), 1, kind="stable"), 1, kind="stable")
        out[k] = np.where(ok & (n > 9), (r + 0.5) / np.maximum(n, 1) - 0.5, 0)
    return out


def ziel(D, M, h):
    """Was gelernt wird: Ergebnis der naechsten h Tage je Schwankung, verglichen mit dem Durchschnitt aller Coins des Tages."""
    c = np.vstack([np.zeros((1, D.tr.shape[1])), np.cumsum(D.tr, 0)])
    y = np.full(D.tr.shape, np.nan)
    y[:len(y) - h + 1] = c[h:] - c[:-h]
    y = np.where(M, y / np.where(D.vol > 0, D.vol * h ** 0.5, np.nan), np.nan)
    m = np.nansum(y, 1, keepdims=True) / np.maximum(np.isfinite(y).sum(1, keepdims=True), 1)
    return np.clip(np.nan_to_num(y - m), -3, 3).astype(np.float32)


def mischer(n_keys, seed):
    """Die zufaelligen Mischungen: aus 100 Kennzahlen werden 3.000 Mini-Strategien."""
    W = (np.random.default_rng(seed).standard_normal((MINI // 2, n_keys)) * MISCHUNG).astype(np.float32)

    def phi(x):
        p = x @ W.T
        return np.concatenate([np.cos(p), np.sin(p)], 1) * np.float32((2 / MINI) ** 0.5)
    return phi


class Lerner:
    """Ein Modell. `bis(end)` nimmt alle Tage vor `end` dazu, `gewichte()` sagt, wie viel jede Mini-Strategie zaehlt."""

    def __init__(self, D, modell, M, R):
        _, self.h, seed = modell
        self.M, self.R, self.y, self.phi = M, R, ziel(D, M, self.h), mischer(len(D.X), seed)
        self.G, self.B = np.zeros((MINI, MINI), np.float32), np.zeros(MINI, np.float32)
        self.n, self.done = 0, max(0, index(D, day_ms(LERNSTART)))

    def bis(self, end):
        for s in range(self.done, end, 60):
            xs, ys, ws = [], [], []
            for t in range(s, min(s + 60, end)):
                i = np.flatnonzero(self.M[t])
                if len(i) >= 15:
                    w = np.float32(len(i) ** -0.5)               # jeder Tag zaehlt gleich viel
                    xs.append(self.R[:, t, i].T)
                    ys.append(self.y[t, i] * w)
                    ws.append(np.full(len(i), w, np.float32))
                    self.n += 1
            if xs:
                Z = self.phi(np.concatenate(xs)) * np.concatenate(ws)[:, None]
                self.G += Z.T @ Z
                self.B += Z.T @ np.concatenate(ys)
        self.done = max(self.done, end)
        return self

    def gewichte(self):
        G = self.G / self.n
        return np.linalg.solve(G + np.float32(BREMSE * float(np.trace(G)) / MINI) * np.eye(MINI, dtype=np.float32), self.B / self.n)


def meinung(D, days, coefs):
    """Gemeinsame Note der Modelle je Tag und Coin: hoch = kaufen, niedrig = verkaufen. coefs = Gewichte je Modell."""
    out, base = np.zeros((len(days), D.tr.shape[1])), auswahl(D, max(m[0] for m in MODELLE))
    cache = {}
    for (n, _, seed), c in zip(MODELLE, coefs):
        if n not in cache:
            M = auswahl(D, n)
            cache[n] = M, raenge(D, M, days)
        M, R = cache[n]
        phi = mischer(len(D.X), seed)
        S = np.zeros(out.shape, np.float32)
        for k, t in enumerate(days):
            i = np.flatnonzero(M[t])
            if len(i):
                S[k, i] = phi(R[:, k, i].T) @ c
        out += note(S)
    return out / len(MODELLE) * base[days]


def note(S):
    """Auf Durchschnitt 0 und Schwankung 1 je Tag bringen, damit alle Modelle gleich laut sind."""
    m = S != 0
    n = np.maximum(m.sum(1, keepdims=True), 1)
    mu = S.sum(1, keepdims=True) / n
    sd = np.sqrt(np.maximum((np.where(m, S - mu, 0) ** 2).sum(1, keepdims=True) / n, 1e-16))
    return np.where(m, (S - mu) / sd, 0)


def tagesdepot(D, days, E, je_seite=SEITE, nur=None):
    """Je Tag die besten 15 kaufen und die schlechtesten 15 verkaufen, wilde Coins kleiner. Summe der Betraege = 1.
    nur = Coins, die ueberhaupt in Frage kommen (Tage x Coins), zum Beispiel weil es sie an einer Boerse gibt."""
    M = auswahl(D, max(m[0] for m in MODELLE))[days]
    M = M if nur is None else M & nur
    n, vol = M.sum(1, keepdims=True), D.vol[days]
    r = np.argsort(np.argsort(np.where(M, E, np.inf), 1, kind="stable"), 1, kind="stable")
    s = np.where(M & (r < je_seite), -1.0, np.where(M & (r >= n - je_seite), 1.0, 0.0)) / np.maximum(vol, 0.02) * (vol > 0)
    up, dn = np.clip(s, 0, None), np.clip(-s, 0, None)
    W = 0.5 * up / np.maximum(up.sum(1, keepdims=True), 1e-9) - 0.5 * dn / np.maximum(dn.sum(1, keepdims=True), 1e-9)
    W[(np.abs(E).sum(1) == 0) | (n[:, 0] < max(15, 2 * je_seite))] = 0
    return W


# ------------------------------------------------------------------------------------- Abrechnen
def konto_tag(x, schlimm, hebel):
    """Ergebnis eines Tages mit Hebel. Unterwegs zaehlt der halbe Weg zum schlimmsten Fall (alle Kaeufe am Tief, alle
    Verkaeufe am Hoch). Ist die Sicherheit aufgebraucht, schliesst die Boerse alles: -100 %."""
    return -1.0 if 1 + min(x, schlimm * hebel * 0.5) <= 0.05 * hebel else x
