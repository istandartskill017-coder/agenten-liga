"""Runde 3: Genaue Nachrechnung zum Zinsen-Agenten. Coin kaufen und mit einem Perpetual-Future gleich viel dagegen wetten.

Zwei Drittel des Geldes kaufen den Coin, ein Drittel ist die Sicherheit fuer die Wette dagegen. Gerechnet wird mit den echten
Tageskursen von Coin und Future (Binance), allen Zinszahlungen (Funding) und Kosten von 0,25 % je Coin-Order und 0,07 % je
Future-Order. Wird die Sicherheit zu klein oder zu gross, wird neu aufgeteilt. NICHT enthalten: Pleite der Boerse.

Die Liga rechnet einfacher (data.carry_bars): zwei Drittel der Zinsen minus 0,3 % im Jahr.
Aufruf im Hauptordner:  python -m forschung.zinsen
"""
import calendar
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

from bot import data

CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache")
API, DAY, SPOT, PERP = "https://fapi.binance.com/fapi/v1", 86_400_000, 0.0025, 0.0007
COINS = ["BTC", "ETH", "SOL", "BNB", "XRP", "ADA", "LINK", "AVAX"]


def pages(url, key):
    out, start = [], calendar.timegm((2019, 9, 1, 0, 0, 0)) * 1000
    while True:
        rows = data._get_json(f"{url}&limit=1000&startTime={start}")
        out += rows
        if len(rows) < 1000:
            return out
        start = int(rows[-1][key]) + 1
        time.sleep(0.3)


def load(coin):
    """({tag: Summe der Zinssaetze}, {tag: Schluss des Coins}, {tag: (Hoch, Schluss) des Futures})"""
    path = os.path.join(CACHE, "funding", f"{coin}.json")
    if not os.path.exists(path) or time.time() - os.path.getmtime(path) > 86_400:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        j = {"funding": [(r["fundingTime"], float(r["fundingRate"])) for r in pages(f"{API}/fundingRate?symbol={coin}USDT", "fundingTime")],
             "perp": [(r[0], float(r[2]), float(r[4])) for r in pages(f"{API}/klines?symbol={coin}USDT&interval=1d", 0)]}
        with open(path, "w") as f:
            json.dump(j, f)
    j, paid = json.load(open(path)), {}
    for t, r in j["funding"]:
        paid[t // DAY * DAY] = paid.get(t // DAY * DAY, 0.0) + r
    return paid, {b[0]: b[4] for b in data.load_cache(CACHE, "1d", coin)}, {t: (h, c) for t, h, c in j["perp"]}


def account(coin, start, only_if_positive):
    """{tag: Rendite} eines Kontos und wie oft das Tageshoch die Wette zwangsweise geschlossen haette."""
    paid, spot, perp = load(coin)
    cash, qty, margin, entry, prev, forced, out = 1.0, 0.0, 0.0, 0.0, None, 0, {}
    for t in sorted(x for x in spot if x in perp and x in paid and x >= start):
        s, (high, p) = spot[t], perp[t]
        if qty:
            forced += margin + qty * (entry - high) < 0.01 * qty * high
            margin += paid[t] * qty * p
        want = not only_if_positive or sum(paid.get(t - k * DAY, 0.0) for k in range(30)) > 0
        side = margin + qty * (entry - p)                                      # Sicherheit samt Gewinn/Verlust der Wette
        if qty and not want:
            cash, qty, margin = cash + qty * s * (1 - SPOT) + side - qty * p * PERP, 0.0, 0.0
        elif want and (not qty or not 0.3 <= side / (qty * p) <= 0.8):         # eroeffnen oder neu aufteilen
            v = cash + qty * s + side
            n = v * data.CARRY_SHARE / s * (1 - SPOT)
            cash, margin, qty, entry = 0.0, v - n * s - abs(n - qty) * (s * SPOT + p * PERP), n, p
        v = cash + qty * s + margin + qty * (entry - p)
        out[t], prev = v / (prev or 1.0) - 1, v
    return out, forced


def study(label, coins, year, only_if_positive=False):
    res = [account(c, calendar.timegm((year, 1, 1, 0, 0, 0)) * 1000, only_if_positive) for c in coins]
    days = sorted(set().union(*[r[0] for r in res]))
    eq, peak, dd, years, months = 1.0, 1.0, 0.0, {}, {}
    for t in days:
        x = [r[0][t] for r in res if t in r[0]]
        eq *= 1 + sum(x) / len(x)
        peak, dd = max(peak, eq), min(dd, eq / max(peak, eq) - 1)
        g = time.gmtime(t / 1000)
        years[g.tm_year], months[g.tm_year * 100 + g.tm_mon] = eq, eq
        if t <= days[-1] - 365 * DAY:
            year_ago = eq
    change = lambda d: {k: v / b - 1 for (k, v), b in zip(sorted(d.items()), [1.0] + [v for _, v in sorted(d.items())])}
    m = change(months)
    r = {"label": label, "total": eq - 1, "cagr": eq ** (365.25 * DAY / (days[-1] - days[0])) - 1, "max_dd": dd, "last12m": eq / year_ago - 1,
         "by_year": change(years), "plus_months": sum(v > 0 for v in m.values()) / len(m), "worst_month": min(m.values()),
         "forced": sum(r[1] for r in res)}
    print(f"{label:58s} {r['total']:+.0%} ({r['cagr']:+.1%}/Jahr) Rueckgang {dd:.1%}, 12 Monate {r['last12m']:+.1%}, Monate im Plus "
          f"{r['plus_months']:.0%}, schlechtester {r['worst_month']:+.1%}, Zwangsschliessungen {r['forced']} | "
          + " ".join(f"{y}:{v:+.1%}" for y, v in r["by_year"].items()), flush=True)
    return r


def main():
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(load, COINS))
    out = [study("Bitcoin, immer dabei (Liga)", ["BTC"], 2021), study("Bitcoin, nur bei positiven Zinsen der letzten 30 Tage", ["BTC"], 2021, True),
           study("Bitcoin und Ethereum, immer dabei", ["BTC", "ETH"], 2021), study("Alle 8 großen Coins, immer dabei", COINS, 2021),
           study("Alle 8 großen Coins, nur bei positiven Zinsen", COINS, 2021, True)]
    with open(os.path.join(CACHE, "zinsen.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
