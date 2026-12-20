"""Spielgeld-Konto und Ausfuehrung. Backtest und Live-Lauf benutzen genau diesen Code.

Regeln, die fuer beide gelten:
- Entscheidung am Schluss einer Kerze, Ausfuehrung zum naechsten Kurs (Backtest: Eroeffnung der
  naechsten Kerze, live: aktueller Kurs ein paar Minuten nach Kerzenschluss).
- Jede Order zahlt Gebuehr (fee_rate) und Schlupf (slippage) auf den gehandelten Betrag.
- Kein Hebel, keine Leerverkaeufe, nie mehr ausgeben als Bargeld da ist.
"""

MIN_ORDER = 5.0  # kleinste Order in USDT (wie bei Binance)


class Series:
    """Kerzen eines Coins als Spalten-Listen plus Zeit->Index."""

    __slots__ = ("t", "o", "h", "l", "c", "qv", "idx")

    def __init__(self, bars):
        self.t = [b[0] for b in bars]
        self.o = [b[1] for b in bars]
        self.h = [b[2] for b in bars]
        self.l = [b[3] for b in bars]
        self.c = [b[4] for b in bars]
        self.qv = [b[5] for b in bars]
        self.idx = {t: i for i, t in enumerate(self.t)}


class Portfolio:
    def __init__(self, cash):
        self.cash = float(cash)
        self.pos = {}      # coin -> {"qty", "cost", "proceeds", "t", "entry", "meta"}
        self.fees = 0.0
        self.trades = []   # abgeschlossene Trades
        self.fills = []    # jede einzelne Order

    def value(self, prices):
        return self.cash + sum(p["qty"] * prices.get(c, p["entry"]) for c, p in self.pos.items())

    def weight(self, coin, prices, equity):
        p = self.pos.get(coin)
        if not p or equity <= 0:
            return 0.0
        return p["qty"] * prices.get(coin, p["entry"]) / equity

    # --- Speichern / Laden (Live-Zustand) ---
    def to_dict(self):
        return {"cash": self.cash, "pos": self.pos, "fees": self.fees}

    @classmethod
    def from_dict(cls, d):
        pf = cls(d["cash"])
        pf.pos = d.get("pos", {})
        pf.fees = d.get("fees", 0.0)
        return pf


def execute(pf, orders, prices, fee_rate, slippage, t, equity=None):
    """orders: {coin: (ziel_gewicht, meta, grund)}. Gewicht 0 = alles verkaufen.

    prices: Ausfuehrungskurse. Verkaeufe zuerst, damit Bargeld fuer Kaeufe frei wird.
    """
    if not orders:
        return
    if equity is None:
        equity = pf.value(prices)
    sells, buys = [], []
    for coin, (w, meta, reason) in orders.items():
        px = prices.get(coin)
        if not px or px <= 0:
            continue
        cur = pf.pos.get(coin)
        cur_val = cur["qty"] * px if cur else 0.0
        tgt_val = max(w, 0.0) * equity
        if tgt_val < cur_val and cur:
            sells.append((coin, px, cur_val, tgt_val, reason))
        elif tgt_val > cur_val:
            buys.append((coin, px, cur_val, tgt_val, meta, reason))

    for coin, px, cur_val, tgt_val, reason in sells:
        p = pf.pos[coin]
        full = tgt_val < MIN_ORDER or tgt_val < 0.02 * cur_val
        sell_val = cur_val if full else cur_val - tgt_val
        if not full and sell_val < MIN_ORDER:
            continue
        qty = p["qty"] if full else sell_val / px
        fill_px = px * (1.0 - slippage)
        gross = qty * fill_px
        fee = gross * fee_rate
        pf.cash += gross - fee
        pf.fees += fee
        p["qty"] -= qty
        p["proceeds"] += gross - fee
        pf.fills.append({"t": t, "coin": coin, "side": "SELL", "qty": qty, "price": fill_px,
                         "value": gross, "fee": fee, "reason": reason})
        if full or p["qty"] * px < 1e-9:
            pnl = p["proceeds"] - p["cost"]
            pf.trades.append({"coin": coin, "t_in": p["t"], "t_out": t, "entry": p["entry"], "exit": fill_px,
                              "pnl": pnl, "pnl_pct": pnl / p["cost"] if p["cost"] else 0.0, "reason": reason})
            del pf.pos[coin]

    for coin, px, cur_val, tgt_val, meta, reason in buys:
        want = tgt_val - cur_val
        want = min(want, pf.cash / (1.0 + fee_rate))
        if want < MIN_ORDER:
            continue
        fill_px = px * (1.0 + slippage)
        qty = want / fill_px
        fee = want * fee_rate
        pf.cash -= want + fee
        pf.fees += fee
        p = pf.pos.get(coin)
        if p is None:
            p = pf.pos[coin] = {"qty": 0.0, "cost": 0.0, "proceeds": 0.0, "t": t, "entry": fill_px,
                                "meta": dict(meta or {})}
        else:
            p["entry"] = (p["entry"] * p["qty"] + fill_px * qty) / (p["qty"] + qty)
        p["qty"] += qty
        p["cost"] += want + fee
        pf.fills.append({"t": t, "coin": coin, "side": "BUY", "qty": qty, "price": fill_px,
                         "value": want, "fee": fee, "reason": reason})


def backtest(agent, bars_by_coin, capital=1000.0, fee_rate=0.0015, slippage=0.001, start_t=None, end_t=None):
    """Spielt einen Agenten Kerze fuer Kerze durch. Liefert (portfolio, equity_kurve, exposure_kurve).

    Indikatoren werden auf der ganzen Historie berechnet (sie schauen nur zurueck), gehandelt wird
    erst ab start_t.
    """
    series = {c: Series(b) for c, b in bars_by_coin.items() if b}
    agent.prepare(series)
    timeline = sorted({t for s in series.values() for t in s.t})
    if start_t is not None:
        timeline = [t for t in timeline if t >= start_t]
    if end_t is not None:
        timeline = [t for t in timeline if t <= end_t]
    pf = Portfolio(capital)
    last_close = {}
    # Schlusskurse vor dem Start als Bewertungsbasis
    if timeline:
        for c, s in series.items():
            i = _last_index_before(s.t, timeline[0])
            if i is not None:
                last_close[c] = s.c[i]
    pending = {}
    curve, exposure = [], []
    for t in timeline:
        opens = {}
        for c, s in series.items():
            i = s.idx.get(t)
            if i is not None:
                opens[c] = s.o[i]
        if pending:
            tradable = {c: o for c, o in pending.items() if c in opens}
            eq_open = pf.value({**last_close, **opens})
            execute(pf, tradable, opens, fee_rate, slippage, t, equity=eq_open)
            pending = {}
        for c, s in series.items():
            i = s.idx.get(t)
            if i is not None:
                last_close[c] = s.c[i]
        eq = pf.value(last_close)
        curve.append((t, eq))
        exposure.append((eq - pf.cash) / eq if eq > 0 else 0.0)
        pending = agent.decide(t, pf, eq, last_close) or {}
    return pf, curve, exposure


def _last_index_before(ts, t):
    lo, hi, ans = 0, len(ts) - 1, None
    while lo <= hi:
        mid = (lo + hi) // 2
        if ts[mid] < t:
            ans, lo = mid, mid + 1
        else:
            hi = mid - 1
    return ans
