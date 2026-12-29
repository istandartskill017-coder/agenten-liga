"""Bringen neue Datenquellen noch mehr? Offene Wetten, Top-Trader und der Handel mit echten Coins (Spot) als zweite Stimme.

    python forschung/neue_daten.py     # erst maxbot_test.py; beim ersten Mal rund 20 Minuten (laedt 420.000 kleine Dateien)

Ausgesucht wurde mit den Tagen von Juli 2022 bis Ende 2024. Nur was dort half, wurde danach einmal mit 2025 und 2026
geprueft -> .cache/maxbot/neue_daten.json
"""
import http.client
import io
import json
import os
import re
import sys
import time
import urllib.parse
import warnings
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from multiprocessing import Pool  # noqa: E402

from forschung.maxbot_test import CACHE, SIEGEL, laden, lauf, spaeter, verteilt, zahlen  # noqa: E402
from maxbot import daten, kern  # noqa: E402
from maxbot.daten import DAY, day_ms, day_text  # noqa: E402

warnings.filterwarnings("ignore", category=RuntimeWarning)
AB, LAUT = "2022-07-01", 0.5                                      # erster Tag des Vergleichs; Lautstaerke der zweiten Stimme
START = {"wetten": "2021-12-20", "spot": "2020-03-01"}            # ab wann es genug Daten zum Lernen gibt


# ------------------------------------------------------------------------------------- Laden
def holen(con, path):
    """Datei ueber eine offen gehaltene Verbindung. None = gibt es nicht, False = nach fuenf Versuchen nicht geladen."""
    for k in range(5):
        try:
            con[0] = con[0] or http.client.HTTPSConnection("data.binance.vision", timeout=30)
            con[0].request("GET", urllib.parse.quote(path), headers={"User-Agent": "Mozilla/5.0"})
            r = con[0].getresponse()
            body = r.read()
            if r.status in (200, 403, 404):
                return body if r.status == 200 else None
        except (OSError, http.client.HTTPException):
            pass
        con[0] = None
        time.sleep(0.3 * (k + 1))
    return False


def zeilen(body):
    z = zipfile.ZipFile(io.BytesIO(body))
    return [x.split(",") for x in z.read(z.namelist()[0]).decode().replace('"', "").splitlines() if x[:1].isdigit()]


def lies_wetten(body):
    """288 Werte am Tag -> offene Wetten (Ende, Schnitt, in $) und Kaeufer/Verkaeufer-Verhaeltnisse (Ende, Schnitt)."""
    x = np.array([[float(v) if v else np.nan for v in q[2:8]] for q in sorted(zeilen(body)) if len(q) >= 8]).reshape(-1, 6)
    x[x <= 0] = np.nan

    def ende(c):
        g = c[np.isfinite(c)]
        return g[-1] if len(g) else np.nan

    def schnitt(c):
        g = c[np.isfinite(c)]
        return g.mean() if len(g) else np.nan
    return [ende(x[:, 0]), schnitt(x[:, 0]), ende(x[:, 1])] + [f(x[:, k]) for k in (2, 3, 4) for f in (ende, schnitt)] + [schnitt(np.log(x[:, 5]))]


def paket(args):
    art, jobs = args

    def one(part):
        con, out = [None], []
        for path, key in part:
            body = holen(con, path)
            if body:
                out.append((key, lies_wetten(body) if art == "wetten" else [(int(q[0]) // (1000 if len(q[0]) > 13 else 1), *(float(q[k]) for k in (4, 7, 10))) for q in zeilen(body)]))
            elif body is False:
                out.append((key, None))
        return out
    with ThreadPoolExecutor(32) as ex:
        return [x for part in ex.map(one, [jobs[k::32] for k in range(32)]) for x in part]


def alle(art, jobs):
    """Alle Dateien laden, 8 Prozesse mit je 32 Verbindungen."""
    np.random.default_rng(0).shuffle(jobs)
    jobs, lost = [(str(p), tuple(int(x) for x in np.atleast_1d(k))) for p, k in jobs], 0
    with Pool(8) as pool:
        for out in pool.imap_unordered(paket, [(art, jobs[q:q + 1600]) for q in range(0, len(jobs), 1600)]):
            for key, w in out:
                lost += w is None
                if w is not None:
                    yield key, w
    print(f"{art}: {len(jobs)} Dateien, {lost} nicht geladen", flush=True)


def wetten(D, tage=None):
    """Tageswerte aller Coins, die in den naechsten 35 Tagen zu den 200 groessten gehoeren. Gibt es seit Dezember 2021."""
    M = kern.auswahl(D, 200)
    need = np.zeros_like(D.live)
    for k in range(36):
        need[:len(M) - k] |= M[k:]
    rows = tage if tage is not None else range(kern.index(D, day_ms("2021-12-01")), len(D.T))
    jobs = [(f"/data/futures/um/daily/metrics/{D.syms[j]}/{D.syms[j]}-metrics-{day_text(D.T[t])}.zip", (t, j)) for t in rows for j in np.flatnonzero(need[t] & D.live[t])]
    B = np.full((10, len(D.T), len(D.syms)), np.nan, np.float32)
    for (t, j), w in alle("wetten", jobs):
        B[:, t, j] = w
    return B


def spot(D, monate=None):
    """Tageskerzen des Handels mit echten Coins: Kurs, Umsatz, Kaeufer. 1000PEPE heisst dort PEPE."""
    month, jobs, faktor = D.T.astype("datetime64[ms]").astype("datetime64[M]").astype(str), [], {}
    for j, s in enumerate(D.syms):
        m = re.match(r"^(1000000|1000|1M)(.+)$", s)
        name, faktor[j] = (m.group(2), {"1000000": 1e6, "1000": 1e3, "1M": 1e6}[m.group(1)]) if m else (s, 1.0)
        jobs += [(f"/data/spot/monthly/klines/{name}/1d/{name}-1d-{x}.zip", j) for x in np.unique(month[D.live[:, j]]) if monate is None or x in monate]
    A = np.full((3, len(D.T), len(D.syms)), np.nan)
    for (j,), rows in alle("spot", jobs):
        for ms, c, q, b in rows:
            t = kern.index(D, ms)
            if 0 <= t < len(D.T) and D.live[t, j]:
                A[:, t, j] = c * faktor[j], q, b
    return A


def gemerkt(name, bauen, D):
    path = os.path.join(CACHE, name + ".npy")
    if not os.path.exists(path):
        np.save(path, bauen(D))
    return np.load(path)


# ------------------------------------------------------------------------------------- Kennzahlen
def kennzahlen_wetten(D):
    F, L = (lambda x: pd.DataFrame(np.where(D.live, x, np.nan))), np.log
    oi, oim, oiv, ta, tam, tp, tpm, gl, glm, tk = (F(x) for x in gemerkt("wetten", wetten, D))
    p, u, S = F(np.cumsum(np.log1p(np.vstack([np.zeros((1, D.nxt.shape[1])), D.nxt[:-1]])), 0)), F(D.umsatz), {}
    for k in (1, 3, 7, 14, 30):
        x, y = L(oi).diff(k), p.diff(k)
        S[f"oi{k}"], S[f"oi_kurs{k}"], S[f"oi_richtung{k}"] = x, x - y, x * np.sign(y)
    S["oi_umsatz"] = L(oiv) - L(u)
    S["oi_umsatz_neu"] = S["oi_umsatz"] - S["oi_umsatz"].rolling(30, 10).mean()
    S["oi_spitze"], S["oi_boden"] = L(oi) - L(oi.rolling(60, 20).max()), L(oi) - L(oi.rolling(60, 20).min())
    for n, last, mean in (("konten", ta, tam), ("wert", tp, tpm), ("alle", gl, glm)):   # Top-Trader nach Konten, nach Wert, alle Konten
        x = L(mean)
        S[n], S[n + "_ende"] = x, L(last) - x
        for k in (1, 3, 7, 14):
            S[f"{n}{k}"] = x.diff(k)
        S[n + "_z"] = (x - x.rolling(30, 10).mean()) / x.rolling(30, 10).std()
    S["wert_alle"], S["wert_konten"], S["konten_alle"] = L(tpm) - L(glm), L(tpm) - L(tam), L(tam) - L(glm)
    for k in (3, 7):
        S[f"wert_alle{k}"] = S["wert_alle"].diff(k)
    S["aktiv"] = tk
    for k in (3, 7, 14):
        S[f"aktiv{k}"] = tk.rolling(k, max(1, k // 2)).mean()
    S["aktiv_neu"], S["oi_unruhe"] = tk - tk.rolling(14, 7).mean(), L(oi).diff().rolling(14, 7).std()
    return S


def kennzahlen_spot(D):
    T, names, A, _ = daten.load()
    B = kern.leben(T, names, A, daten.known_coins())[1]
    F, L = (lambda x: pd.DataFrame(np.where(D.live, x, np.nan))), (lambda x: np.log(x.where(x > 0)))
    c, q, b = (F(x) for x in gemerkt("spot", spot, D))
    fc, fq, fb = (F(B[k]) for k in (3, 4, 5))
    mean, S = (lambda x, k: x.rolling(k, {7: 3, 30: 10, 90: 40}[k]).mean()), {}
    v = L(q) - L(fq)
    S["anteil"], S["anteil30"], S["anteil_neu"], S["anteil7_30"] = v, L(mean(q, 30)) - L(mean(fq, 30)), v - mean(v, 30), mean(v, 7) - mean(v, 30)
    kauf, mehr = b / q, b / q - fb / fq
    for k in (1, 3, 7, 14, 30):
        S[f"kauf{k}"], S[f"kauf_abstand{k}"] = (x.rolling(k, max(1, k // 2)).mean() for x in (kauf, mehr))
    S["kauf_neu"] = kauf - mean(kauf, 30)
    z = (L(fc) - L(c)).clip(-0.05, 0.05)
    S["abstand"], S["abstand7"], S["abstand_neu"] = z, mean(z, 7), z - z.rolling(14, 5).mean()
    S["umsatz1_30"], S["umsatz7_30"], S["umsatz30_90"] = L(q) - L(mean(q, 30)), L(mean(q, 7)) - L(mean(q, 30)), L(mean(q, 30)) - L(mean(q, 90))
    S["ohne_spot"] = F(c.isna().to_numpy().astype(float))
    return S


# ------------------------------------------------------------------------------------- Lernen und vergleichen
def stimme(job):
    """Eigene Abstimmung nur mit den neuen Kennzahlen, gleicher Aufbau wie im Bot: jeden Monat neu gelernt, nur aus der Vergangenheit."""
    art, k, bis = job
    D, modell = laden(), kern.MODELLE[k]
    S = (kennzahlen_wetten if art == "wetten" else kennzahlen_spot)(D)
    D.X, kern.LERNSTART = np.stack([x.to_numpy(np.float32) for x in S.values()]), START[art]
    M = kern.auswahl(D, modell[0])
    R = kern.raenge(D, M, list(range(len(D.T)))) * np.float32((100 / len(D.X)) ** 0.5)      # gleich stark gemischt wie bei 100 Kennzahlen
    lern, phi, N = kern.Lerner(D, modell, M, R), kern.mischer(len(D.X), modell[2]), np.zeros((len(D.T), len(D.syms)), np.float32)
    month = np.array([day_text(t + DAY)[:7] for t in D.T])
    for m in np.unique(month[(month >= "2022-03") & (month <= bis)]):
        days = np.flatnonzero(month == m)
        c = lern.bis(days[0] - modell[1]).gewichte()
        for t in days:
            i = np.flatnonzero(M[t])
            if len(i):
                N[t, i] = phi(R[:, t, i].T) @ c
    return kern.note(N)


def main():
    t0 = time.time()
    D = laden()
    kennzahlen_wetten(D), kennzahlen_spot(D)                       # laedt beim ersten Mal alles herunter
    print(f"Daten bereit, {time.time() - t0:.0f} s", flush=True)
    base, days, end = kern.auswahl(D, 200), np.arange(len(D.T)), day_text(D.T[-1] + DAY)
    E = np.load(os.path.join(CACHE, "noten.npz"))["E"]
    rechne = lambda E, a, b: zahlen(*lauf(D, spaeter(verteilt(kern.tagesdepot(D, days, E))), a, b))
    mit = lambda N: kern.note(kern.note(E) + LAUT * kern.note(N)) * base
    bis = {"wetten": end[:7], "spot": SIEGEL[:4] + "-01"}          # Spot fiel schon im Entwurf durch, dort blieb 2025/2026 zu
    with Pool(4) as p:
        r = p.map(stimme, [(art, k, bis[art]) for art in START for k in range(4)], chunksize=1)
    N = {art: sum(r[4 * q:4 * q + 4]) / 4 * base for q, art in enumerate(START)}
    out = {"end": end, "bisher": {"entwurf": rechne(E, AB, SIEGEL), "pruefung": rechne(E, SIEGEL, end)}}
    for art in START:
        out[art] = {"allein": rechne(N[art], AB, SIEGEL), "entwurf": rechne(mit(N[art]), AB, SIEGEL), "pruefung": rechne(mit(N[art]), SIEGEL, end) if art == "wetten" else None}
    json.dump(out, open(os.path.join(CACHE, "neue_daten.json"), "w"))
    for k, v in out.items():
        if k != "end":
            print(f"{k:8s} " + " | ".join(f"{z} {x['year']:+.0%} tief {x['low']:.0%} Sharpe {x['sharpe']:.2f}" for z, x in v.items() if x))
    print(f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
