"""Der Maximum-Bot fuer die Boerse Kraken: dieselben Noten, aber nur Coins, die Kraken Privatkunden in der EU anbietet.

Hier wird nur gelesen und gerechnet: oeffentliche Preise, kein Konto, kein Schluessel, keine Orders. Den Rueckblick dazu
macht forschung/kraken_test.py.
"""
import json
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import daten, kern
from .daten import DAY

HOST = "futures.kraken.com"
SEITE = 8                                                        # Coins je Seite: von rund 100 gleich viel Anteil wie 15 von 200
GROSSE = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT", "ADAUSDT", "AVAXUSDT", "LINKUSDT")
GOLD, AKTIEN = "PF_PAXGUSD", "PF_QQQXUSD"
WETTEN, RUHIG = 3.0, 1.0                                         # volle Stufe: 3-fach Coins gegeneinander, 1-fach grosse Coins + Gold + Aktien
FENSTER = 25                                                     # so viele Tage Kraken-Kerzen braucht die Pruefung eines Coins


def lade(pfad):
    body = daten.get(HOST, pfad)
    return json.loads(body) if body else {}


def kontrakt(symbol):
    """Name bei Binance -> Name bei Kraken: 1000PEPEUSDT -> PF_PEPEUSD."""
    b = daten.norm(symbol[:-4])
    return f"PF_{'XBT' if b == 'BTC' else b}USD"


def kontrakte(auch_alte=False):
    """Alle Dauer-Futures, die Kunden in der EU gerade handeln duerfen. auch_alte = auch die, die bald geloescht werden."""
    return {x["symbol"]: x for x in lade("/derivatives/api/v3/instruments").get("instruments", [])
            if x["symbol"].startswith("PF_") and "europa" in x.get("platformsPermitted", []) and x.get("tradeable")
            and not x.get("suspended") and not x.get("postOnly") and (auch_alte or not x.get("lastTradingTime"))}


def kerzen(symbol, art, seit):
    """Tageskerzen: {Tag in ms: (hoch, tief, schluss, menge)}. art = trade (Handel) oder mark (Referenzpreis)."""
    d = lade(f"/api/charts/v1/{art}/{urllib.parse.quote(symbol)}/1d?from={int(seit) // 1000}")
    return {int(c["time"]): (float(c["high"]), float(c["low"]), float(c["close"]), float(c["volume"])) for c in d.get("candles") or []}


def zinsen(symbol):
    """Zinsen je Tag, als Anteil vom Wert der Position: {Tag in ms: Summe}. Nur Tage, von denen fast alle 24 Zahlungen da sind."""
    tag = {}
    for x in lade(f"/derivatives/api/v3/historical-funding-rates?symbol={symbol}").get("rates") or []:      # Zahlung um 00:00 Uhr gehoert zum Vortag
        tag.setdefault((int(np.datetime64(x["timestamp"][:-1], "ms").astype("int64")) - 1) // DAY * DAY, []).append(x["relativeFundingRate"])
    return {d: sum(v) for d, v in tag.items() if len(v) >= 20}


def handelbar(mark, menge, kurs):
    """Tage x Coins: Ist der Coin auf Kraken wirklich handelbar? An mindestens 5 der letzten 7 Tage gehandelt, seit
    mindestens 14 Tagen dabei und gleich teuer wie bei Binance (sonst ist es ein anderer Coin mit demselben Kuerzel)."""
    q = np.log(mark / kurs)
    abstand = np.min([np.abs(np.nan_to_num(q - np.log(f), nan=99)) for f in (1, 1e-3, 1e-6)], 0)
    gleich = abstand < 0.06
    lief = (np.nan_to_num(menge) > 0) & gleich
    n = np.vstack([np.zeros((7, lief.shape[1]), int), np.cumsum(lief, 0)])
    frueher = np.vstack([np.zeros((14, lief.shape[1]), bool), np.maximum.accumulate(lief, 0)])[:len(lief)]
    return gleich & (n[7:] - n[:-7] >= 5) & frueher


def maske(D, days, liste):
    """Dasselbe fuer die Tage `days`, mit frisch geladenen Kerzen. Nur Coins, die der Bot ueberhaupt in Betracht zieht."""
    a, b = max(0, min(days) - FENSTER + 1), max(days) + 1
    topf = np.flatnonzero(kern.auswahl(D, max(m[0] for m in kern.MODELLE))[days].any(0))
    jobs = [(j, kontrakt(D.syms[j])) for j in topf if kontrakt(D.syms[j]) in liste]
    mark, menge = np.full((b - a, len(D.syms)), np.nan), np.zeros((b - a, len(D.syms)))
    with ThreadPoolExecutor(8) as ex:
        for (j, _), (m, h) in zip(jobs, ex.map(lambda x: [kerzen(x[1], art, D.T[a]) for art in ("mark", "trade")], jobs)):
            for t in range(a, b):
                if int(D.T[t]) in m:
                    mark[t - a, j] = m[int(D.T[t])][2]
                    menge[t - a, j] = h.get(int(D.T[t]), (0, 0, 0, 0))[3]
    return handelbar(mark, menge, D.kurs[a:b])[[t - a for t in days]]


def grosse_coins(T, C, U, t):
    """Die drei staerksten grossen Coins (Lauf ueber 21 Tage), jeden Montag neu gewaehlt. Alles raus, sobald Bitcoin unter
    seinem 100-Tage-Schnitt schliesst. C, U = Schlusskurse und Umsatz in der Reihenfolge von GROSSE. -> {Symbol: Anteil}"""
    montag = t - (int(T[t]) // DAY + 3) % 7
    if montag < 100 or any(not C[k, 0] > C[k - 99:k + 1, 0].mean() for k in range(montag, t + 1)):
        return {}
    lauf = {}
    for j, s in enumerate(GROSSE):
        c = C[montag - 50:montag + 1, j]
        if np.isfinite(c).all() and U[montag - 29:montag + 1, j].mean() >= 2e6 and c[-1] > c[-22] and c[-1] > c[-50:].mean():
            lauf[s] = c[-1] / c[-22] - 1
    return {s: 1 / 3 for s in sorted(lauf, key=lauf.get, reverse=True)[:3]}


def ruhiger_teil(T, names, A, t):
    """Je ein Drittel grosse Coins (mit Bremse), Gold und Nasdaq-100. -> {Kraken-Symbol: Anteil}"""
    j = [names.index(s) for s in GROSSE]
    out = {kontrakt(s): x / 3 for s, x in grosse_coins(T, A[3][:, j], A[4][:, j], t).items()}
    return {**out, GOLD: 1 / 3, AKTIEN: 1 / 3}


def zusammen(wetten, ruhig):
    """Beide Teile bei voller Stufe zusammenzaehlen. Anteile bezogen auf das Konto, minus = Wette auf fallende Kurse."""
    out = {}
    for teil, mal in ((wetten, WETTEN), (ruhig, RUHIG)):
        for s, x in teil.items():
            out[s] = out.get(s, 0.0) + mal * x
    return {s: x for s, x in out.items() if abs(x) > 1e-6}
