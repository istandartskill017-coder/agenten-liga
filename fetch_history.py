"""Laedt die Kursgeschichte fuer die Backtests in .cache/ (nur lokal, kommt nicht ins Repo).

Aufruf:  python fetch_history.py            (alle Coins, alle Zeitrahmen)
         python fetch_history.py 1d         (nur Tageskerzen)
"""
import calendar
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

from bot import agents, data

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, ".cache")


def to_ms(day):
    return calendar.timegm(time.strptime(day, "%Y-%m-%d")) * 1000


def one(interval, coin, start):
    t0 = time.time()
    try:
        bars = data.update_cache(CACHE, interval, coin, start)
        first = time.strftime("%Y-%m-%d", time.gmtime(bars[0][0] / 1000)) if bars else "-"
        return f"{interval} {coin:9s} {len(bars):6d} Kerzen ab {first}  ({time.time() - t0:.1f}s)"
    except data.DataError as e:
        return f"{interval} {coin:9s} FEHLER {e}"


def main():
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    intervals = sys.argv[1:] or ["1d", "4h", "1h"]
    coins = cfg["majors"] + cfg["memes"] + cfg["gold"]
    for interval in intervals:
        start = to_ms(cfg["history_start"][interval])
        with ThreadPoolExecutor(max_workers=8) as pool:  # 8 Coins gleichzeitig, weit unter dem Binance-Limit
            for line in pool.map(lambda c: one(interval, c, start), coins):
                print(line, flush=True)
        if interval == "1d":                             # Zinsen-Agent: Wert seiner Doppel-Position seit September 2019
            rates = data.funding_history(to_ms("2019-09-10"))
            bars = data.carry_bars(rates, "1d", int(time.time() * 1000))
            data.save_cache(CACHE, "1d", agents.CARRY, bars)
            print(f"1d {agents.CARRY}  {len(bars):6d} Kerzen aus {len(rates)} Zinszahlungen", flush=True)
            for coin in cfg["stocks"]:                   # Aktien: Geschichte des Fonds, den der Token abbildet
                bars = data.fund_history(coin, start)
                data.save_cache(CACHE, "1d", coin, bars)
                print(f"1d {coin}  {len(bars):6d} Kerzen vom Fonds", flush=True)
            points = data.pool_points()
            bars = data.pool_history(points, int(time.time() * 1000))
            data.save_cache(CACHE, "1d", agents.POOL, bars)
            print(f"1d {agents.POOL}  {len(bars):6d} Kerzen aus {len(points)} Messpunkten", flush=True)


if __name__ == "__main__":
    main()
