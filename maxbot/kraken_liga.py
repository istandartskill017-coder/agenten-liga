"""Der Maximum-Bot mit den Coins, Kursen und Zinsen von Kraken: ein eigenes Spielgeld-Konto in der Liga, damit man beide
Fassungen live vergleichen kann. Hier wird nur gelesen und gerechnet: kein Konto, kein Schluessel, keine Orders.

Gleicher Fahrplan wie gehirn.py: neue Tage abrechnen, dann entscheiden, ausgefuehrt wird zum naechsten Tagesschluss
(00:00 Uhr UTC). Ergebnis: state/maxbot_kraken.json, gelesen von run_live.py.
"""
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from . import daten, kern, kraken
from .daten import DAY, day_text

STATE = os.path.join(daten.ROOT, "state", "maxbot_kraken.json")


def runden(w):
    return {s: round(float(x), 6) for s, x in sorted(w.items()) if abs(x) > 5e-7}


def tage(symbol, seit):
    """Was ein Kontrakt ab dem Tag `seit` brachte: {Tag: (Kurs, Zinsen, Tief, Hoch)}, alles als Anteil vom Schluss am Vortag."""
    k, zins = kraken.kerzen(symbol, "mark", seit - DAY), kraken.zinsen(symbol)
    return {t: (c / k[t - DAY][2] - 1, zins.get(t, 0.0), tief / k[t - DAY][2] - 1, hoch / k[t - DAY][2] - 1)
            for t, (hoch, tief, c, _) in k.items() if t - DAY in k}


def abrechnen(Z, t, markt):
    """Tag t (in ms) abrechnen und danach den letzten Plan ausfuehren, der vor seinem Schluss feststand."""
    haelt, r, schlimm = Z["haelt"], 0.0, 0.0
    da = {s: markt[s][t] for s in haelt if t in markt.get(s, {})}  # was fehlt, wurde geloescht: keine Bewegung, faellt heraus
    if len(da) < 0.8 * len(haelt):
        raise ValueError(f"Kraken liefert fuer {day_text(t)} nur Kurse zu {len(da)} von {len(haelt)} Positionen")
    for s, (kurs, zins, tief, hoch) in da.items():
        r += haelt[s] * (kurs - zins)
        schlimm += haelt[s] * (tief if haelt[s] > 0 else hoch)
    jetzt, umschlag = {s: haelt[s] * (1 + da[s][0]) / max(1 + r, 0.05) for s in da}, 0.0
    fertig = [z for z in Z["ziele"] if z["gemacht"] < t + DAY]
    if fertig:
        neu = fertig[-1]["w"]
        umschlag = sum(abs(neu.get(s, 0.0) - jetzt.get(s, 0.0)) for s in {*neu, *jetzt})
        jetzt, Z["ziele"], Z["seit"] = dict(neu), [z for z in Z["ziele"] if z not in fertig], Z["seit"] or day_text(t)
    brutto = max(sum(map(abs, haelt.values())), 1e-9)
    x = kern.konto_tag(r - kern.KOSTEN * umschlag, schlimm / brutto, brutto)
    Z["wert"] *= 1 + x
    Z["haelt"], Z["tag"] = runden(jetzt), day_text(t)
    if x <= -1:
        Z["pleite"] = Z["tag"]
    Z["verlauf"] = (Z["verlauf"] + [[Z["tag"], round(Z["wert"], 6), round(x, 6), round(umschlag, 4)]])[-800:]
    return Z


def entscheiden(Z, D, T, names, A, coefs, now):
    """Plan bei voller Stufe: die Wetten der letzten 5 Tage (je ein Fuenftel, 3-fach) und der ruhige Teil (1-fach)."""
    ende = len(D.T) - 1
    days = [t for t in range(ende - kern.TAGE + 1, ende + 1) if day_text(D.T[t]) not in Z["depots"]]
    nur = kraken.maske(D, days, kraken.kontrakte())
    if nur.sum(1).min() < 40:
        raise ValueError(f"Kraken liefert nur Kurse zu {nur.sum(1).min()} Coins")
    W = kern.tagesdepot(D, days, kern.meinung(D, days, coefs), kraken.SEITE, nur)
    for k, t in enumerate(days):
        Z["depots"][day_text(D.T[t])] = runden({kraken.kontrakt(D.syms[j]): W[k, j] for j in np.flatnonzero(W[k])})
    Z["depots"] = {d: Z["depots"][d] for d in sorted(Z["depots"])[-kern.TAGE:]}
    wetten = {}
    for depot in Z["depots"].values():
        for s, x in depot.items():
            wetten[s] = wetten.get(s, 0.0) + x / kern.TAGE
    w = kraken.zusammen(wetten, kraken.ruhiger_teil(T, names, A, ende))
    Z["ziele"].append({"gemacht": int(now), "tag": day_text(D.T[ende]), "w": runden(w)})
    Z["coins"] = int((kern.auswahl(D, 200)[ende] & nur[-1]).sum())
    return Z


def schritt(Z, D, T, names, A, coefs, now, laden=tage):
    """Alle neuen Tage abrechnen, dann entscheiden. Ohne neuen Tag passiert nichts."""
    if Z is None:
        tag = day_text(D.T[-1])
        Z = {"start": tag, "tag": tag, "wert": 1.0, "haelt": {}, "ziele": [], "depots": {}, "verlauf": [], "pleite": None, "seit": None}
    else:
        neu = [int(t) for t in D.T if day_text(t) > Z["tag"]]
        if not neu:
            return Z
        alle = sorted({*Z["haelt"], *(s for z in Z["ziele"] for s in z["w"])})
        with ThreadPoolExecutor(8) as ex:
            markt = dict(zip(alle, ex.map(lambda s: laden(s, neu[0]), alle)))
        for t in neu:
            abrechnen(Z, t, markt)
    return entscheiden(Z, D, T, names, A, coefs, now)
