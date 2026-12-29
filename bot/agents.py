"""Die Agenten der Liga. Jeder Agent hat eigenes Spielgeld und genau eine feste Regel.

Die Parameter sind vorher festgelegt (Standardwerte aus Literatur und Praxis) und wurden NICHT
auf die Testdaten optimiert. Optimieren wuerde den Backtest schoener machen, aber nicht die Zukunft.

Schnittstelle:
  coins(cfg)                      -> welche Coins der Agent braucht (immer zuerst aufrufen)
  prepare(series)                 -> Indikatoren einmal vorberechnen
  decide(t, pf, equity, prices)   -> {coin: (ziel_gewicht, meta, grund)}; fehlende Coins bleiben wie sie sind
"""
import bisect
import time

from . import indicators as ind

PERIODS_PER_YEAR = {"1h": 24 * 365, "4h": 6 * 365, "1d": 365}
STEP_MS = {"1h": 3_600_000, "4h": 14_400_000, "1d": 86_400_000}
BARS_PER_DAY = {"1h": 24, "4h": 6, "1d": 1}


def weekday(t_ms):
    return time.gmtime(t_ms / 1000).tm_wday  # 0 = Montag


class Agent:
    key = ""
    name = ""
    timeframe = "1d"
    universe = "majors"   # majors | memes | all | gold | stocks, bei gemischten Agenten nur ein Name
    about = ""
    max_positions = 99
    min_history = 1

    def coins(self, cfg):
        if self.universe == "majors":
            return list(cfg["majors"])
        if self.universe == "memes":
            return list(cfg["memes"])
        if self.universe in ("gold", "stocks"):
            return list(cfg[self.universe])
        return list(cfg["majors"]) + list(cfg["memes"])

    def prepare(self, series):
        self.s = series
        self.x = {c: self.indicators(s) for c, s in series.items()}

    def indicators(self, s):
        return {}

    def at(self, coin, t):
        s = self.s.get(coin)
        return None if s is None else s.idx.get(t)

    def liquid(self, coin, i, min_usdt_per_day):
        liq = self.x[coin].get("liq")
        return liq is not None and liq[i] is not None and liq[i] >= min_usdt_per_day

    def decide(self, t, pf, equity, prices):
        return {}


# ----------------------------------------------------------------------------------- Halten (Vergleich)
class HoldAgent(Agent):
    """Kaufen und halten, monatlich gleich verteilen. Der ehrliche Massstab fuer alle anderen."""

    def __init__(self, key, name, universe, about, only=None):
        self.key, self.name, self.universe, self.about, self.only = key, name, universe, about, only

    def decide(self, t, pf, equity, prices):
        # ohne gespeicherten Zustand: kaufen wenn leer, sonst nur am Monatsersten ausgleichen
        if pf.pos and time.gmtime(t / 1000).tm_mday != 1:
            return {}
        avail = [c for c in self.s if self.at(c, t) is not None and (self.only is None or c in self.only)]
        if not avail:
            return {}
        w = 0.995 / len(avail)
        orders = {c: (w, None, "Monatlich gleich verteilen") for c in avail
                  if abs(pf.weight(c, prices, equity) - w) > 0.02 or c not in pf.pos}
        for c in pf.pos:
            if c not in avail and self.at(c, t) is not None:
                orders[c] = (0.0, None, "Nicht mehr im Korb")
        return orders


# ----------------------------------------------------------------------------------- Trend
class TrendAgent(Agent):
    """Trend-Ensemble: Anteil der Durchschnitte, ueber denen der Kurs liegt, mal Risiko-Faktor.

    Bei 4 von 4 Durchschnitten unter dem Kurs voll investiert, bei 0 von 4 ganz draussen.
    Wilde Coins bekommen kleinere Positionen (Ziel-Schwankung), damit kein einzelner Coin alles kaputt macht.
    """

    def __init__(self, key, name, universe, about, lookbacks=(20, 50, 100, 200), target_vol=0.6,
                 min_liq=0.0, band=0.02):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.lookbacks, self.target_vol, self.min_liq, self.band = lookbacks, target_vol, min_liq, band
        self.min_history = max(lookbacks) + 1

    def indicators(self, s):
        return {"smas": [ind.sma(s.c, n) for n in self.lookbacks],
                "vol": ind.volatility(s.c, 30, PERIODS_PER_YEAR[self.timeframe]),
                "liq": ind.sma(s.qv, 30)}

    def decide(self, t, pf, equity, prices):
        ready = {}
        for c in self.s:
            i = self.at(c, t)
            if i is None:
                continue
            ok = i >= self.min_history and (self.min_liq <= 0 or self.liquid(c, i, self.min_liq))
            ready[c] = (i, ok)
        n = sum(1 for _, ok in ready.values() if ok)
        orders = {}
        for c, (i, ok) in ready.items():
            cur = pf.weight(c, prices, equity)
            if not ok:
                if cur > 0:
                    orders[c] = (0.0, None, "Zu wenig Handel/Historie")
                continue
            x, close = self.x[c], self.s[c].c[i]
            score = sum(1 for sm in x["smas"] if close > sm[i]) / len(self.lookbacks)
            vol = x["vol"][i] or 0.0
            volf = min(1.0, self.target_vol / vol) if vol > 0 else 0.0
            w = 0.995 * score * volf / n
            if w < 0.002:
                w = 0.0
            if (w == 0.0 and cur > 0) or abs(w - cur) > self.band:
                why = f"Trend {int(score * 4)}/4" if self.lookbacks and len(self.lookbacks) == 4 else f"Trend {score:.0%}"
                orders[c] = (w, None, why)
        return orders


# ----------------------------------------------------------------------------------- Momentum-Rotation
class MomentumAgent(Agent):
    """Jeden Montag: die staerksten Coins der letzten Wochen kaufen, die schwachen raus.

    Nur Coins mit positivem Lauf UND Kurs ueber dem 50-Tage-Schnitt. Sonst bleibt das Geld bar.
    """

    def __init__(self, key, name, universe, about, lookback=21, top_k=3, sma_n=50, min_liq=2e6):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.lookback, self.top_k, self.sma_n, self.min_liq = lookback, top_k, sma_n, min_liq
        self.min_history = max(lookback, sma_n) + 1

    def indicators(self, s):
        return {"ret": ind.pct_change(s.c, self.lookback), "sma": ind.sma(s.c, self.sma_n),
                "liq": ind.sma(s.qv, 30)}

    def decide(self, t, pf, equity, prices):
        if weekday(t) != 0:
            return {}
        cands = []
        for c in self.s:
            i = self.at(c, t)
            if i is None or i < self.min_history or not self.liquid(c, i, self.min_liq):
                continue
            x, close = self.x[c], self.s[c].c[i]
            if x["ret"][i] is not None and x["ret"][i] > 0 and close > x["sma"][i]:
                cands.append((x["ret"][i], c))
        top = [c for _, c in sorted(cands, reverse=True)[: self.top_k]]
        w = 0.995 / self.top_k
        orders = {}
        for c in list(pf.pos):
            if c not in top and self.at(c, t) is not None:
                orders[c] = (0.0, None, "Nicht mehr unter den Stärksten")
        for c in top:
            if c not in pf.pos or abs(pf.weight(c, prices, equity) - w) > 0.05:
                r = self.x[c]["ret"][self.at(c, t)]
                orders[c] = (w, None, f"Top {self.top_k}: {r:+.0%} in {self.lookback} Tagen")
        return orders


# ----------------------------------------------------------------------------------- Meme-Jaeger
class PumpHunterAgent(Agent):
    """Springt auf Meme-Coins auf, die in 7 Tagen stark gestiegen sind, und steigt aus, sobald der
    kurze Trend bricht (Schluss unter dem 10-Tage-Schnitt) oder 25 % unter Einstieg."""

    def __init__(self, key, name, universe, about, ret_n=7, ret_min=0.20, max_positions=2, min_liq=1e6):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.ret_n, self.ret_min, self.max_positions, self.min_liq = ret_n, ret_min, max_positions, min_liq
        self.min_history = 21

    def indicators(self, s):
        return {"ret": ind.pct_change(s.c, self.ret_n), "sma20": ind.sma(s.c, 20), "sma10": ind.sma(s.c, 10),
                "liq": ind.sma(s.qv, 30)}

    def decide(self, t, pf, equity, prices):
        orders = {}
        for c, p in pf.pos.items():
            i = self.at(c, t)
            if i is None:
                continue
            close, x = self.s[c].c[i], self.x[c]
            if close < p["entry"] * 0.75:
                orders[c] = (0.0, None, "Stopp -25 %")
            elif x["sma10"][i] is not None and close < x["sma10"][i]:
                orders[c] = (0.0, None, "Kurzer Trend gebrochen")
        free = self.max_positions - (len(pf.pos) - len(orders))
        if free <= 0:
            return orders
        cands = []
        for c in self.s:
            i = self.at(c, t)
            if c in pf.pos or i is None or i < self.min_history or not self.liquid(c, i, self.min_liq):
                continue
            x, close = self.x[c], self.s[c].c[i]
            if x["ret"][i] is not None and x["ret"][i] >= self.ret_min and close > x["sma20"][i]:
                cands.append((x["ret"][i], c))
        for r, c in sorted(cands, reverse=True)[:free]:
            orders[c] = (0.995 / self.max_positions, None, f"Pump +{r:.0%} in {self.ret_n} Tagen")
        return orders


# ----------------------------------------------------------------------------------- Daytrader
class DaytraderAgent(Agent):
    """Stunden-Ausbruch: Kurs schliesst ueber dem Hoch der letzten 24 Stunden, mit doppeltem Volumen,
    im Aufwaertstrend (ueber dem 200-Stunden-Schnitt). Stopp 2x ATR, Nachzieh-Stopp 3x ATR, nach
    24 Stunden raus. Pro Trade 1 % Risiko, hoechstens 3 Positionen."""

    timeframe = "1h"

    def __init__(self, key, name, universe, about, max_positions=3, risk=0.01, cap=0.33, min_liq=2e6):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.max_positions, self.risk, self.cap, self.min_liq = max_positions, risk, cap, min_liq
        self.min_history = 201

    def indicators(self, s):
        return {"hh": ind.shift(ind.rolling_max(s.h, 24), 1), "vavg": ind.shift(ind.sma(s.qv, 24), 1),
                "sma": ind.sma(s.c, 200), "atr": ind.atr(s.h, s.l, s.c, 14),
                "liq": [None if v is None else v * 24 for v in ind.sma(s.qv, 24)]}

    def decide(self, t, pf, equity, prices):
        orders = {}
        for c, p in pf.pos.items():
            i = self.at(c, t)
            if i is None:
                continue
            close, atr, m = self.s[c].c[i], self.x[c]["atr"][i], p["meta"]
            m["high"] = max(m.get("high", close), close)
            level = max(m["stop"], m["high"] - 3.0 * atr)
            if close < level:
                orders[c] = (0.0, None, "Stopp" if level == m["stop"] else "Nachzieh-Stopp")
            elif t + STEP_MS[self.timeframe] - p["t"] >= 24 * STEP_MS[self.timeframe] - STEP_MS[self.timeframe] // 2:
                orders[c] = (0.0, None, "24 Stunden vorbei")
        free = self.max_positions - (len(pf.pos) - len(orders))
        if free <= 0:
            return orders
        cands = []
        for c in self.s:
            i = self.at(c, t)
            if c in pf.pos or i is None or i < self.min_history or not self.liquid(c, i, self.min_liq):
                continue
            s, x = self.s[c], self.x[c]
            close = s.c[i]
            if x["hh"][i] is None or x["vavg"][i] is None or x["atr"][i] is None or x["vavg"][i] <= 0:
                continue
            vr = s.qv[i] / x["vavg"][i]
            if close > x["hh"][i] and vr >= 2.0 and close > x["sma"][i]:
                cands.append((vr, c, close, x["atr"][i]))
        for vr, c, close, atr in sorted(cands, reverse=True)[:free]:
            stop = close - 2.0 * atr
            dist = (close - stop) / close
            if dist <= 0.002:
                continue
            w = min(self.cap, self.risk / dist)
            orders[c] = (w, {"stop": stop, "high": close}, f"Ausbruch, Volumen x{vr:.1f}")
        return orders


# ----------------------------------------------------------------------------------- Kerzen
class CandleAgent(Agent):
    """Kerzenmuster (bullisches Engulfing oder Hammer) im Aufwaertstrend nach einem Ruecksetzer.
    Stopp unter dem Muster, Ziel 2x Risiko, nach 12 Kerzen (2 Tage) raus."""

    timeframe = "4h"

    def __init__(self, key, name, universe, about, max_positions=3, risk=0.01, cap=0.33, min_liq=2e6):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.max_positions, self.risk, self.cap, self.min_liq = max_positions, risk, cap, min_liq
        self.min_history = 51

    def indicators(self, s):
        return {"sma": ind.sma(s.c, 50), "rsi": ind.rsi(s.c, 14),
                "liq": [None if v is None else v * 6 for v in ind.sma(s.qv, 6)]}

    @staticmethod
    def pattern(s, i):
        o, h, l, c = s.o[i], s.h[i], s.l[i], s.c[i]
        po, pc = s.o[i - 1], s.c[i - 1]
        engulf = pc < po and c > o and o <= pc and c >= po
        rng, body = h - l, abs(c - o)
        hammer = rng > 0 and (min(o, c) - l) >= 0.6 * rng and (h - max(o, c)) <= 0.15 * rng and body > 0
        return "Engulfing" if engulf else ("Hammer" if hammer else None)

    def decide(self, t, pf, equity, prices):
        orders = {}
        for c, p in pf.pos.items():
            i = self.at(c, t)
            if i is None:
                continue
            close, m = self.s[c].c[i], p["meta"]
            if close < m["stop"]:
                orders[c] = (0.0, None, "Stopp")
            elif close >= m["target"]:
                orders[c] = (0.0, None, "Ziel erreicht")
            elif t + STEP_MS[self.timeframe] - p["t"] >= 12 * STEP_MS[self.timeframe] - STEP_MS[self.timeframe] // 2:
                orders[c] = (0.0, None, "Zeit vorbei")
        free = self.max_positions - (len(pf.pos) - len(orders))
        if free <= 0:
            return orders
        cands = []
        for c in self.s:
            i = self.at(c, t)
            if c in pf.pos or i is None or i < self.min_history or not self.liquid(c, i, self.min_liq):
                continue
            s, x = self.s[c], self.x[c]
            pat = self.pattern(s, i)
            if not pat or x["rsi"][i - 1] is None or x["rsi"][i - 1] >= 50 or s.c[i] <= x["sma"][i]:
                continue
            stop = min(s.l[i], s.l[i - 1])
            dist = (s.c[i] - stop) / s.c[i]
            if dist < 0.005:
                continue
            cands.append((dist, c, pat, s.c[i], stop))
        for dist, c, pat, close, stop in sorted(cands)[:free]:
            w = min(self.cap, self.risk / dist)
            orders[c] = (w, {"stop": stop, "target": close + 2.0 * (close - stop)}, pat)
        return orders


# ----------------------------------------------------------------------------------- Ichimoku (alter Bot)
class IchimokuAgent(Agent):
    """Die Regel deines alten Bitpanda-Bots (vereinfacht): Schluss ueber der Wolke, Tenkan ueber Kijun,
    Chikou bestaetigt. Raus bei Tenkan unter Kijun, Stopp 2x ATR, Ziel 6x ATR. 1 % Risiko pro Trade."""

    def __init__(self, key, name, universe, about, max_positions=6, risk=0.01, cap=0.25):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.max_positions, self.risk, self.cap = max_positions, risk, cap
        self.min_history = 80

    def indicators(self, s):
        d = ind.ichimoku(s.h, s.l, s.c)
        d["atr"] = ind.atr(s.h, s.l, s.c, 14)
        return d

    def decide(self, t, pf, equity, prices):
        orders = {}
        for c, p in pf.pos.items():
            i = self.at(c, t)
            if i is None:
                continue
            x, close, m = self.x[c], self.s[c].c[i], p["meta"]
            if close < m["stop"]:
                orders[c] = (0.0, None, "Stopp")
            elif close >= m["target"]:
                orders[c] = (0.0, None, "Ziel erreicht")
            elif x["tenkan"][i] < x["kijun"][i]:
                orders[c] = (0.0, None, "Tenkan unter Kijun")
        free = self.max_positions - (len(pf.pos) - len(orders))
        if free <= 0:
            return orders
        for c in self.s:
            if free <= 0:
                break
            i = self.at(c, t)
            if c in pf.pos or i is None or i < self.min_history:
                continue
            x, close = self.x[c], self.s[c].c[i]
            if None in (x["cloud_top"][i], x["tenkan"][i], x["kijun"][i], x["chikou_ok"][i], x["atr"][i]):
                continue
            if close > x["cloud_top"][i] and x["tenkan"][i] > x["kijun"][i] and x["chikou_ok"][i] and close > x["kijun"][i]:
                atr = x["atr"][i]
                dist = 2.0 * atr / close
                w = min(self.cap, self.risk / dist) if dist > 0 else 0.0
                orders[c] = (w, {"stop": close - 2.0 * atr, "target": close + 6.0 * atr}, "Über der Wolke")
                free -= 1
        return orders


# =================================================================================== Runde 2 (20.12.2026)
# Neue Ideen, Parameter ebenfalls VOR dem Test festgelegt (Standardwerte, nicht optimiert).

class SafeMomentumAgent(MomentumAgent):
    """Momentum mit Bremse: wie der Momentum-Agent, aber nur investiert, solange Bitcoin ueber seinem
    100-Tage-Schnitt liegt. Faellt Bitcoin darunter, geht sofort alles in Bargeld (jeden Tag geprueft)."""

    def __init__(self, key, name, universe, about, filter_coin="BTC", filter_n=100, **kw):
        super().__init__(key, name, universe, about, **kw)
        self.filter_coin, self.filter_n = filter_coin, filter_n

    def indicators(self, s):
        d = super().indicators(s)
        d["fsma"] = ind.sma(s.c, self.filter_n)
        return d

    def market_ok(self, t):
        i = self.at(self.filter_coin, t)
        if i is None:
            return None
        f = self.x[self.filter_coin]["fsma"][i]
        return None if f is None else self.s[self.filter_coin].c[i] > f

    def decide(self, t, pf, equity, prices):
        ok = self.market_ok(t)
        if ok is False:
            return {c: (0.0, None, f"Bremse: Bitcoin unter {self.filter_n}-Tage-Schnitt")
                    for c in pf.pos if self.at(c, t) is not None}
        if ok is None:
            return {}
        return super().decide(t, pf, equity, prices)


class FastTrendAgent(TrendAgent):
    """Trend-Regel auf 4-Stunden-Kerzen: dieselbe Logik wie der Trend-Agent, schnellere Durchschnitte."""

    timeframe = "4h"


class DipBuyerAgent(Agent):
    """Kauft kurze Ruecksetzer im Aufwaertstrend (4h-Kerzen): RSI(2) unter 10 und Kurs ueber dem
    200-Kerzen-Schnitt (etwa 33 Tage). Raus, sobald der Kurs wieder ueber dem 5-Kerzen-Schnitt schliesst,
    spaetestens nach 12 Kerzen (2 Tage). Hoechstens 3 Positionen zu je einem Drittel."""

    timeframe = "4h"

    def __init__(self, key, name, universe, about, rsi_max=10.0, trend_n=200, exit_n=5, max_bars=12,
                 max_positions=3, min_liq=2e6):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.rsi_max, self.trend_n, self.exit_n, self.max_bars = rsi_max, trend_n, exit_n, max_bars
        self.max_positions, self.min_liq = max_positions, min_liq
        self.min_history = trend_n + 1

    def indicators(self, s):
        return {"rsi": ind.rsi(s.c, 2), "trend": ind.sma(s.c, self.trend_n), "exit": ind.sma(s.c, self.exit_n),
                "liq": [None if v is None else v * 6 for v in ind.sma(s.qv, 6)]}

    def decide(self, t, pf, equity, prices):
        step = STEP_MS[self.timeframe]
        orders = {}
        for c, p in pf.pos.items():
            i = self.at(c, t)
            if i is None:
                continue
            close, x = self.s[c].c[i], self.x[c]
            if x["exit"][i] is not None and close > x["exit"][i]:
                orders[c] = (0.0, None, "Erholt (über dem 5er-Schnitt)")
            elif t + step - p["t"] >= self.max_bars * step - step // 2:
                orders[c] = (0.0, None, "2 Tage vorbei")
        free = self.max_positions - (len(pf.pos) - len(orders))
        if free <= 0:
            return orders
        cands = []
        for c in self.s:
            i = self.at(c, t)
            if c in pf.pos or i is None or i < self.min_history or not self.liquid(c, i, self.min_liq):
                continue
            x, close = self.x[c], self.s[c].c[i]
            r = x["rsi"][i]
            if r is not None and r < self.rsi_max and x["trend"][i] is not None and close > x["trend"][i]:
                cands.append((r, c))
        for r, c in sorted(cands)[:free]:
            orders[c] = (0.995 / self.max_positions, None, f"Rücksetzer, RSI(2) {r:.0f}")
        return orders


class DayBreakoutAgent(Agent):
    """Tagesausbruch (verbreitete Daytrading-Regel 'Volatility Breakout'): Kauf, sobald eine Stundenkerze
    ueber 'Tageseroeffnung + k x Spanne von gestern' schliesst und die Tageseroeffnung ueber dem Schnitt der
    letzten 5 Tagesschluesse liegt. Verkauf immer zum naechsten Tagesbeginn (00:00 UTC).
    Hoechstens 4 Positionen zu je einem Viertel, hoechstens ein Trade pro Coin und Tag."""

    timeframe = "1h"
    DAY = 86_400_000

    def __init__(self, key, name, universe, about, k=0.5, ma_days=5, max_positions=4, min_liq=2e6):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.k, self.ma_days, self.max_positions, self.min_liq = k, ma_days, max_positions, min_liq
        self.min_history = 24 * (ma_days + 2)

    def indicators(self, s):
        D, n = self.DAY, len(s.t)
        level, ma_ok = [None] * n, [None] * n
        days, cur = [], None          # abgeschlossene Tage: [tag_start, open, high, low, close]
        for i in range(n):
            d = s.t[i] - s.t[i] % D
            if cur is None or d != cur[0]:
                if cur is not None:
                    days.append(cur)
                cur = [d, s.o[i], s.h[i], s.l[i], s.c[i]]
            else:
                cur[2], cur[3], cur[4] = max(cur[2], s.h[i]), min(cur[3], s.l[i]), s.c[i]
            if days and days[-1][0] == d - D:
                y = days[-1]
                level[i] = cur[1] + self.k * (y[2] - y[3])
                last = days[-self.ma_days:]
                if len(last) == self.ma_days and last[0][0] == d - self.ma_days * D:
                    ma_ok[i] = cur[1] > sum(dd[4] for dd in last) / self.ma_days
        return {"level": level, "ma_ok": ma_ok,
                "liq": [None if v is None else v * 24 for v in ind.sma(s.qv, 24)]}

    def decide(self, t, pf, equity, prices):
        D, step = self.DAY, STEP_MS[self.timeframe]
        orders = {}
        for c, p in pf.pos.items():
            if self.at(c, t) is not None and (t + step) // D > p["t"] // D:
                orders[c] = (0.0, None, "Tagesende")
        if (t + step) % D == 0:   # letzte Kerze des Tages: keine neuen Kaeufe
            return orders
        free = self.max_positions - (len(pf.pos) - len(orders))
        if free <= 0:
            return orders
        cands = []
        for c in self.s:
            i = self.at(c, t)
            if c in pf.pos or i is None or i < self.min_history or not self.liquid(c, i, self.min_liq):
                continue
            x, close = self.x[c], self.s[c].c[i]
            lv = x["level"][i]
            if lv is not None and x["ma_ok"][i] and close > lv:
                cands.append((close / lv - 1.0, c))
        for over, c in sorted(cands)[:free]:
            orders[c] = (0.995 / self.max_positions, None, "Tagesausbruch")
        return orders


class FearGreedAgent(Agent):
    """Stimmungs-Agent: kauft Bitcoin bei 'extremer Angst' (Crypto Fear & Greed Index unter 25) und
    verkauft bei 'extremer Gier' (ueber 75). Die Grenzen sind die offiziellen Stufen des Index.
    Benutzt fuer die Kerze ab t den Indexwert vom Tag t (um 00:00 UTC veroeffentlicht, also bekannt)."""

    needs = "fng"

    def __init__(self, key, name, universe, about, coin="BTC", buy_below=25, sell_above=75):
        self.key, self.name, self.universe, self.about = key, name, universe, about
        self.coin, self.buy_below, self.sell_above = coin, buy_below, sell_above
        self.set_fng({})

    def coins(self, cfg):
        return [self.coin]

    def set_fng(self, fng):
        self._ts = sorted(fng)
        self._val = [fng[t] for t in self._ts]

    def value_at(self, t):
        k = bisect.bisect_right(self._ts, t) - 1
        if k < 0 or t - self._ts[k] > 3 * 86_400_000:   # aelter als 3 Tage = veraltet
            return None
        return self._val[k]

    def decide(self, t, pf, equity, prices):
        if self.at(self.coin, t) is None:
            return {}
        v = self.value_at(t)
        if v is None:
            return None   # Stimmungsdaten fehlen: live beim naechsten Lauf nochmal entscheiden
        held = self.coin in pf.pos
        if not held and v < self.buy_below:
            return {self.coin: (0.995, None, f"Extreme Angst (Index {v})")}
        if held and v > self.sell_above:
            return {self.coin: (0.0, None, f"Extreme Gier (Index {v})")}
        return {}


# =================================================================================== Runde 3 (29.12.2026)
# Gold ist PAXG: ein Coin, der den Preis einer Unze Gold abbildet und an der Boerse rund um die Uhr handelbar ist.

class TeamAgent(Agent):
    """Mehrere Agenten in einem Konto: Jeder bekommt einen festen Anteil und rechnet damit, als waere er allein.

    Sinn hat das, wenn sich die Maerkte unabhaengig voneinander bewegen, dann werden die Rueckgaenge kleiner.
    Was ein Teil gerade nicht braucht, bleibt Bargeld (die anderen bekommen nicht mehr)."""

    universe = "team"

    def __init__(self, key, name, about, parts):
        self.key, self.name, self.about, self.parts = key, name, about, parts   # parts: [(Anteil, Agent)]

    def coins(self, cfg):
        self.own = [a.coins(cfg) for _, a in self.parts]                        # wem welcher Coin gehoert
        return [c for own in self.own for c in own]

    def prepare(self, series):
        self.s = series
        for (_, a), own in zip(self.parts, self.own):
            a.prepare({c: series[c] for c in own if c in series})

    def decide(self, t, pf, equity, prices):
        orders = {}
        for share, a in self.parts:
            for c, (w, meta, why) in a.decide(t, _Share(pf, share, a.s), equity, prices).items():
                orders[c] = (w * share, meta, why)
        return orders


class _Share:
    """Sicht auf das Konto fuer einen Teil des Teams: nur seine Coins, Gewichte bezogen auf seinen Anteil."""

    def __init__(self, pf, share, coins):
        self.pf, self.share = pf, share
        self.pos = {c: p for c, p in pf.pos.items() if c in coins}

    def weight(self, coin, prices, equity):
        return self.pf.weight(coin, prices, equity) / self.share


def crypto_gold(gold_share=0.5, **kw):
    """Die Teile des Mix-Agenten: grosse Coins und Gold, beide nach genau derselben Trend-Regel."""
    return [(1 - gold_share, TrendAgent("", "", "majors", "", **kw)), (gold_share, TrendAgent("", "", "gold", "", **kw))]


def three_markets(gold=None, stocks=None, **kw):
    """Die Teile des Drei-Maerkte-Agenten. Gold und Aktien werden nur gehalten: Die Trend-Regel hat dort in 25 Jahren
    geschadet (forschung/maximum.py). Krypto faellt viel tiefer, dort hilft die Bremse."""
    return [(1 / 3, SafeMomentumAgent("", "", "majors", "", **kw)),
            (1 / 3, gold or HoldAgent("", "", "gold", "")), (1 / 3, stocks or HoldAgent("", "", "stocks", ""))]


CARRY = "BTC-ZINS"   # kein echter Coin, sondern der Wert der Doppel-Position des Zinsen-Agenten (data.carry_bars)


class CarryAgent(HoldAgent):
    """Marktneutral: Bitcoin kaufen und mit einem Future gleich viel dagegen wetten. Steigt oder faellt Bitcoin, gleicht
    sich das aus. Uebrig bleiben die Zinsen, die Kaeufer von Futures meistens zahlen (Funding)."""

    def coins(self, cfg):
        return [CARRY]


# =================================================================================== Runde 4 (29.12.2026)
POOL = "HLP"         # ebenfalls kein Coin, sondern der Wert eines Anteils am Kopier-Topf (data.advance_pool)


class HoldThree(HoldAgent):
    """Vergleich fuer den Drei-Maerkte-Agenten: dieselben Maerkte, aber ohne jede Regel."""

    def coins(self, cfg):
        return ["BTC"] + cfg["gold"] + cfg["stocks"]


class PoolAgent(HoldAgent):
    """Legt alles in den groessten Kopier-Topf der Boerse Hyperliquid und laesst es dort liegen."""

    def coins(self, cfg):
        return [POOL]


# =================================================================================== Runde 5 (29.12.2026)
MAXBOT, MAXBOT_1X, MAXBOT_KRAKEN = "MAXIMUM", "MAXIMUM-1X", "MAXIMUM-KRAKEN"   # auch keine Coins, sondern der Wert eines Anteils am Maximum-Bot


class MaximumAgent(HoldAgent):
    """Haelt einen Anteil am Maximum-Bot. Der fuehrt ein eigenes Spielgeld-Konto mit Kaeufen, Verkaeufen und Hebel und
    wird in maxbot/gehirn.py einmal am Tag abgerechnet."""

    def __init__(self, key, name, coin, about):
        super().__init__(key, name, "maxbot", about)
        self.coin = coin

    def coins(self, cfg):
        return [self.coin]


# ----------------------------------------------------------------------------------- Die Liga
def league():
    """Alle Agenten in fester Reihenfolge. Neue Instanzen bei jedem Aufruf (Agenten haben Zustand)."""
    return [
        TrendAgent("trend", "Trend-Agent", "majors",
                   "Große Coins, nur im Aufwärtstrend investiert (4 Durchschnitte), wilde Coins bekommen kleinere Positionen."),
        MomentumAgent("momentum", "Momentum-Agent", "all",
                      "Jeden Montag die 3 stärksten Coins (groß + Meme) der letzten 3 Wochen, sonst Bargeld."),
        TrendAgent("meme_trend", "Meme-Trend-Agent", "memes",
                   "Meme-Coins, nur im Aufwärtstrend, nur wenn genug gehandelt wird.",
                   lookbacks=(10, 20, 50, 100), target_vol=1.0, min_liq=1e6),
        PumpHunterAgent("meme_hunter", "Meme-Jäger", "memes",
                        "Springt auf Meme-Coins nach +20 % in 7 Tagen, raus wenn der kurze Trend bricht."),
        DaytraderAgent("daytrader", "Daytrader", "all",
                       "Stunden-Ausbrüche mit doppeltem Volumen, Stopp und Nachzieh-Stopp, nach 24 h raus."),
        CandleAgent("candles", "Kerzen-Agent", "all",
                    "Engulfing- und Hammer-Kerzen (4 h) im Aufwärtstrend, Stopp unter der Kerze, Ziel 2:1."),
        IchimokuAgent("ichimoku", "Ichimoku (alter Bot)", "majors",
                      "Regel deines alten Bitpanda-Bots: Kurs über der Ichimoku-Wolke."),
        SafeMomentumAgent("momentum_safe", "Momentum mit Bremse", "all",
                          "Wie der Momentum-Agent, aber nur solange Bitcoin über seinem 100-Tage-Schnitt liegt, "
                          "sonst sofort alles in Bargeld."),
        SafeMomentumAgent("momentum_safe_majors", "Momentum mit Bremse, nur große Coins", "majors",
                          "Wie „Momentum mit Bremse“, aber ohne Meme-Coins (nach dem Test hinzugefügt, "
                          "deshalb zählt hier vor allem der Live-Verlauf)."),
        FastTrendAgent("trend_4h", "Trend-Agent schnell", "majors",
                       "Trend-Regel auf 4-Stunden-Kerzen (Durchschnitte über 5 bis 40 Tage), reagiert schneller und "
                       "handelt öfter.", lookbacks=(30, 60, 120, 240)),
        DipBuyerAgent("dip_buyer", "Dip-Käufer", "majors",
                      "Kauft kurze Rücksetzer im Aufwärtstrend (4 h, RSI(2) unter 10), verkauft nach der Erholung, "
                      "spätestens nach 2 Tagen."),
        DayBreakoutAgent("day_breakout", "Tagesausbruch", "majors",
                         "Daytrading: Kauf über Tageseröffnung + halbe Spanne von gestern, Verkauf immer zum Tagesende."),
        FearGreedAgent("fear_greed", "Angst-und-Gier-Agent", "majors",
                       "Kauft Bitcoin bei extremer Angst im Markt (Fear-&-Greed-Index unter 25), verkauft bei extremer "
                       "Gier (über 75)."),
        TrendAgent("gold_trend", "Gold-Trend-Agent", "gold",
                   "Nur Gold (PAXG), dieselbe Regel wie der Trend-Agent: investiert, solange der Goldkurs über seinen "
                   "Durchschnitten liegt."),
        TeamAgent("mix", "Mix-Agent (Krypto + Gold)",
                  "Halb Trend-Agent, halb Gold-Trend-Agent in einem Konto. Soll weniger schwanken als Krypto allein.",
                  crypto_gold()),
        CarryAgent("carry", "Zinsen-Agent", "carry",
                   "Kauft Bitcoin und wettet mit einem Future gleich viel dagegen. Der Kurs ist damit egal, übrig bleiben "
                   "die Zinsen, die Käufer von Futures meistens zahlen. Kleiner, aber ruhiger Ertrag."),
        TeamAgent("three_markets", "Drei-Märkte-Agent",
                  "Ein Drittel Gold und ein Drittel US-Technik-Aktien (Nasdaq-100 als Token QQQ) werden gehalten, ein Drittel ist "
                  "Krypto nach der Regel „Momentum mit Bremse, nur große Coins“. Die drei Märkte bewegen sich meistens unabhängig.",
                  three_markets()),
        PoolAgent("pool", "Kopier-Topf (HLP)", "pool",
                  "Legt alles in den größten Kopier-Topf der Börse Hyperliquid und lässt es dort. Ein Programm handelt für alle "
                  "Einzahler zusammen."),
        MaximumAgent("maximum", "Maximum-Bot", MAXBOT,
                     "12.000 Mini-Strategien stimmen jeden Tag über die 200 meistgehandelten Coins ab und lernen jeden Monat neu dazu. "
                     "Die besten Coins werden gekauft, bei den schlechtesten wird auf fallende Kurse gewettet, mit 3-fachem Einsatz. "
                     "Das Ergebnis des Drei-Märkte-Agenten kommt dazu. Höchster Ertrag im Rückblick, aber auch hohes Risiko."),
        MaximumAgent("maximum_1x", "Maximum-Bot ohne Hebel", MAXBOT_1X,
                     "Dieselben Käufe und Wetten auf fallende Kurse, aber mit einfachem Einsatz und ohne den Drei-Märkte-Agenten."),
        MaximumAgent("maximum_kraken", "Maximum-Bot auf Kraken", MAXBOT_KRAKEN,
                     "Der Maximum-Bot mit voller Stufe, aber nur mit den Coins, Kursen und Zinsen, die Kraken Privatkunden in der EU anbietet: "
                     "8 statt 15 Coins je Seite, dazu Gold, Nasdaq-100 und große Coins. Auch hier nur Spielgeld."),
        HoldAgent("hold_btc", "Nur Bitcoin halten", "majors", "Vergleich: 100 % Bitcoin, nie verkaufen.",
                  only={"BTC"}),
        HoldAgent("hold_majors", "Große Coins halten", "majors",
                  "Vergleich: 8 große Coins gleich verteilt, monatlich ausgeglichen."),
        HoldAgent("hold_memes", "Meme-Coins halten", "memes",
                  "Vergleich: alle Meme-Coins gleich verteilt, monatlich ausgeglichen."),
        HoldAgent("hold_gold", "Nur Gold halten", "gold", "Vergleich: 100 % Gold (PAXG), nie verkaufen."),
        HoldThree("hold_three", "Drei Märkte halten", "team",
                  "Vergleich: je ein Drittel Bitcoin, Gold und Nasdaq-100, monatlich ausgeglichen."),
    ]
