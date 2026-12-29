"""Marktdaten ohne Konto und ohne Schluessel.

Quelle 1: Binance (oeffentliche Marktdaten, alle Meme-Coins).
Quelle 2: Kraken (Ersatz, falls Binance vom Server aus gesperrt ist).
Es werden nur ABGESCHLOSSENE Kerzen geliefert, die laufende Kerze wird verworfen.

Eine Kerze ist ein Tupel: (t_ms, open, high, low, close, quote_volume_usdt)
t_ms = Startzeit der Kerze in Millisekunden (UTC).
"""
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
    "PENGU": "PENGUUSD", "PAXG": "PAXGUSD",
}
HEADERS = {"User-Agent": "cloudbot-paper/1.0 (+public market data)"}


class DataError(Exception):
    pass


def _get_json(url, timeout=20, retries=3):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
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
    symbol = f"{coin}USDT"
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
    d = _get_json(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval={KRAKEN_INTERVAL[interval]}")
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
    """Fuer den Live-Lauf: erst Binance, dann Kraken. Liefert (bars, quelle)."""
    try:
        return binance_bars(coin, interval, last_n=last_n), "binance"
    except DataError as e_binance:
        try:
            return kraken_bars(coin, interval)[-last_n:], "kraken"
        except DataError as e_kraken:
            raise DataError(f"{coin} {interval}: {e_binance} | {e_kraken}")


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
