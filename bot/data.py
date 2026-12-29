"""Marktdaten ohne Konto und ohne Schluessel.

Quelle 1: Binance (oeffentliche Marktdaten, alle Meme-Coins).
Quelle 2: Kraken (Ersatz, falls Binance vom Server aus gesperrt ist; beim Aktien-Token die erste Wahl).
Es werden nur ABGESCHLOSSENE Kerzen geliefert, die laufende Kerze wird verworfen.

Eine Kerze ist ein Tupel: (t_ms, open, high, low, close, quote_volume_usdt)
t_ms = Startzeit der Kerze in Millisekunden (UTC).
"""
import bisect
import calendar
import csv
import json
import os
import time
import urllib.error
import urllib.request

BINANCE_HOSTS = ["https://data-api.binance.vision", "https://api.binance.com"]
INTERVAL_MS = {"1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
KRAKEN_INTERVAL = {"1h": 60, "4h": 240, "1d": 1440}
# Coin -> Kraken-Paar (USD ~ USDT). Coins ohne Eintrag gibt es nur ueber Binance.
KRAKEN_PAIRS = {
    "BTC": "XBTUSD", "ETH": "ETHUSD", "SOL": "SOLUSD", "XRP": "XRPUSD", "ADA": "ADAUSD",
    "AVAX": "AVAXUSD", "LINK": "LINKUSD", "DOGE": "XDGUSD", "SHIB": "SHIBUSD", "PEPE": "PEPEUSD",
    "FLOKI": "FLOKIUSD", "BONK": "BONKUSD", "WIF": "WIFUSD", "TRUMP": "TRUMPUSD", "PNUT": "PNUTUSD",
    "PENGU": "PENGUUSD", "PAXG": "PAXGUSD", "QQQ": "QQQxUSD",
}
# Aktien-Token (Name bei Binance). Kraken hat hier die laengere Geschichte und wird deshalb zuerst gefragt.
STOCKS = {"QQQ": "QQQB"}
HEADERS = {"User-Agent": "cloudbot-paper/1.0 (+public market data)"}


class DataError(Exception):
    pass


def _get_json(url, timeout=20, retries=3, body=None):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, body and json.dumps(body).encode(), {**HEADERS, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            # 400 = unbekanntes Symbol, 403/451 = Region gesperrt: Wiederholen bringt nichts
            if e.code in (400, 403, 404, 451):
                raise
            last = e
        except Exception as e:  # Netzwerk, Timeout, kaputtes JSON
            last = e
        time.sleep(1.5 * (attempt + 1))
    raise DataError(f"{url}: {last}")


def _binance_row(r):
    return (int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[7]))


def binance_bars(coin, interval, start_ms=None, last_n=None, now_ms=None):
    """Abgeschlossene Kerzen von Binance.

    start_ms gesetzt -> alles ab start_ms (mit Paging).
    sonst            -> die letzten `last_n` Kerzen (max 1000).
    """
    now_ms = now_ms or int(time.time() * 1000)
    symbol = f"{STOCKS.get(coin, coin)}USDT"
    err = None
    for host in BINANCE_HOSTS:
        try:
            bars = []
            if start_ms is None:
                n = min(int(last_n or 500) + 1, 1000)
                rows = _get_json(f"{host}/api/v3/klines?symbol={symbol}&interval={interval}&limit={n}")
                bars = [_binance_row(r) for r in rows if int(r[6]) < now_ms]
            else:
                cur = int(start_ms)
                while True:
                    rows = _get_json(f"{host}/api/v3/klines?symbol={symbol}&interval={interval}"
                                     f"&startTime={cur}&limit=1000")
                    if not rows:
                        break
                    bars.extend(_binance_row(r) for r in rows if int(r[6]) < now_ms)
                    if len(rows) < 1000:
                        break
                    cur = int(rows[-1][0]) + 1
                    time.sleep(0.08)
            return bars
        except urllib.error.HTTPError as e:
            err = e
            if e.code == 400:
                raise DataError(f"Binance kennt {symbol} nicht") from e
        except Exception as e:
            err = e
    raise DataError(f"Binance nicht erreichbar fuer {symbol}: {err}")


def kraken_bars(coin, interval, now_ms=None):
    """Abgeschlossene Kerzen von Kraken (max. 720 Stueck, reicht fuer die Signale)."""
    pair = KRAKEN_PAIRS.get(coin)
    if not pair:
        raise DataError(f"{coin} gibt es nicht auf Kraken")
    d = _get_json(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval={KRAKEN_INTERVAL[interval]}"
                  + ("&asset_class=tokenized_asset" if coin in STOCKS else ""))
    if d.get("error"):
        raise DataError(f"Kraken {pair}: {d['error']}")
    key = next(k for k in d["result"] if k != "last")
    rows = d["result"][key][:-1]  # letzter Eintrag = laufende Kerze
    step = INTERVAL_MS[interval]
    now_ms = now_ms or int(time.time() * 1000)
    out = []
    for r in rows:
        t = int(r[0]) * 1000
        if t + step > now_ms:
            continue
        vwap, vol = float(r[5]), float(r[6])
        out.append((t, float(r[1]), float(r[2]), float(r[3]), float(r[4]), vwap * vol))
    return out


def recent_bars(coin, interval, last_n=400):
    """Fuer den Live-Lauf: erst Binance, dann Kraken (Aktien-Token umgekehrt). Liefert (bars, quelle)."""
    sources = [("binance", lambda: binance_bars(coin, interval, last_n=last_n)),
               ("kraken", lambda: kraken_bars(coin, interval)[-last_n:])]
    errors = []
    for name, load in reversed(sources) if coin in STOCKS else sources:
        try:
            return load(), name
        except DataError as e:
            errors.append(str(e))
    raise DataError(f"{coin} {interval}: {' | '.join(errors)}")


def fund_history(symbol, start_ms, now_ms=None):
    """Tageskerzen eines Boersenfonds von Yahoo, nur lokal fuer Backtests (den Token gibt es erst seit September 2025).

    Der Token wird jeden Tag gehandelt, der Fonds nicht: Wochenenden und Feiertage bekommen den letzten Schlusskurs."""
    day, now_ms = INTERVAL_MS["1d"], now_ms or int(time.time() * 1000)
    d = _get_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d"
                  f"&period1={start_ms // 1000}&period2={now_ms // 1000}")["chart"]["result"][0]
    q, out = d["indicators"]["quote"][0], []
    for t, o, h, l, c, v in zip(d["timestamp"], q["open"], q["high"], q["low"], q["close"], q["volume"]):
        t = t * 1000 // day * day
        if not c or t + day > now_ms:
            continue
        while out and out[-1][0] + day < t:
            last = out[-1][4]
            out.append((out[-1][0] + day, last, last, last, last, 0.0))
        out.append((t, o, h, l, c, c * (v or 0)))
    while out and out[-1][0] + 2 * day <= now_ms:            # laeuft gerade ein Wochenende, geht es bis gestern weiter
        out.append((out[-1][0] + day, *[out[-1][4]] * 4, 0.0))
    return out


# ----------------------------------------------------------------- Stimmung: Crypto Fear & Greed Index
FNG_URL = "https://api.alternative.me/fng/?limit={limit}&format=json"


def fear_greed(limit=30):
    """Crypto Fear & Greed Index von alternative.me (kostenlos, ohne Konto).

    Liefert {tag_start_ms (00:00 UTC): wert 0..100}. limit=0 = ganze Historie (ab Februar 2018).
    """
    d = _get_json(FNG_URL.format(limit=int(limit)))
    out = {}
    for r in d.get("data") or []:
        try:
            out[int(r["timestamp"]) * 1000] = int(r["value"])
        except (KeyError, TypeError, ValueError):
            continue
    if not out:
        raise DataError("Fear-&-Greed-Index: keine Daten")
    return out


def fear_greed_cached(root, max_age_h=12):
    """Fuer Backtests: ganze Historie, hoechstens max_age_h Stunden alt, in root/fng.json."""
    path = os.path.join(root, "fng.json")
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < max_age_h * 3600:
        with open(path) as f:
            return {int(k): v for k, v in json.load(f).items()}
    d = fear_greed(0)
    os.makedirs(root, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(d, f)
    os.replace(tmp, path)
    return d


# ----------------------------------------------------------------- Zinsen bei Bitcoin-Futures (Funding)
# Wer Bitcoin besitzt und mit einem Future gleich viel dagegen wettet, verdient nichts am Kurs, bekommt aber meistens
# Zinsen von den Kaeufern der Futures. Zwei Drittel des Geldes arbeiten, ein Drittel liegt als Sicherheit bereit.
CARRY_SHARE, CARRY_COST = 2 / 3, 0.003          # 0,3 % im Jahr fuers Umschichten
YEAR_MS = 365 * 86_400_000
KRAKEN_FUNDING = "https://futures.kraken.com/derivatives/api/v3/historical-funding-rates?symbol=PF_XBTUSD"
OKX_FUNDING = "https://www.okx.com/api/v5/public/funding-rate-history?instId=BTC-USDT-SWAP&limit=400"
BINANCE_FUNDING = "https://fapi.binance.com/fapi/v1/fundingRate?symbol=BTCUSDT&limit=1000&startTime={start}"


def funding_recent():
    """Fuer den Live-Lauf: ({zeit_ms: Satz}, quelle). Positiver Satz = die Wette gegen Bitcoin bekommt Geld."""
    try:
        rows = _get_json(KRAKEN_FUNDING)["rates"]
        return {calendar.timegm(time.strptime(r["timestamp"][:19], "%Y-%m-%dT%H:%M:%S")) * 1000:
                float(r["relativeFundingRate"]) for r in rows}, "kraken-zinsen"
    except Exception as e_kraken:
        try:
            rows = _get_json(OKX_FUNDING)["data"]
            return {int(r["fundingTime"]): float(r["realizedRate"]) for r in rows}, "okx-zinsen"
        except Exception as e_okx:
            raise DataError(f"{e_kraken} | {e_okx}")


def funding_history(start_ms):
    """Ganze Geschichte von Binance (nur lokal fuer Backtests, von manchen Servern aus gesperrt)."""
    out, cur = {}, int(start_ms)
    while True:
        rows = _get_json(BINANCE_FUNDING.format(start=cur))
        out.update({int(r["fundingTime"]): float(r["fundingRate"]) for r in rows})
        if len(rows) < 1000:
            return out
        cur = int(rows[-1]["fundingTime"]) + 1


def carry_growth(paid, duration_ms):
    """Wachstum der Doppel-Position: Zinsen auf den arbeitenden Teil minus Kosten."""
    return 1 + CARRY_SHARE * paid - CARRY_COST * duration_ms / YEAR_MS


def carry_bars(rates, interval, now_ms, level=100.0):
    """Abgeschlossene Kerzen der Doppel-Position, so skaliert, dass ihr Wert zum Zeitpunkt now_ms `level` ist."""
    step, times = INTERVAL_MS[interval], sorted(t for t in rates if t <= now_ms)
    out, v, k, t = [], 1.0, 0, times[0] // step * step
    while t + step <= now_ms:
        paid = 0.0
        while k < len(times) and times[k] < t + step:
            paid += rates[times[k]]
            k += 1
        o, v = v, v * carry_growth(paid, step)
        out.append((t, o, max(o, v), min(o, v), v, 0.0))
        t += step
    f = level / (v * carry_growth(sum(rates[x] for x in times[k:]), now_ms - t))
    return [(b[0], b[1] * f, b[2] * f, b[3] * f, b[4] * f, 0.0) for b in out]


def advance_carry(state, rates, now_ms):
    """Wert der Doppel-Position fortschreiben: jede Zinszahlung zaehlt genau einmal, egal wie oft die Liga laeuft."""
    last = max(t for t in rates if t <= now_ms)
    c = state.setdefault("carry", {"t": last, "level": 100.0})
    if last > c["t"]:
        c["level"] *= carry_growth(sum(r for t, r in rates.items() if c["t"] < t <= last), last - c["t"])
        c["t"] = last
    return c["level"]


# ----------------------------------------------------------------- Kopier-Topf HLP
# Der groesste oeffentliche Topf der Boerse Hyperliquid: Viele zahlen ein, ein Programm handelt fuer alle zusammen (kauft und
# verkauft laufend an andere Haendler und uebernimmt zwangsweise geschlossene Wetten). Jeder kann die Ergebnisse sehen.
POOL_URL, POOL = "https://api.hyperliquid.xyz/info", "0xdfc24b077bc1425ad1dea75bcb6f8158e10df303"


def pool_points():
    """Oeffentlicher Verlauf seit Mai 2023: [(zeit_ms, geld im topf, gewinn insgesamt)], der letzte Punkt ist von jetzt."""
    d = dict(_get_json(POOL_URL, body={"type": "portfolio", "user": POOL}))["allTime"]
    return [(int(t), float(held), float(won)) for (t, held), (_, won) in zip(d["accountValueHistory"], d["pnlHistory"])]


def pool_return(before, after):
    """Rendite fuer die Einzahler zwischen zwei Punkten: Gewinn / (Geld im Topf vorher + halbe Einzahlungen)."""
    gain = after[2] - before[2]
    base = before[1] + 0.5 * max(after[1] - before[1] - gain, 0.0)
    return gain / base if base > 1000 else 0.0


def pool_history(points, now_ms, level=100.0):
    """Tageskerzen fuer Backtests. Es gibt nur etwa alle 12 Tage einen Punkt, dazwischen gleichmaessig verteilt."""
    day, curve = INTERVAL_MS["1d"], [(points[0][0], 1.0)]
    for before, after in zip(points, points[1:]):
        curve.append((after[0], curve[-1][1] * (1 + pool_return(before, after))))

    def at(t):
        k = bisect.bisect_right(curve, (t, float("inf")))
        if k in (0, len(curve)):
            return curve[max(k - 1, 0)][1]
        (t0, a), (t1, b) = curve[k - 1], curve[k]
        return a * (b / a) ** ((t - t0) / (t1 - t0))

    f, out = level / at(now_ms), []
    for t in range(points[0][0] // day * day, now_ms - day + 1, day):
        o, c = at(t) * f, at(t + day) * f
        out.append((t, o, max(o, c), min(o, c), c, 0.0))
    return out


def advance_pool(state, point):
    """Wert eines Anteils fortschreiben: gezaehlt wird nur, was seit dem letzten Lauf dazugekommen ist."""
    c = state.setdefault("pool", {"point": list(point), "level": 100.0})
    if point[0] > c["point"][0]:
        c["level"] *= 1 + pool_return(c["point"], point)
        c["point"] = list(point)
    return c["level"]


# ----------------------------------------------------------------- lokaler Cache (nur fuer Backtests)
def cache_file(root, interval, coin):
    return os.path.join(root, interval, f"{coin}.csv")


def load_cache(root, interval, coin):
    path = cache_file(root, interval, coin)
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        rd = csv.reader(f)
        next(rd, None)
        return [(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5])) for r in rd]


def save_cache(root, interval, coin, bars):
    path = cache_file(root, interval, coin)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t", "o", "h", "l", "c", "qv"])
        w.writerows(bars)
    os.replace(tmp, path)


def update_cache(root, interval, coin, start_ms):
    """Cache ergaenzen: laedt nur, was noch fehlt."""
    have = load_cache(root, interval, coin)
    since = have[-1][0] + INTERVAL_MS[interval] if have else start_ms
    new = binance_bars(coin, interval, start_ms=since)
    merged = {b[0]: b for b in have}
    merged.update({b[0]: b for b in new})
    bars = [merged[t] for t in sorted(merged)]
    save_cache(root, interval, coin, bars)
    return bars
