"""Was kostet eine Order auf Kraken: sofort zuschlagen oder sich geduldig zum besseren Preis anstellen?

    python forschung/kraken_geduld.py 12 2      # 12 Minuten Geduld, 2 Durchgaenge -> .cache/maxbot/geduld.json

Es wird nichts bestellt, nur zugesehen. Fuer jeden Coin, den der Bot handeln darf, stellt er sich in Gedanken einmal als
Kaeufer beim besten Kaufkurs und einmal als Verkaeufer beim besten Verkaufskurs an, alle zwei Minuten neu. Streng gerechnet:
Als ausgefuehrt gilt eine Order erst, wenn echte Geschaefte zu einem noch schlechteren Kurs stattfanden oder beim selben Kurs
alles weggekauft wurde, was vor ihm in der Schlange stand. Was am Ende uebrig ist, wird sofort gehandelt.
Kosten = Abstand zur Mitte zwischen Kauf- und Verkaufskurs beim Start, plus Gebuehr (0,02 % beim Anstellen, sonst 0,05 %).
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402

from maxbot import daten, kern, kraken  # noqa: E402

OUT = os.path.join(ROOT, ".cache", "maxbot", "geduld.json")
MAKER, TAKER, NEU, GROESSE = 0.0002, 0.0005, 120, 20.0           # Gebuehren, Sekunden bis er sich neu anstellt, Order in $


def preise(namen):
    f = lambda x, k: float(x.get(k) or 0)
    return {x["symbol"]: (f(x, "bid"), f(x, "ask"), f(x, "bidSize"), f(x, "askSize")) for x in kraken.lade("/derivatives/api/v3/tickers")["tickers"]
            if x["symbol"] in namen and 0 < f(x, "bid") < f(x, "ask")}


def geschaefte(s):
    return s, [(x["time"], float(x["price"]), float(x["size"])) for x in kraken.lade(f"/derivatives/api/v3/history?symbol={s}").get("history") or []]


def durchgang(namen, minuten, ex):
    P = preise(namen)
    uhr = lambda: time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime())
    mitte = {s: (p[0] + p[1]) / 2 for s, p in P.items()}
    offen = {(s, seite): (p[0] if seite > 0 else p[1], p[2] if seite > 0 else p[3], uhr()) for s, p in P.items() for seite in (1, -1)}
    fertig, ende = {}, time.time() + 60 * minuten
    while offen and time.time() < ende:
        time.sleep(min(NEU, max(1, ende - time.time())))
        H, Q = dict(ex.map(geschaefte, sorted({s for s, _ in offen}))), preise(namen)
        for (s, seite), (kurs, davor, seit) in list(offen.items()):
            t = [(p, q) for z, p, q in H[s] if z > seit]
            if any((p - kurs) * seite < 0 for p, _ in t) or sum(q for p, q in t if p == kurs) >= davor + GROESSE / kurs:
                fertig[s, seite] = (kurs / mitte[s] - 1) * seite + MAKER, 1
                del offen[s, seite]
            elif s in Q:
                b, a, vb, va = Q[s]
                neu = b if seite > 0 else a
                if neu != kurs:                                  # Kurs ist weitergezogen: neu anstellen
                    offen[s, seite] = neu, vb if seite > 0 else va, uhr()
    Q = preise(namen)
    for s, seite in offen:                                       # Geduld zu Ende: sofort handeln
        if s in Q:
            fertig[s, seite] = ((Q[s][1] if seite > 0 else Q[s][0]) / mitte[s] - 1) * seite + TAKER, 0
    sofort = {s: (p[1] - p[0]) / 2 / mitte[s] + TAKER for s, p in P.items()}
    return [[s, sofort[s], fertig[s, 1][0], fertig[s, -1][0], fertig[s, 1][1], fertig[s, -1][1]] for s in P if (s, 1) in fertig and (s, -1) in fertig]


def main(minuten=12, mal=2):
    T, names, A, _ = daten.load()
    D = kern.bereit(T, names, A, daten.known_coins())
    da = kraken.kontrakte()
    namen = {kraken.kontrakt(D.syms[j]) for j in np.flatnonzero(kern.auswahl(D, 200)[-1])} & set(da)
    with ThreadPoolExecutor(8) as ex:
        out = [z for _ in range(mal) for z in durchgang(namen, minuten, ex)]
    X = np.array([z[1:] for z in out])
    paar = X[:, 1:3].mean(1)                                     # Kauf und Verkauf zusammen: der Lauf des Marktes hebt sich auf
    json.dump({"zeit": time.strftime("%Y-%m-%d %H:%M"), "minuten": minuten, "werte": out}, open(OUT, "w"))
    print(f"{len(namen)} Coins, {len(X)} Paare, {minuten} Minuten Geduld | sofort {X[:, 0].mean():.3%} (Mitte {np.median(X[:, 0]):.3%}) | geduldig {paar.mean():.3%} "
          f"+- {paar.std() / len(paar) ** 0.5:.3%} (Mitte {np.median(paar):.3%}) | geduldig ausgefuehrt {X[:, 3:].mean():.0%}")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:3]))
