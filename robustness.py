"""Robustheits-Test: Liefern die zwei besten Agenten auch mit ANDEREN Einstellungen ein Plus?

Wenn nur genau eine Einstellung gut ist, war es Glueck. Schreibt .cache/robust.json fuer report.py.
Aufruf:  python robustness.py
"""
import calendar
import json
import os
import time

from bot import agents, data, engine, metrics, indicators as ind

ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, ".cache")


def ms(day):
    return calendar.timegm(time.strptime(day, "%Y-%m-%d")) * 1000


class IchimokuVariant(agents.IchimokuAgent):
    def __init__(self, periods, stop_mult, target_mult):
        super().__init__("ichimoku_v", "Ichimoku-Variante", "majors", "")
        self.periods, self.stop_mult, self.target_mult = periods, stop_mult, target_mult

    def indicators(self, s):
        x = ind.ichimoku(s.h, s.l, s.c, *self.periods)
        x["atr"] = ind.atr(s.h, s.l, s.c, 14)
        return x

    def decide(self, t, pf, equity, prices):
        orders = super().decide(t, pf, equity, prices)
        for c, (w, meta, why) in list(orders.items()):
            if meta and "target" in meta:
                i = self.at(c, t)
                close, atr = self.s[c].c[i], self.x[c]["atr"][i]
                dist = self.stop_mult * atr / close
                orders[c] = (min(self.cap, self.risk / dist),
                             {"stop": close - self.stop_mult * atr, "target": close + self.target_mult * atr}, why)
        return orders


def main():
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    bars = {c: data.load_cache(CACHE, "1d", c) for c in cfg["majors"]}
    out = []

    def run(label, make):
        row = {"label": label}
        for name, start in (("common", "2023-01-01"), ("long", "2018-01-01")):
            agent = make()
            pf, curve, expo = engine.backtest(agent, {c: bars[c] for c in agent.coins(cfg)}, cfg["start_capital"],
                                              cfg["fee_rate"], cfg["slippage"], start_t=ms(start))
            s = metrics.stats(curve, pf.trades, pf.fees, expo)
            row[name] = {k: s[k] for k in ("total", "max_dd", "sharpe", "exposure")}
        out.append(row)
        print(label, row["common"]["total"], row["long"]["total"], flush=True)

    for lb in [(10, 20, 50, 100), (20, 50, 100, 200), (50, 100, 150, 200)]:
        for tv in (0.4, 0.6, 0.8):
            mark = " (Liga)" if lb == (20, 50, 100, 200) and tv == 0.6 else ""
            run(f"Trend {'/'.join(map(str, lb))}, Ziel-Schwankung {tv}{mark}",
                lambda lb=lb, tv=tv: agents.TrendAgent("t", "t", "majors", "", lookbacks=lb, target_vol=tv))
    for periods in [(9, 26, 52, 26), (20, 60, 120, 30)]:
        for sm, tm in [(1.5, 4.5), (2, 6), (3, 9), (2, None)]:
            mark = " (Liga)" if periods == (9, 26, 52, 26) and (sm, tm) == (2, 6) else ""
            ziel = f"Ziel {tm}x ATR" if tm else "ohne festes Ziel"
            run(f"Ichimoku {'/'.join(map(str, periods[:3]))}, Stopp {sm}x ATR, {ziel}{mark}",
                lambda p=periods, sm=sm, tm=tm: IchimokuVariant(p, sm, tm or 1e9))
    with open(os.path.join(CACHE, "robust.json"), "w") as f:
        json.dump(out, f)


def round2():
    """Runde 2: Ist 'Momentum mit Bremse' nur mit genau dieser Einstellung gut? Und nur wegen der Meme-Coins?"""
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    bars = {c: data.load_cache(CACHE, "1d", c) for c in cfg["majors"] + cfg["memes"]}
    out = []

    def run(label, **kw):
        universe = kw.pop("universe", "all")
        row = {"label": label}
        for name, start in (("common", "2023-01-01"), ("long", "2018-01-01")):
            agent = agents.SafeMomentumAgent("m", "m", universe, "", **kw)
            pf, curve, expo = engine.backtest(agent, {c: bars[c] for c in agent.coins(cfg) if bars[c]},
                                              cfg["start_capital"], cfg["fee_rate"], cfg["slippage"], start_t=ms(start))
            s = metrics.stats(curve, pf.trades, pf.fees, expo)
            row[name] = {k: s[k] for k in ("total", "max_dd", "sharpe", "exposure")}
            row[name]["last12m"] = metrics.stats(metrics.window(curve, curve[-1][0] - 365 * metrics.DAY_MS))["total"]
        out.append(row)
        print(label, row["common"]["total"], row["long"]["total"], flush=True)

    run("Bremse 100 Tage, Top 3, 21 Tage (Liga)")
    for fn in (50, 200):
        run(f"Bremse {fn} Tage, Top 3, 21 Tage", filter_n=fn)
    for k in (2, 5):
        run(f"Bremse 100 Tage, Top {k}, 21 Tage", top_k=k)
    for lb in (14, 28):
        run(f"Bremse 100 Tage, Top 3, {lb} Tage", lookback=lb)
    run("Nur große Coins, ohne Meme-Coins", universe="majors")
    with open(os.path.join(CACHE, "robust2.json"), "w") as f:
        json.dump(out, f)


if __name__ == "__main__":
    import sys
    round2() if sys.argv[1:] == ["runde2"] else main()
