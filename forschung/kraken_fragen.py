"""Drei Fragen zum Maximum-Bot auf Kraken: Gibt es eine bessere Boerse? Wie viel Geld braucht er? Wie oft ist man im Minus?

    python forschung/kraken_test.py       # vorher
    python forschung/kraken_fragen.py     # rund 30 Sekunden -> .cache/maxbot/fragen.json

Die Listen der Boersen sind von heute und kommen aus ihren oeffentlichen Schnittstellen. Fuer frueher sind sie deshalb
geschoent (Coins, die heute gefragt sind), aber fuer alle Boersen gleich: Es zaehlt der Vergleich.
"""
import contextlib
import io
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402

from forschung import kraken_test as kt, maxbot_test as mt  # noqa: E402
from maxbot import daten, kern, kraken  # noqa: E402
from maxbot.daten import DAY, day_ms, day_text  # noqa: E402

OUT = os.path.join(mt.CACHE, "fragen.json")
DOLLAR = 1.16                                                    # je Euro, Ende Dezember 2026
BETRAEGE = (100, 200, 500, 1000, 10000)


def hole(url, body=None):
    r = urllib.request.Request(url, json.dumps(body).encode() if body else None, {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, timeout=30))


def spanne(b, a):
    """Halber Abstand zwischen Kauf- und Verkaufskurs, als Anteil vom Preis."""
    b, a = float(b or 0), float(a or 0)
    return (a - b) / (a + b) if 0 < b <= a else None


def listen():
    """{Boerse: {Coin: halbe Spanne oder None}}"""
    T = hole("https://futures.kraken.com/derivatives/api/v3/tickers")["tickers"]
    da = kraken.kontrakte()
    aus = {"Kraken": {"BTC" if x["symbol"] == "PF_XBTUSD" else x["symbol"][3:-3]: spanne(x.get("bid"), x.get("ask")) for x in T if x["symbol"] in da}}
    t = {x["instId"]: x for x in hole("https://eea.okx.com/api/v5/market/tickers?instType=FUTURES")["data"]}
    aus["OKX Europa"] = {x["uly"].split("-")[0]: spanne(t[x["instId"]]["bidPx"], t[x["instId"]]["askPx"])
                         for x in hole("https://eea.okx.com/api/v5/public/instruments?instType=FUTURES")["data"]
                         if x["instId"] in t and int(x["expTime"] or 0) > day_ms("2030-01-01")}
    aus["Backpack"] = {x["baseSymbol"]: None for x in hole("https://api.backpack.exchange/api/v1/markets") if x.get("marketType") == "PERP"}
    aus["Bitstamp"] = {x["base_currency"]: None for x in hole("https://www.bitstamp.net/api/v2/markets/") if x["market_symbol"].endswith("-perp")}
    m, c = hole("https://api.hyperliquid.xyz/info", {"type": "metaAndAssetCtxs"})
    aus["Hyperliquid (ohne EU-Zulassung)"] = {u["name"]: spanne(*(x.get("impactPxs") or (0, 0))) for u, x in zip(m["universe"], c) if not u.get("isDelisted")}
    return {b: {daten.norm(s[1:] if s[0] == "k" and s[1:].isupper() else s): v for s, v in d.items()} for b, d in aus.items()}


def kleines_konto(W, K, preis, lot, euro, a, b):
    """Tag fuer Tag mit den Mindestmengen von Kraken. Aenderungen unter 5 $ fallen aus, wie im echten Programm."""
    geld = hoch = euro * DOLLAR
    tief, x = 0.0, np.zeros(W.shape[1])
    for t in range(a, b):
        g = lot * preis[t]
        g = np.where(np.isfinite(g) & (g > 0), g, 1.0)            # geloeschte Kontrakte: Schritte von 1 $
        soll = np.round(W[t] * geld / g) * g
        d = np.where((np.abs(soll - x) >= 5) | (soll == 0), soll - x, 0.0)
        x = x + d
        geld += float((x * K.tr[t]).sum()) - kern.KOSTEN * np.abs(d).sum()
        x, hoch = x * (1 + K.nxt[t]), max(hoch, geld)
        tief = min(tief, geld / hoch - 1)
    return [geld / DOLLAR, tief]


def main():
    T, names, A, _ = daten.load()
    D = kern.bereit(T, names, A, daten.known_coins())
    E, H = np.load(os.path.join(mt.CACHE, "noten.npz"))["E"], kt.historie(D)
    K, ruhig, tage, ende = kt.markt(D, H), kt.ruhig_spalten(D, T, names, A), list(range(len(D.T))), day_text(D.T[-1] + DAY)
    leer, topf, out = np.zeros((len(T), 2)), kern.auswahl(D, 200)[-1], {"ende": ende, "topf": 0, "boersen": {}, "betrag": {}, "start": {}}
    voll = lambda nur: mt.spaeter(kraken.WETTEN * np.column_stack([mt.verteilt(kern.tagesdepot(D, tage, E, kraken.SEITE, nur)), leer]) + kraken.RUHIG * ruhig)
    f = lambda r: {"year": r["year"], "low": r["low"], "years": r["years"]}

    # 1. Boersen: ueberall dieselben Kurse (Binance), nur die Auswahl ist eine andere
    B = type(K)(T=D.T, **{k: np.column_stack([np.nan_to_num(getattr(D, k)), getattr(K, k)[:, -2:]]) for k in ("nxt", "tr", "lo", "hi")})
    koepfe, out["topf"] = np.array([daten.norm(s[:-4]) for s in D.syms]), int(topf.sum())
    for b, d in listen().items():
        da = np.array([k in d for k in koepfe])
        s = [d[k] for k in koepfe[topf & da] if d[k] is not None]
        r = out["boersen"][b] = {"coins": int((topf & da).sum()), "spanne": float(np.mean(s)) if s else None}
        if r["coins"] >= 40:
            W = voll(np.broadcast_to(da, (len(T), len(da)))) / 4
            r["gleiche Kosten"] = f(mt.zahlen(*mt.lauf(B, W, kt.SIEGEL, ende, 4.0)))
            if s:
                r["Kosten dort"] = f(mt.zahlen(*mt.lauf(B, W, kt.SIEGEL, ende, 4.0, 0.0005 + r["spanne"])))
        print(b, json.dumps(r, default=str))

    # 2. Betrag: mit den echten Mindestmengen
    W = voll(kraken.handelbar(H.mark, H.menge, D.kurs))
    lots = {x["symbol"]: 10.0 ** -x["contractValueTradePrecision"] for x in kraken.lade("/derivatives/api/v3/instruments")["instruments"] if "contractValueTradePrecision" in x}
    lot = np.array([lots.get(n, np.nan) for n in [kraken.kontrakt(s) for s in D.syms] + [kraken.GOLD, kraken.AKTIEN]])
    preis = np.column_stack([np.where(np.isfinite(H.mark), H.mark, D.kurs), np.full(len(T), 4400.0), np.full(len(T), 620.0)])
    i, m, j = kern.index(D, day_ms("2025-01-01")) - 1, kern.index(D, day_ms("2026-01-01")) - 1, len(D.T) - 1
    for stufe in (1, 2, 3):
        out["betrag"][stufe] = {e: [kleines_konto(W * stufe / 3, K, preis, lot, e, *x) for x in ((i, m), (m, j))] for e in BETRAEGE}
        print("Stufe", stufe, {e: f"2025: {x[0][0]:.0f} € ({x[0][1]:.0%}), 2026: {x[1][0]:.0f} € ({x[1][1]:.0%})" for e, x in out["betrag"][stufe].items()})

    # 3. Starttage: jeder Tag seit Juli 2022 einmal als erster Tag
    with contextlib.redirect_stdout(io.StringIO()):
        drei = mt.drei_maerkte(D)
    reihen = {"Liga": mt.lauf(D, mt.spaeter(mt.verteilt(kern.tagesdepot(D, tage, E))), kt.START, ende, 3, extra=drei)}
    reihen.update({f"Kraken, Stufe {s}": mt.lauf(K, W / 4, kt.START, ende, 4 * s / 3) for s in (3, 2, 1)})
    out["kurven"] = {n: [[int(a), float(b)] for a, b in zip(t, x)] for n, (x, t) in reihen.items()}
    for n, (x, _) in reihen.items():
        y = np.insert(np.cumsum(np.log1p(x)), 0, 0)
        out["start"][n] = {}
        for h, wie in ((30, "1 Monat"), (91, "3 Monate"), (182, "6 Monate"), (365, "1 Jahr")):
            z = np.exp(y[h:] - y[:-h]) - 1
            out["start"][n][wie] = [float(np.mean(z < 0)), float(np.median(z)), float(z.min()), float(z.max())]
        print(n, {k: f"{v[0]:.0%} im Minus, Mitte {v[1]:+.0%}, schlimmster {v[2]:+.0%}" for k, v in out["start"][n].items()})
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
