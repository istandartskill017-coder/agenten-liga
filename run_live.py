"""Ein Lauf der Spielgeld-Liga. In der Cloud jede Stunde, lokal zum Testen:  python run_live.py

Ablauf: Kurse holen -> jeder Agent entscheidet auf der zuletzt abgeschlossenen Kerze ->
Spielgeld-Orders zum aktuellen Kurs (Schluss der letzten Stundenkerze) -> state/ und README.md schreiben.

Echtes Geld gibt es hier nicht: kein Boersenkonto, keine Schluessel, keine Orders an eine Boerse.
"""
import csv
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from bot import agents, charts, data, engine

ROOT = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.path.join(ROOT, "state")
STATE = os.path.join(STATE_DIR, "league.json")
EQUITY = os.path.join(STATE_DIR, "equity.csv")
TRADES = os.path.join(STATE_DIR, "trades.csv")
MAXBOT = os.path.join(STATE_DIR, "maxbot.json")          # geschrieben von maxbot/gehirn.py
MAXBOT_KRAKEN = os.path.join(STATE_DIR, "maxbot_kraken.json")
LAST_N = {"1d": 400, "4h": 300, "1h": 400}
BENCH = {"trend": "hold_majors", "momentum": "hold_majors", "meme_trend": "hold_memes", "meme_hunter": "hold_memes",
         "daytrader": "hold_majors", "candles": "hold_majors", "ichimoku": "hold_majors",
         "momentum_safe": "hold_majors", "momentum_safe_majors": "hold_majors", "trend_4h": "hold_majors",
         "dip_buyer": "hold_majors",
         "day_breakout": "hold_majors", "fear_greed": "hold_btc", "gold_trend": "hold_gold", "mix": "hold_majors",
         "carry": "hold_btc", "three_markets": "hold_three", "pool": "hold_btc",
         "maximum": "hold_btc", "maximum_1x": "hold_btc", "maximum_kraken": "maximum"}


def iso(t_ms):
    return time.strftime("%Y-%m-%d %H:%M", time.gmtime(t_ms / 1000))


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
    os.replace(tmp, path)


def append_csv(path, header, rows):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerows(rows)


def fetch_all(coins, timeframes):
    bars, sources, errors = {tf: {} for tf in timeframes}, {}, []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futs = {pool.submit(data.recent_bars, c, tf, LAST_N[tf]): (c, tf) for tf in timeframes for c in coins}
        for f in as_completed(futs):
            c, tf = futs[f]
            try:
                b, src = f.result()
                if len(b) >= 2:
                    bars[tf][c] = b
                    sources[src] = sources.get(src, 0) + 1
            except Exception as e:  # ein fehlender Coin darf den Lauf nicht stoppen
                errors.append(f"{c} {tf}: {e}")
    return bars, sources, errors


def run(now=None):
    now = now or int(time.time() * 1000)
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    os.makedirs(STATE_DIR, exist_ok=True)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {"started": now, "agents": {}, "last_prices": {}}
    league = agents.league()
    coins = sorted({c for a in league for c in a.coins(cfg)} - {agents.CARRY, agents.POOL, agents.MAXBOT, agents.MAXBOT_1X, agents.MAXBOT_KRAKEN})
    timeframes = sorted({a.timeframe for a in league} | {"1h"})
    bars, sources, errors = fetch_all(coins, timeframes)
    if not bars["1h"]:
        state["status"] = {"t": now, "ok": False, "msg": "Keine Kursdaten erreichbar, dieser Lauf hat nichts getan.",
                           "errors": errors[:10]}
        save_json(STATE, state)
        write_readme(state, cfg, league)
        return state

    try:                                             # Zinsen-Agent: Wert seiner Doppel-Position fortschreiben
        rates, src = data.funding_recent()
        level = data.advance_carry(state, rates, now)
        bars["1d"][agents.CARRY] = data.carry_bars(rates, "1d", now, level)
        bars["1h"][agents.CARRY] = [(now - 3_600_000, level, level, level, level, 0.0)]
        sources[src] = 1
    except Exception as e:                           # fehlt die Quelle, zaehlt der naechste Lauf die Zinsen nach
        errors.append(f"Zinsen bei Bitcoin-Futures: {e}")
    try:                                             # Kopier-Topf: Wert eines Anteils fortschreiben
        level, day = data.advance_pool(state, data.pool_points()[-1]), 86_400_000
        bars["1d"][agents.POOL] = [(now // day * day - day, level, level, level, level, 0.0)]
        bars["1h"][agents.POOL] = [(now - 3_600_000, level, level, level, level, 0.0)]
        sources["hyperliquid"] = 1
    except Exception as e:
        errors.append(f"Kopier-Topf: {e}")
    for name, path, parts in (("Maximum-Bot", MAXBOT, ((agents.MAXBOT, "wert3"), (agents.MAXBOT_1X, "wert1"))),
                              ("Maximum-Bot auf Kraken", MAXBOT_KRAKEN, ((agents.MAXBOT_KRAKEN, "wert"),))):
        try:                                         # Maximum-Bot: Wert eines Anteils, abgerechnet bis gestern
            mb, day = read_maxbot(path), 86_400_000
            for coin, key in parts:
                level = max(100 * mb[key], 1e-6)
                bars["1d"][coin] = [(now // day * day - day, level, level, level, level, 0.0)]
                bars["1h"][coin] = [(now - 3_600_000, level, level, level, level, 0.0)]
            if mb["tag"] < iso(now - 3 * day)[:10]:
                errors.append(f"{name}: seit {mb['tag']} nicht mehr abgerechnet")
        except (OSError, KeyError, ValueError) as e:
            errors.append(f"{name}: {e}")

    fng = {}
    if any(getattr(a, "needs", None) == "fng" for a in league):
        try:
            fng = data.fear_greed(30)
        except Exception as e:  # Stimmungsdaten fehlen: dieser Agent wartet auf den naechsten Lauf
            errors.append(f"Fear-&-Greed-Index: {e}")

    # aktueller Kurs = Schluss der letzten abgeschlossenen Stundenkerze (Minuten alt)
    prices = dict(state.get("last_prices", {}))
    prices.update({c: b[-1][4] for c, b in bars["1h"].items()})
    state["last_prices"] = prices
    fills_out, equity_rows = [], []

    for agent in league:
        st = state["agents"].setdefault(agent.key, {"pf": engine.Portfolio(cfg["start_capital"]).to_dict(),
                                                    "started": now, "last_t": 0, "peak": cfg["start_capital"],
                                                    "max_dd": 0.0, "n_trades": 0, "wins": 0, "recent": []})
        pf = engine.Portfolio.from_dict(st["pf"])
        series = {c: engine.Series(b) for c, b in bars[agent.timeframe].items() if c in agent.coins(cfg)}
        if getattr(agent, "needs", None) == "fng":
            agent.set_fng(fng)
        if series:
            agent.prepare(series)
            t_dec = max(s.t[-1] for s in series.values())
            closes = dict(prices)
            closes.update({c: s.c[-1] for c, s in series.items() if s.t[-1] == t_dec})
            # None = Agent kann noch nicht entscheiden (z. B. Stimmungsdaten fehlen) -> naechster Lauf
            orders = agent.decide(t_dec, pf, pf.value(closes), closes) if t_dec > st["last_t"] else None
            if orders is not None:
                n_before = len(pf.trades)
                engine.execute(pf, orders, prices, cfg["fee_rate"], cfg["slippage"], now)
                st["last_t"] = t_dec
                for tr in pf.trades[n_before:]:
                    st["n_trades"] += 1
                    st["wins"] += tr["pnl"] > 0
                    st["recent"] = (st["recent"] + [dict(tr, agent=agent.key)])[-20:]
                for fl in pf.fills:
                    fills_out.append([iso(now), agent.key, fl["coin"], fl["side"], f"{fl['qty']:.8g}",
                                      f"{fl['price']:.8g}", f"{fl['value']:.2f}", f"{fl['fee']:.4f}", fl["reason"]])
        eq = pf.value(prices)
        st["peak"] = max(st["peak"], eq)
        st["max_dd"] = min(st["max_dd"], eq / st["peak"] - 1.0)
        st["equity"] = eq
        st["pf"] = pf.to_dict()
        equity_rows.append([now, iso(now), agent.key, f"{eq:.2f}"])

    append_csv(EQUITY, ["t", "zeit_utc", "agent", "wert"], equity_rows)
    if fills_out:
        append_csv(TRADES, ["zeit_utc", "agent", "coin", "seite", "menge", "kurs", "wert_usdt", "gebuehr", "grund"],
                   fills_out)
    state["status"] = {"t": now, "ok": True, "sources": sources, "errors": errors[:10],
                       "msg": f"{len(fills_out)} Spielgeld-Orders in diesem Lauf"}
    save_json(STATE, state)
    write_chart(league, cfg["start_capital"])
    write_readme(state, cfg, league)
    return state


# ------------------------------------------------------------------------------------- Anzeige
def read_maxbot(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def maxbot_lines(path=MAXBOT, title="Was der Maximum-Bot gerade macht", stake=3):
    """Was der Maximum-Bot gerade haelt und was er als Naechstes will, fuer die Startseite."""
    try:
        mb = read_maxbot(path)
    except (OSError, ValueError):
        return []
    now, plan = mb["haelt"], (mb["ziele"] or [{"w": mb["haelt"]}])[-1]["w"]
    label = lambda c: "BTC" if c == "PF_XBTUSD" else c.removeprefix("PF_").removesuffix("USDT").removesuffix("USD")

    def side(w, sign):
        top = sorted((c for c in w if w[c] * sign > 0), key=lambda c: -abs(w[c]))
        return (f"{len(top)} Coins, die größten: " + ", ".join(f"{label(c)} {abs(w[c]) * stake * 100:.1f} %".replace(".", ",")
                                                           for c in top[:8])) if top else "noch nichts"
    L = ["", f"## {title}", "",
         f"Abgerechnet bis {mb['tag']}. Entschieden wird jeden Vormittag, ausgeführt zum nächsten Tagesschluss (00:00 Uhr UTC). "
         + ("Die Prozente sind der Anteil am Konto beim 3-fachen Einsatz. " if stake > 1 else "Die Prozente sind der Anteil am Konto, PAXG ist Gold und QQQX der Nasdaq-100. ")
         + "Je Order werden 0,05 % Gebühr und 0,10 % Schlupf auf den vollen Einsatz abgezogen.", "",
         f"- **Gekauft:** {side(now, 1)}", f"- **Wette auf fallende Kurse:** {side(now, -1)}"]
    if mb["ziele"]:
        L += [f"- **Plan, kaufen:** {side(plan, 1)}", f"- **Plan, auf fallende Kurse wetten:** {side(plan, -1)}"]
    return L


def read_equity():
    out = {}
    if not os.path.exists(EQUITY):
        return out
    with open(EQUITY, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault(r["agent"], []).append((int(r["t"]), float(r["wert"])))
    return out


def bench_since(bench, t0, start):
    """Vergleichskurve erst ab dem Einstieg des Agenten, auf dasselbe Startkapital gebracht.

    Agenten, die spaeter dazukommen, werden so nur mit der Zeit verglichen, in der sie mitspielen."""
    part = [(t, v) for t, v in bench or [] if t >= t0]
    if not part or part[0][0] == bench[0][0]:
        return bench
    return [(t, v / part[0][1] * start) for t, v in part]


def write_chart(league, start=1000.0):
    eq = read_equity()
    panels = []
    for a in league:
        if a.key.startswith("hold_") or len(eq.get(a.key, [])) < 2:
            continue
        b = BENCH.get(a.key)
        panels.append({"name": a.name, "curve": eq[a.key], "bench": bench_since(eq.get(b), eq[a.key][0][0], start),
                       "bench_name": _name(league, b)})
    if panels:
        svg = charts.small_multiples(panels, "Spielgeld-Liga seit dem Start",
                                     "Wert jedes Agenten (Start 1.000 USDT) gegen einfaches Halten, log. Skala")
        with open(os.path.join(STATE_DIR, "chart.svg"), "w", encoding="utf-8") as f:
            f.write(svg)


def _name(league, key):
    return next((a.name for a in league if a.key == key), key)


def _pct(x):
    x = 0.0 if abs(x) < 0.0005 else x
    return f"{x * 100:+.1f} %".replace(".", ",").replace("+0,0", "0,0")


def _num(v):
    return f"{v:,.0f}".replace(",", ".")


def write_readme(state, cfg, league):
    cap = cfg["start_capital"]
    st = state.get("status", {})
    rows = []
    for a in league:
        s = state["agents"].get(a.key)
        if not s:
            continue
        pos = ", ".join(sorted(s["pf"]["pos"])) or "nur Bargeld"
        if a.universe == "maxbot":
            pos = "siehe unten"
        hit = f"{s['wins'] / s['n_trades'] * 100:.0f} %" if s["n_trades"] else "-"
        rows.append((s.get("equity", cap), a, s, pos, hit))
    rows.sort(key=lambda r: -r[0])
    days = max((st.get("t", 0) - state.get("started", 0)) / 86_400_000, 0)
    src = ", ".join(f"{k} ({v})" for k, v in (st.get("sources") or {}).items()) or "-"
    L = ["# Agenten-Liga mit Spielgeld", "",
         "> **Nur Spielgeld.** Kein Börsenkonto, keine Schlüssel, keine echten Orders. "
         "Jeder Agent hat beim Start 1.000 USDT Spielgeld bekommen und handelt nach einer festen Regel. "
         "Gebühr 0,15 % + Schlupf 0,10 % pro Order sind eingerechnet.", "",
         f"**Stand:** {iso(st.get('t', 0))} UTC · **läuft seit:** {str(round(days, 1)).replace('.', ',')} Tagen · "
         f"**Lauf:** {'ok' if st.get('ok') else 'FEHLER'} · {st.get('msg', '')} · **Daten:** {src}", ""]
    if st.get("errors"):
        L += [f"<details><summary>Hinweise zu Daten ({len(st['errors'])})</summary>\n",
              *[f"- {e}" for e in st["errors"]], "</details>", ""]
    L += ["| Platz | Agent | Wert | seit Start | größter Rückgang | Trades | Treffer | hält gerade |",
          "|---:|---|---:|---:|---:|---:|---:|---|"]
    for k, (eqv, a, s, pos, hit) in enumerate(rows, 1):
        late = s.get("started", 0) - state.get("started", 0) > 86_400_000   # spaeter dazugekommen
        since = time.strftime(" (seit %d.%m.)", time.gmtime(s["started"] / 1000)) if late else ""
        L.append(f"| {k} | **{a.name}**{since} | {_num(eqv)} | {_pct(eqv / cap - 1)} | {_pct(s['max_dd'])} | "
                 f"{s['n_trades']} | {hit} | {pos} |")
    L += ["", "![Verlauf](state/chart.svg)" if os.path.exists(os.path.join(STATE_DIR, "chart.svg")) else
          "_Das Diagramm erscheint nach dem zweiten Lauf._", "",
          "## Was die Agenten tun", ""]
    L += [f"- **{a.name}** ({a.timeframe}): {a.about}" for a in league]
    L += maxbot_lines() + maxbot_lines(MAXBOT_KRAKEN, "Was der Maximum-Bot auf Kraken gerade macht", 1)
    recent = sorted((tr for s in state["agents"].values() for tr in s.get("recent", [])),
                    key=lambda tr: tr["t_out"], reverse=True)[:12]
    if recent:
        L += ["", "## Letzte abgeschlossene Trades", "", "| Ende (UTC) | Agent | Coin | Ergebnis | Grund |",
              "|---|---|---|---:|---|"]
        L += [f"| {iso(tr['t_out'])} | {_name(league, tr['agent'])} | {tr['coin']} | {_pct(tr['pnl_pct'])} | {tr['reason']} |"
              for tr in recent]
    L += ["", "## Wichtig", "",
          "- Vergangene und Spielgeld-Ergebnisse sagen nichts Sicheres über die Zukunft voraus.",
          "- Die Vergangenheits-Tests aller Agenten stehen in [RESULTS.md](RESULTS.md).",
          "- Alle Orders: [state/trades.csv](state/trades.csv), Werte je Stunde: [state/equity.csv](state/equity.csv).", ""]
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    try:
        s = run()
        print(s["status"]["msg"], "| Daten:", s["status"].get("sources"), "| Hinweise:", len(s["status"].get("errors", [])))
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(1)
