"""Ehrlicher Backtest der ganzen Agenten-Liga auf echter Kursgeschichte (Binance).

Aufruf:  python backtest.py            -> Tabelle + .cache/results.json
Vorher:  python fetch_history.py       (laedt die Kurse)
"""
import calendar
import json
import os
import sys
import time
from multiprocessing import Pool

from bot import agents, data, engine, metrics

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, ".cache")
_loaded = {}


def ms(day):
    return calendar.timegm(time.strptime(day, "%Y-%m-%d")) * 1000


def bars_for(agent, cfg):
    out = {}
    for c in agent.coins(cfg):
        k = (agent.timeframe, c)
        if k not in _loaded:
            _loaded[k] = data.load_cache(CACHE, agent.timeframe, c)
        if _loaded[k]:
            out[c] = _loaded[k]
    return out


def find(key):
    return next(a for a in agents.league() if a.key == key)


def run(key, cfg, start, fee=None, slip=None):
    agent = find(key)
    if getattr(agent, "needs", None) == "fng":
        agent.set_fng(data.fear_greed_cached(CACHE))
    fee = cfg["fee_rate"] if fee is None else fee
    slip = cfg["slippage"] if slip is None else slip
    pf, curve, expo = engine.backtest(agent, bars_for(agent, cfg), cfg["start_capital"], fee, slip, start_t=ms(start))
    return agent, pf, curve, expo


def pct(x, digits=0):
    return "-" if x is None else f"{x * 100:+.{digits}f} %"


def one(job):
    """Rechnet einen Agenten komplett durch: gleicher Zeitraum, Gebuehren-Test, lange Sicht."""
    key, cfg, common, long_start = job
    t0 = time.time()
    agent, pf, curve, expo = run(key, cfg, common)
    st = metrics.stats(curve, pf.trades, pf.fees, expo)
    st12 = metrics.stats(metrics.window(curve, curve[-1][0] - 365 * metrics.DAY_MS))
    r = {"name": agent.name, "about": agent.about, "timeframe": agent.timeframe, "universe": agent.universe,
         "common": st, "last12m": st12, "curve": metrics.daily(curve),
         "trades_sample": pf.trades[-15:], "open_positions": list(pf.pos)}
    # Gebuehren-Empfindlichkeit: guenstige Boerse / Standard / teure Boerse (Gebuehr + Schlupf je Seite)
    sens = {}
    for label, f, s in (("0.10", 0.0005, 0.0005), ("0.50", 0.003, 0.002)):
        _, _, c2, _ = run(key, cfg, common, f, s)
        sens[label] = metrics.stats(c2)["total"]
    sens["0.25"] = st["total"]
    if agent.universe == "maxbot":                    # handelt in einem eigenen Konto: Kosten-Test aus dem Rueckblick
        sens = json.load(open(os.path.join(CACHE, "maxbot", "kraken.json" if key == "maximum_kraken" else "rueckblick.json")))["kosten"][key]
    r["fee_sensitivity"] = sens
    if agent.timeframe == "1d" and agent.universe not in ("gold", "team", "carry", "pool", "maxbot"):   # Daten erst ab 2019 oder spaeter
        _, pf3, c3, e3 = run(key, cfg, long_start)
        r["long"] = metrics.stats(c3, pf3.trades, pf3.fees, e3)
        r["long_curve"] = metrics.daily(c3)
    line = (f"{agent.name:24s} {pct(st['total']):>10s}  DD {pct(st['max_dd']):>8s}  Sharpe {st['sharpe']:5.2f}  "
            f"Trades {st['trades']:5d}  Treffer {pct(st['win_rate']) if st['win_rate'] is not None else '-':>8s}  "
            f"12M {pct(st12.get('total')):>8s}  Geb. 0.1/0.5: {pct(sens['0.10']):>8s} / {pct(sens['0.50']):>8s}"
            + (f"  lang: {pct(r['long']['total'])} DD {pct(r['long']['max_dd'])}" if 'long' in r else "")
            + f"  ({time.time() - t0:.0f}s)")
    return key, r, curve[-1][0], line


def main():
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    common = sys.argv[1] if len(sys.argv) > 1 else "2023-01-01"
    long_start = "2018-01-01"
    keys = sys.argv[2].split(",") if len(sys.argv) > 2 else [a.key for a in agents.league()]
    results = {"generated": int(time.time()), "common_start": common, "long_start": long_start,
               "fee_rate": cfg["fee_rate"], "slippage": cfg["slippage"], "agents": {}}
    old_path = os.path.join(CACHE, "results.json")
    if len(sys.argv) > 2 and os.path.exists(old_path):
        # nur einzelne Agenten neu gerechnet: die anderen aus dem letzten Lauf behalten (gleicher Zeitraum)
        old = json.load(open(old_path))
        if old.get("common_start") == common and old.get("fee_rate") == cfg["fee_rate"]:
            results["agents"] = {k: v for k, v in old.get("agents", {}).items()
                                 if k in {a.key for a in agents.league()}}

    last_t = 0
    with Pool(min(6, os.cpu_count() or 1)) as pool:   # mehrere Agenten gleichzeitig
        for key, r, end, line in pool.imap(one, [(k, cfg, common, long_start) for k in keys]):
            results["agents"][key] = r
            last_t = max(last_t, end)
            print(line, flush=True)

    results["data_end"] = last_t
    with open(old_path, "w") as f:
        json.dump(results, f)
    print("gespeichert: .cache/results.json")


if __name__ == "__main__":
    main()
