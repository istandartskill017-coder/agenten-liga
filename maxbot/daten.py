"""Tageskurse aller Futures von Binance sammeln, auch von geloeschten Coins. Quelle: die oeffentlichen Dateien auf
data.binance.vision (kein Konto, kein Schluessel). Alles liegt in .cache/maxbot/basis.npz und wird jeden Tag ergaenzt.

    python -m maxbot.daten          # Basis bauen (rund 10 Minuten) oder ergaenzen
"""
import http.client
import io
import json
import os
import re
import sys
import threading
import time
import urllib.parse
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASIS = os.path.join(ROOT, ".cache", "maxbot", "basis.npz")
COINS = os.path.join(ROOT, "maxbot", "coins.json")                         # {Symbol: Coin ja/nein}
DAY = 86_400_000
HOST, S3 = "data.binance.vision", "s3-ap-northeast-1.amazonaws.com"
UM = "data/futures/um/"
FIELDS = ("open", "high", "low", "close", "umsatz", "kaeufer", "zins")     # Reihenfolge in A
_local = threading.local()


def get(host, path, tries=5):
    """Datei laden, None wenn es sie nicht gibt."""
    for n in range(tries):
        try:
            c = getattr(_local, host, None)
            if c is None:
                c = http.client.HTTPSConnection(host, timeout=30)
                setattr(_local, host, c)
            c.request("GET", path, headers={"User-Agent": "Mozilla/5.0"})
            r = c.getresponse()
            body = r.read()
            if r.status == 200:
                return body
            if r.status in (400, 403, 404):
                return None
        except (OSError, http.client.HTTPException):
            setattr(_local, host, None)
        time.sleep(0.5 + n)
    raise OSError(f"{host} antwortet nicht")


def day_ms(text):
    return int(np.datetime64(text, "ms").astype("int64"))


def day_text(t):
    return str(np.datetime64(int(t), "ms").astype("datetime64[D]"))


def listing(prefix, folders):
    """Alle Unterordner oder Dateien unter `prefix`."""
    out, mark = [], ""
    while True:
        q = f"/data.binance.vision?prefix={urllib.parse.quote(prefix)}&marker={urllib.parse.quote(mark)}"
        page = get(S3, q + ("&delimiter=/" if folders else "")).decode()
        found = re.findall(r"<Prefix>([^<]+/)</Prefix>" if folders else r"<Key>([^<]+\.zip)</Key>", page)
        found = [f for f in found if f != prefix]
        out += found
        if "<IsTruncated>true" not in page or not found:
            return out
        mark = found[-1]


def rows(path):
    """Zeilen einer gezippten CSV-Datei, ohne Kopfzeile. None = Datei gibt es nicht."""
    body = get(HOST, "/" + urllib.parse.quote(path))
    if body is None:
        return None
    z = zipfile.ZipFile(io.BytesIO(body))
    return [x.split(",") for x in z.read(z.namelist()[0]).decode().split("\n") if x[:1].isdigit()]


def candle(x):
    return int(x[0]), [float(x[1]), float(x[2]), float(x[3]), float(x[4]), float(x[7]), float(x[10])]


def rate_from_premium(hours):
    """Tageszins eines Futures aus den 24 Stundenwerten der Praemie (Formel der Boerse, je 4 Stunden gemittelt).

    Die echten Zinsen veroeffentlicht Binance erst nach dem Monatsende; bis dahin gilt diese Schaetzung."""
    p = np.array([(float(x[1]) + float(x[4])) / 2 for x in hours])
    if len(p) == 0:
        return 0.0
    blocks = [b.mean() for b in np.array_split(p, max(1, round(len(p) / 4)))]
    return float(3 * np.mean([b + np.clip(0.0001 - b, -0.0005, 0.0005) for b in blocks]))


def month_range(a, b):
    m, end, out = np.datetime64(a, "M"), np.datetime64(b, "M"), []
    while m <= end:
        out.append(str(m))
        m += np.timedelta64(1, "M")
    return out


# --------------------------------------------------------------------------------- Coins und Nicht-Coins
def norm(base):
    return re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", base)


def lists():
    """Was andere Boersen als Coin und was sie als Aktie, Rohstoff oder Waehrung fuehren."""
    bg = json.loads(get("api.bitget.com", "/api/v2/mix/market/contracts?productType=USDT-FUTURES"))["data"]
    ga = json.loads(get("api.gateio.ws", "/api/v4/futures/usdt/contracts"))
    coins = {norm(x["baseCoin"]) for x in bg if x.get("isRwa") == "NO"}
    coins |= {norm(x["name"].split("_")[0]) for x in ga if not x.get("contract_type")}
    other = {norm(x["baseCoin"]) for x in bg if x.get("isRwa") == "YES"}
    other |= {norm(x["name"].split("_")[0]) for x in ga if x.get("contract_type")}
    return coins, other


def known_coins():
    with open(COINS, encoding="utf-8") as f:
        return json.load(f)


def wanted(folders, known):
    """Symbole gegen USDT, ohne das, was sicher kein Coin ist (Aktien, Rohstoffe, Waehrungen)."""
    return sorted(s for s in (p.split("/")[-2] for p in folders) if s.endswith("USDT") and known.get(s, True))


def classify(symbols, known, found=None):
    """Neue Symbole einordnen. Was keine Liste eindeutig als Coin fuehrt, bleibt offen und wird nicht gehandelt."""
    new = [s for s in symbols if s not in known]
    if new:
        coins, other = found or lists()
        for s in new:
            b = norm(s[:-4])
            if (b in coins) != (b in other):
                known[s] = b in coins
    return known


# --------------------------------------------------------------------------------- Basis bauen und ergaenzen
def save(T, names, A, zins_bis, path=BASIS):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp.npz"
    np.savez_compressed(tmp, T=T, names=np.array(names), A=A.astype(np.float32), zins_bis=np.array(zins_bis))
    os.replace(tmp, path)


def load(path=BASIS):
    z = np.load(path)
    return z["T"], [str(n) for n in z["names"]], z["A"].astype(np.float64), str(z["zins_bis"])


def official_rates(names, months, T, A, workers=64):
    """Echte Zinsen aus den Monatsdateien eintragen. Eine Zahlung um 00:00 Uhr gehoert zum Vortag."""
    month, jobs = np.array([day_text(t)[:7] for t in T]), []
    for m in months:                                              # nur Coins, die in dem Monat gehandelt wurden
        for j in np.flatnonzero(np.isfinite(A[3, month == m]).any(0)):
            jobs.append((j, f"{UM}monthly/fundingRate/{names[j]}/{names[j]}-fundingRate-{m}.zip"))
    with ThreadPoolExecutor(workers) as ex:
        for (j, _), r in zip(jobs, ex.map(lambda x: rows(x[1]), jobs)):
            if r is None:
                continue
            day = np.array([(int(x[0]) - 1) // DAY for x in r]) - T[0] // DAY
            val = np.array([float(x[2]) for x in r])
            ok = (day >= 0) & (day < len(T))
            for i in np.unique(day[ok]):
                A[6, i, j] = val[day == i].sum()


def build(first="2019-12", workers=64, say=print):
    """Alles von vorne laden: Monatsdateien aller Symbole, danach die einzelnen Tage des laufenden Monats."""
    t0 = time.time()
    names = wanted(listing(UM + "monthly/klines/", True), known_coins())
    with ThreadPoolExecutor(32) as ex:
        files = [f for x in ex.map(lambda s: listing(f"{UM}monthly/klines/{s}/1d/", False), names) for f in x]
    last = max(re.search(r"(\d{4}-\d{2})\.zip$", f).group(1) for f in files)
    T = np.arange(day_ms(first + "-01"), day_ms(str(np.datetime64(last, "M") + np.timedelta64(1, "M")) + "-01"), DAY)
    A = np.full((7, len(T), len(names)), np.nan)
    pos = {s: j for j, s in enumerate(names)}
    with ThreadPoolExecutor(workers) as ex:
        for f, r in zip(files, ex.map(rows, files)):
            for x in r or []:
                t, v = candle(x)
                if T[0] <= t <= T[-1]:
                    A[:6, (t - T[0]) // DAY, pos[f.split("/")[-3]]] = v
    say(f"{len(files)} Monatsdateien mit Kursen, {len(names)} Symbole, {time.time() - t0:.0f} s")
    A[6] = np.where(np.isnan(A[3]), np.nan, 0.0)
    official_rates(names, month_range(first, last), T, A, workers)
    say(f"Zinsen geladen, {time.time() - t0:.0f} s")
    save(T, names, A, last)


def newest_day(now=None):
    """Letzter Tag, dessen Datei schon online ist (Binance stellt sie am naechsten Vormittag bereit)."""
    today = int((now or time.time() * 1000) // DAY * DAY)
    for back in (1, 2, 3):
        d = day_text(today - back * DAY)
        if get(HOST, f"/{UM}daily/klines/BTCUSDT/1d/BTCUSDT-1d-{d}.zip") is not None:
            return today - back * DAY
    return None


def add_days(until, workers=64, say=print):
    """Fehlende Tage bis `until` anhaengen und Schaetz-Zinsen durch echte ersetzen, sobald es sie gibt."""
    T, names, A, zins_bis = load()
    t0, new = time.time(), np.arange(T[-1] + DAY, until + 1, DAY)
    if len(new):
        known = known_coins()
        fresh = [s for s in wanted(listing(UM + "daily/klines/", True), known) if s not in set(names)]
        alive = np.isfinite(A[3, -10:]).any(0) & np.array([known.get(s, True) for s in names])
        use = [s for s, a in zip(names, alive) if a] + fresh
        names += fresh
        pos = {s: j for j, s in enumerate(names)}
        A = np.concatenate([A, np.full((7, len(T), len(fresh)), np.nan)], 2)
        A = np.concatenate([A, np.full((7, len(new), len(names)), np.nan)], 1)
        jobs = [(s, int(t)) for t in new for s in use]

        def one(job):
            s, t = job
            d = day_text(t)
            k = rows(f"{UM}daily/klines/{s}/1d/{s}-1d-{d}.zip")
            if not k:
                return None
            p = rows(f"{UM}daily/premiumIndexKlines/{s}/1h/{s}-1h-{d}.zip")
            return candle(k[0])[1] + [rate_from_premium(p or [])]

        with ThreadPoolExecutor(workers) as ex:
            for (s, t), v in zip(jobs, ex.map(one, jobs)):
                if v:
                    A[:, (t - T[0]) // DAY, pos[s]] = v
        T = np.arange(T[0], until + 1, DAY)
        got, before = int(np.isfinite(A[3, -1]).sum()), int((np.isfinite(A[3, -1 - len(new)]) & np.array([known.get(s, True) for s in names])).sum())
        if got < 0.95 * before - 5 * len(new):      # noch nicht alle Dateien online: naechster Lauf
            raise RuntimeError(f"erst {got} Tagesdateien online")
        say(f"{len(new)} neue Tage, {got} Symbole, {len(fresh)} neu, {time.time() - t0:.0f} s")
    due = [m for m in month_range(zins_bis, day_text(T[-1])[:7]) if m > zins_bis and m < day_text(T[-1] + DAY)[:7]]
    for m in due:
        if get(HOST, f"/{UM}monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-{m}.zip") is None:
            break
        official_rates(names, [m], T, A)
        zins_bis = m
        say("echte Zinsen eingetragen:", m)
    save(T, names, A, zins_bis)
    return T, names, A


def ensure(until, say=print):
    """Basis laden (oder neu bauen, falls der Zwischenspeicher weg ist) und bis `until` ergaenzen."""
    if not os.path.exists(BASIS):
        build(say=say)
    return add_days(until, say=say)


if __name__ == "__main__":
    ensure(newest_day())
    sys.exit(0)
