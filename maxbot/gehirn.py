"""Ein Tag im Leben des Maximum-Bots:  python -m maxbot.gehirn   (nur Spielgeld, keine Boerse, keine Schluessel)

Vormittags liegt die Tagesdatei von gestern bereit. Damit rechnet er gestern ab, lernt am Monatsanfang neu und legt fest,
was zum naechsten Tagesschluss (00:00 Uhr UTC) gekauft und verkauft wird. Diese Entscheidung steht im Repo, bevor der Kurs
feststeht, zu dem sie ausgefuehrt wird. Ergebnis: state/maxbot.json, gelesen von run_live.py.
"""
import json
import os
import sys
import time

import numpy as np

from . import daten, kern, kraken_liga, neu
from .daten import DAY, day_text

STATE = os.path.join(daten.ROOT, "state", "maxbot.json")
MODELL = os.path.join(daten.ROOT, "state", "maxbot_modell.npz")
LIGA = os.path.join(daten.ROOT, "state", "league.json")
HEBEL = 3


def runden(w):
    return {s: round(float(x), 6) for s, x in w.items() if abs(x) > 5e-7}


def monat(D, t):
    """Fuer welchen Monat gilt eine Entscheidung vom Schluss des Tages t?"""
    return day_text(D.T[t] + DAY)[:7]


def lernen(D, m, say=print):
    """Alle Modelle fuer den Monat `m` neu lernen, nur aus Tagen, deren Ergebnis davor schon feststand."""
    first = next(t for t in range(len(D.T)) if monat(D, t) == m)
    out, t0, ranks = [], time.time(), {}
    for modell in kern.MODELLE:
        n = modell[0]
        if n not in ranks:
            M = kern.auswahl(D, n)
            ranks[n] = M, kern.raenge(D, M, list(range(len(D.T))))
        M, R = ranks[n]
        out.append(kern.Lerner(D, modell, M, R).bis(first - modell[1]).gewichte())
        say(f"Modell {modell} gelernt, {time.time() - t0:.0f} s")
    return np.array(out, np.float32)


def abrechnen(Z, D, t, drei=0.0):
    """Tag t abrechnen und danach die letzte Entscheidung ausfuehren, die vor seinem Schluss feststand."""
    pos = {}
    for j, s in enumerate(D.syms):                                # Spalte des Coins, der gestern gehandelt wurde
        if D.live[t - 1, j]:
            pos[s] = j
    held, r, worst, drift = Z["haelt"], 0.0, 0.0, {}
    for s, w in held.items():
        j = pos.get(s)
        if j is None:
            continue                                              # Coin gibt es nicht mehr: keine Bewegung, faellt heraus
        r += w * D.tr[t - 1, j]
        worst += w * (D.lo if w > 0 else D.hi)[t - 1, j]
        drift[s] = w * (1 + D.nxt[t - 1, j])
    close, umschlag = int(D.T[t]) + DAY, 0.0
    ready = [z for z in Z["ziele"] if z["gemacht"] < close]
    if ready:
        new = ready[-1]["w"]
        umschlag = sum(abs(new.get(s, 0.0) - drift.get(s, 0.0)) for s in {*new, *drift})
        held = dict(new)
        Z["ziele"] = [z for z in Z["ziele"] if z["gemacht"] >= close]
        Z["seit"] = day_text(D.T[t])
    else:
        held = drift
    netto = r - kern.KOSTEN * umschlag
    x3 = kern.konto_tag(HEBEL * netto + drei, worst, HEBEL)
    Z["wert1"] *= 1 + netto
    Z["wert3"] *= 1 + x3
    Z["haelt"], Z["tag"] = runden(held), day_text(D.T[t])
    if x3 <= -1:
        Z["pleite"] = Z["tag"]
    Z["verlauf"] = (Z["verlauf"] + [[Z["tag"], round(Z["wert1"], 6), round(Z["wert3"], 6), round(netto, 6), round(umschlag, 4)]])[-800:]
    return Z


def entscheiden(Z, D, coefs, now):
    """Neues Ziel aus den Depots der letzten 5 Tage (je ein Fuenftel). Fehlende Tage werden beim Start nachgerechnet."""
    end = len(D.T) - 1
    days = [t for t in range(end - kern.TAGE + 1, end + 1) if day_text(D.T[t]) not in Z["depots"]]
    W = kern.tagesdepot(D, days, kern.meinung(D, days, coefs))
    for k, t in enumerate(days):
        Z["depots"][day_text(D.T[t])] = runden({D.syms[j]: W[k, j] for j in np.flatnonzero(W[k])})
    keep = sorted(Z["depots"])[-kern.TAGE:]
    Z["depots"] = {d: Z["depots"][d] for d in keep}
    w = {}
    for d in keep:
        for s, x in Z["depots"][d].items():
            w[s] = w.get(s, 0.0) + x / kern.TAGE
    Z["ziele"].append({"gemacht": int(now), "tag": day_text(D.T[end]), "w": runden(w)})
    return Z


def wert_drei():
    """Aktueller Wert des Drei-Maerkte-Agenten aus der Liga: Sein Ergebnis kommt beim Maximum-Bot dazu."""
    try:
        return json.load(open(LIGA, encoding="utf-8"))["agents"]["three_markets"]["equity"]
    except (OSError, KeyError, ValueError):
        return None


def schritt(Z, D, now, drei, coefs_for):
    """Alle neuen Tage abrechnen, dann entscheiden. Ohne neuen Tag passiert nichts."""
    if Z is None:
        Z = {"start": day_text(D.T[-1]), "tag": day_text(D.T[-1]), "wert1": 1.0, "wert3": 1.0, "haelt": {}, "ziele": [],
             "depots": {}, "verlauf": [], "drei": drei, "pleite": None, "seit": None}
    else:
        new = [t for t in range(1, len(D.T)) if day_text(D.T[t]) > Z["tag"]]
        if not new:
            return Z
        for t in new:
            extra = drei / Z["drei"] - 1 if t == new[-1] and drei and Z["drei"] else 0.0
            Z = abrechnen(Z, D, t, extra)
        Z["drei"] = drei or Z["drei"]
    m = monat(D, len(D.T) - 1)
    Z = entscheiden(Z, D, coefs_for(m), now)
    Z["monat"], Z["coins"] = m, int(kern.auswahl(D, 200)[-1].sum())
    return Z


def lies(path):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


def speichern(path, Z):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(Z, f, indent=1, ensure_ascii=False)
    os.replace(path + ".tmp", path)


def main(say=print):
    until = daten.newest_day()
    if until is None or day_text(until) <= (neu.fertig((STATE, kraken_liga.STATE)) or ""):
        say("kein neuer Tag")
        return
    T, names, A = daten.ensure(until, say)
    known = daten.known_coins()
    n = len(known)
    try:
        known = daten.classify(names, known)
    except OSError as e:                                          # Listen nicht erreichbar: neue Coins warten bis morgen
        say("neue Coins nicht eingeordnet:", e)
    if len(known) != n:
        json.dump(dict(sorted(known.items())), open(daten.COINS, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    t0 = time.time()
    D = kern.bereit(T, names, A, known)
    say(f"{len(D.X)} Kennzahlen fuer {len(D.syms)} Coins, {time.time() - t0:.0f} s")

    def coefs_for(m):
        if os.path.exists(MODELL):
            z = np.load(MODELL)
            if str(z["monat"]) == m:
                return z["c"]
        c = lernen(D, m, say)
        np.savez_compressed(MODELL, monat=np.array(m), c=c)
        return c

    Z = schritt(lies(STATE), D, int(time.time() * 1000), wert_drei(), coefs_for)
    speichern(STATE, Z)
    say(f"Tag {Z['tag']}: Wert ohne Hebel {Z['wert1']:.4f}, Maximum-Bot {Z['wert3']:.4f}, haelt {len(Z['haelt'])} Coins, "
        f"neues Ziel mit {len(Z['ziele'][-1]['w'])} Coins")
    try:
        K = kraken_liga.schritt(lies(kraken_liga.STATE), D, T, names, A, coefs_for(monat(D, len(D.T) - 1)), int(time.time() * 1000))
        speichern(kraken_liga.STATE, K)
        say(f"Auf Kraken, Tag {K['tag']}: Wert {K['wert']:.4f}, haelt {len(K['haelt'])} Positionen, neues Ziel mit {len(K['ziele'][-1]['w'])}")
    except Exception as e:                                        # Kraken nicht erreichbar: der naechste Lauf holt den Tag nach
        say(f"Auf Kraken heute noch nicht abgerechnet: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
    sys.exit(0)
