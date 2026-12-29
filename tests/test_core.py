"""Offline-Tests (kein Internet noetig):  python -m unittest discover -s tests"""
import math
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot import agents, data, engine, indicators as ind  # noqa: E402

STEP = {"1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
CFG = {"majors": ["BTC", "ETH"], "memes": ["DOGE", "PEPE", "SHIB"], "gold": ["PAXG"]}


def synthetic(coin_seed, n, step, start=1_600_000_000_000 // 86_400_000 * 86_400_000):
    rnd = random.Random(coin_seed)
    p, bars = 100.0, []
    drift = rnd.uniform(-0.002, 0.004)
    for k in range(n):
        o = p
        p = max(0.01, p * math.exp(rnd.gauss(drift, 0.04)))
        h, l = max(o, p) * (1 + abs(rnd.gauss(0, 0.01))), min(o, p) * (1 - abs(rnd.gauss(0, 0.01)))
        qv = 5e6 * (1 + 4 * rnd.random() * (rnd.random() < 0.1))
        bars.append((start + k * step, o, h, l, p, qv))
    return bars


def dataset(agent, n):
    step = STEP[agent.timeframe]
    return {c: synthetic(i * 7 + 1, n - 30 * (i % 2), step) for i, c in enumerate(agent.coins(CFG))}


def synthetic_fng(data, seed=5):
    """Erfundener Fear-&-Greed-Verlauf (ein Wert pro Tag) fuer die Testdaten."""
    days = sorted({b[0] - b[0] % STEP["1d"] for bars in data.values() for b in bars})
    rnd, v, out = random.Random(seed), 50, {}
    for d in days:
        v = min(100, max(0, v + rnd.randint(-15, 15)))
        out[d] = v
    return out


def ready(agent, data):
    if getattr(agent, "needs", None) == "fng":
        agent.set_fng(synthetic_fng(data))
    return agent


class Indicators(unittest.TestCase):
    def test_sma_max_min(self):
        x = [1, 2, 3, 4, 5]
        self.assertEqual(ind.sma(x, 2), [None, 1.5, 2.5, 3.5, 4.5])
        self.assertEqual(ind.rolling_max([3, 1, 2, 5, 4], 2), [None, 3, 2, 5, 5])
        self.assertEqual(ind.rolling_min([3, 1, 2, 5, 4], 2), [None, 1, 1, 2, 4])
        self.assertEqual(ind.shift([1, 2, 3], 1), [None, 1, 2])

    def test_rsi_bounds_and_trend(self):
        up = [float(i) for i in range(1, 40)]
        self.assertEqual(ind.rsi(up, 14)[-1], 100.0)
        r = ind.rsi([100 + math.sin(i) for i in range(60)], 14)
        self.assertTrue(all(v is None or 0 <= v <= 100 for v in r))

    def test_atr_positive(self):
        c = [100 + i for i in range(30)]
        a = ind.atr([v + 1 for v in c], [v - 1 for v in c], c, 14)
        self.assertIsNone(a[13])
        self.assertAlmostEqual(a[-1], 2.0, places=6)


class Execution(unittest.TestCase):
    def test_buy_sell_roundtrip_costs_only_fees(self):
        pf = engine.Portfolio(1000)
        engine.execute(pf, {"BTC": (0.5, None, "test")}, {"BTC": 100.0}, 0.001, 0.0, t=1)
        self.assertAlmostEqual(pf.pos["BTC"]["qty"], 5.0)
        self.assertAlmostEqual(pf.cash, 1000 - 500 - 0.5)
        engine.execute(pf, {"BTC": (0.0, None, "test")}, {"BTC": 100.0}, 0.001, 0.0, t=2)
        self.assertNotIn("BTC", pf.pos)
        self.assertAlmostEqual(pf.cash, 1000 - 0.5 - 0.5)
        self.assertEqual(len(pf.trades), 1)
        self.assertAlmostEqual(pf.trades[0]["pnl"], -1.0)

    def test_never_spends_more_than_cash(self):
        pf = engine.Portfolio(100)
        engine.execute(pf, {"A": (0.8, None, ""), "B": (0.8, None, "")}, {"A": 1.0, "B": 2.0}, 0.001, 0.001, t=1)
        self.assertGreaterEqual(pf.cash, -1e-9)

    def test_slippage_hurts(self):
        pf = engine.Portfolio(1000)
        engine.execute(pf, {"X": (1.0, None, "")}, {"X": 10.0}, 0.0, 0.01, t=1)
        self.assertLess(pf.value({"X": 10.0}), 1000)


class NoLookahead(unittest.TestCase):
    """Wenn ein Agent in die Zukunft schaut, unterscheiden sich die Kurven bis zum Schnittpunkt."""

    def test_all_agents(self):
        for agent in agents.league():
            n = {"1d": 420, "4h": 500, "1h": 600}[agent.timeframe]
            full = dataset(agent, n)
            cut_t = sorted({b[0] for bars in full.values() for b in bars})[-120]
            cut = {c: [b for b in bars if b[0] <= cut_t] for c, bars in full.items()}
            a1 = ready(next(a for a in agents.league() if a.key == agent.key), full)
            a2 = ready(next(a for a in agents.league() if a.key == agent.key), full)
            _, c_full, _ = engine.backtest(a1, full)
            pf_cut, c_cut, _ = engine.backtest(a2, cut)
            full_upto = [v for t, v in c_full if t <= cut_t]
            self.assertEqual(len(full_upto), len(c_cut), agent.key)
            for x, y in zip(full_upto, [v for _, v in c_cut]):
                self.assertAlmostEqual(x, y, places=6, msg=agent.key)

    def test_agents_trade_and_stay_solvent(self):
        for agent in agents.league():
            n = {"1d": 420, "4h": 500, "1h": 600}[agent.timeframe]
            d = dataset(agent, n)
            pf, curve, _ = engine.backtest(ready(agent, d), d)
            self.assertGreater(len(pf.fills), 0, agent.key)
            self.assertGreaterEqual(pf.cash, -1e-6, agent.key)
            self.assertTrue(all(v > 0 for _, v in curve), agent.key)


class Round2(unittest.TestCase):
    DAY, H = 86_400_000, 3_600_000

    def test_day_breakout_level_uses_yesterday_only(self):
        a = agents.DayBreakoutAgent("x", "x", "majors", "", k=0.5, ma_days=1)
        t0, bars = 10 * self.DAY, []
        for d, (o, hi, lo) in enumerate([(100, 110, 90), (100, 120, 80), (100, 101, 99)]):
            for h in range(24):
                bars.append((t0 + d * self.DAY + h * self.H, o, hi, lo, o, 1e6))
        a.prepare({"BTC": engine.Series(bars)})
        lv = a.x["BTC"]["level"]
        self.assertIsNone(lv[0])                                 # erster Tag: kein Gestern
        self.assertAlmostEqual(lv[24], 100 + 0.5 * (110 - 90))   # Tag 2 nutzt Spanne von Tag 1
        self.assertAlmostEqual(lv[48], 100 + 0.5 * (120 - 80))   # Tag 3 nutzt Spanne von Tag 2

    def test_day_breakout_sells_at_day_end(self):
        a = agents.DayBreakoutAgent("x", "x", "majors", "")
        t22, t23 = 5 * self.DAY + 22 * self.H, 5 * self.DAY + 23 * self.H
        a.s = {"BTC": engine.Series([(t22, 1, 1, 1, 1, 1), (t23, 1, 1, 1, 1, 1)])}
        a.x = {"BTC": {}}
        pf = engine.Portfolio(1000)
        pf.pos["BTC"] = {"qty": 1, "cost": 1, "proceeds": 0, "t": 5 * self.DAY + 10 * self.H, "entry": 1, "meta": {}}
        self.assertNotIn("BTC", a.decide(t22, pf, 1000, {"BTC": 1}))      # noch derselbe Tag: halten
        self.assertEqual(a.decide(t23, pf, 1000, {"BTC": 1})["BTC"][0], 0.0)  # letzte Stunde: zum Tagesende raus

    def test_fear_greed_reads_no_future_value(self):
        a = agents.FearGreedAgent("x", "x", "majors", "")
        a.set_fng({0: 10, self.DAY: 90})
        self.assertEqual(a.value_at(self.DAY - 1), 10)   # Wert von morgen ist noch unbekannt
        self.assertEqual(a.value_at(self.DAY), 90)
        self.assertIsNone(a.value_at(5 * self.DAY))       # veraltet
        self.assertIsNone(a.value_at(-1))


class Round3(unittest.TestCase):
    """Der Mix-Agent muss sich verhalten wie zwei halbe Trend-Agenten."""

    def setUp(self):
        step = STEP["1d"]
        self.data = {c: synthetic(s, 420, step) for c, s in (("BTC", 1), ("ETH", 8), ("PAXG", 15))}
        self.t = self.data["BTC"][-1][0]
        self.prices = {c: b[-1][4] for c, b in self.data.items()}

    def orders(self, agent, coins):
        agent.prepare({c: engine.Series(self.data[c]) for c in coins})
        return {c: w for c, (w, _, _) in agent.decide(self.t, engine.Portfolio(1000), 1000, self.prices).items()}

    def test_mix_is_half_of_each_trend_agent(self):
        mix = self.orders(agents.MixAgent("m", "m", ""), ["BTC", "ETH", "PAXG"])
        crypto = self.orders(agents.TrendAgent("t", "t", "majors", ""), ["BTC", "ETH"])
        gold = self.orders(agents.TrendAgent("g", "g", "gold", ""), ["PAXG"])
        self.assertTrue(crypto and gold)
        self.assertEqual({c: round(w * 2, 9) for c, w in mix.items()}, {c: round(w, 9) for c, w in {**crypto, **gold}.items()})

    def test_mix_never_exceeds_its_shares(self):
        a = agents.MixAgent("m", "m", "")
        pf, _, expo = engine.backtest(a, self.data)
        self.assertLessEqual(max(expo), 1.0)
        self.assertEqual(set(a.s), {"BTC", "ETH", "PAXG"})   # nach dem Entscheiden wieder alle Coins da

    def test_mix_works_when_gold_prices_are_missing(self):
        mix = self.orders(agents.MixAgent("m", "m", ""), ["BTC", "ETH"])
        crypto = self.orders(agents.TrendAgent("t", "t", "majors", ""), ["BTC", "ETH"])
        self.assertEqual({c: round(w * 2, 9) for c, w in mix.items()}, {c: round(w, 9) for c, w in crypto.items()})

    def test_coin_lists(self):
        by = {a.key: a.coins(CFG) for a in agents.league()}
        self.assertEqual(by["gold_trend"], ["PAXG"])
        self.assertEqual(by["hold_gold"], ["PAXG"])
        self.assertEqual(by["mix"], ["BTC", "ETH", "PAXG"])
        self.assertNotIn("PAXG", by["trend"] + by["momentum"])   # Gold mischt sich nicht in die alten Agenten


class Carry(unittest.TestCase):
    """Zinsen-Agent: jede Zahlung zaehlt genau einmal und keine Kerze kennt spaetere Zahlungen."""
    DAY, H = 86_400_000, 3_600_000

    def test_growth_is_share_of_payments_minus_costs(self):
        rates = {k * 8 * self.H: 0.0001 for k in range(3 * 365)}
        bars = data.carry_bars(rates, "1d", 365 * self.DAY)
        self.assertEqual(len(bars), 365)
        self.assertAlmostEqual(bars[-1][4], 100.0)
        daily = 1 + data.CARRY_SHARE * 0.0003 - data.CARRY_COST / 365
        self.assertAlmostEqual(bars[-1][4] / bars[0][1], daily ** 365, places=9)

    def test_later_payments_do_not_change_earlier_candles(self):
        rates = {k * 8 * self.H: 0.0001 * (k % 5 - 1) for k in range(90)}
        full = data.carry_bars(rates, "1d", 30 * self.DAY)
        cut = data.carry_bars({t: r for t, r in rates.items() if t < 20 * self.DAY}, "1d", 20 * self.DAY)
        for a, b in zip(full[:20], cut):
            self.assertAlmostEqual(a[4] / a[1], b[4] / b[1], places=12)

    def test_many_runs_equal_one_run(self):
        rates = {k * self.H: 0.00001 * (k % 7 - 2) for k in range(500)}
        often, once = {}, {}
        for now in range(100, 500, 3):
            data.advance_carry(often, {t: r for t, r in rates.items() if t <= now * self.H}, now * self.H)
            data.advance_carry(often, rates, now * self.H)        # gleicher Zeitpunkt noch einmal: darf nichts aendern
        data.advance_carry(once, rates, 100 * self.H)
        data.advance_carry(once, rates, often["carry"]["t"])
        self.assertAlmostEqual(often["carry"]["level"], once["carry"]["level"], places=3)
        self.assertNotAlmostEqual(once["carry"]["level"], 100.0, places=2)


if __name__ == "__main__":
    unittest.main()
