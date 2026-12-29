"""Runde 4: Was ist das Maximum? Rechnungen mit echten Daten, Ergebnis in .cache/max/ergebnis.json fuer report.py.

rule      Gold und Nasdaq seit 2001: Hilft die Trend-Regel oder ist Halten besser?
variants  Der Drei-Maerkte-Agent mit anderen Einstellungen und im Vergleich zum einfachen Halten
three     Wie viel Hebel vertraegt der Drei-Maerkte-Agent?   nasdaq: und der Nasdaq-100 seit 1986?
traders   Wer schafft 1 % am Tag ein Jahr lang? (Zufalls-Stichprobe aus forschung/kopiertest.py)
pools     Kopier-Toepfe: die groessten Jahr fuer Jahr, und was passiert, wenn man die besten nimmt?

Aufruf im Hauptordner:  python -m forschung.maximum laden   (rund 1 Stunde, darf unterbrochen werden)
                        python -m forschung.maximum
"""
import bisect
import calendar
import json
import os
import random
import statistics as st
import sys
import time
from multiprocessing import Pool

from bot import agents, data, engine
from forschung.kopiertest import get

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE, DIR = os.path.join(ROOT, ".cache"), os.path.join(ROOT, ".cache", "max")
DAY, YEAR = 86_400_000, 365.25
CFG = json.load(open(os.path.join(ROOT, "config.json")))
FUNDS = {"NDX": "%5ENDX", "IRX": "%5EIRX", "GOLD": "GC%3DF", "QQQ": "QQQ"}       # Nasdaq-100, US-Zinsen, Gold-Future, Nasdaq-Fonds
LEVERS = (1, 1.5, 2, 3, 4, 6, 10)


def ms(day):
    return calendar.timegm(time.strptime(day, "%Y-%m-%d")) * 1000


# ------------------------------------------------------------------------------------------------ Daten
def download():
    os.makedirs(DIR, exist_ok=True)
    for name, symbol in FUNDS.items():
        bars = data.fund_history(symbol, 0)
        json.dump([(b[0], b[1], b[4]) for b in bars], open(os.path.join(DIR, name + ".json"), "w"))
        print(name, len(bars), "Tage", flush=True)
    rows = get("https://stats-data.hyperliquid.xyz/Mainnet/vaults")
    want = []
    for r in rows:
        won = [float(x) for x in dict(r["pnls"]).get("allTime") or []]
        if won and max(map(abs, won)) > 1000:                # nur Toepfe, in denen wirklich Geld bewegt wurde (auch geschlossene)
            want.append(r["summary"])
    random.Random(42).shuffle(want)
    big = sorted(want, key=lambda s: -float(s["tvl"]))[:40]
    path = os.path.join(DIR, "toepfe.jsonl")
    done = {json.loads(x)["a"] for x in open(path, encoding="utf-8")} if os.path.exists(path) else set()
    print(len(want), "Toepfe", flush=True)
    with open(path, "a", encoding="utf-8") as f:
        for s in big + [s for s in want if s not in big]:
            if s["vaultAddress"] in done:
                continue
            t0 = time.time()
            try:
                p = dict(get("https://api.hyperliquid.xyz/info", {"type": "portfolio", "user": s["vaultAddress"]}))
                f.write(json.dumps({"a": s["vaultAddress"], "name": s["name"], "closed": s["isClosed"], "tvl": float(s["tvl"]),
                                    "big": s in big, "all": p["allTime"]}) + "\n")
                f.flush()
            except OSError as e:
                print("uebersprungen:", e, flush=True)
                time.sleep(5)
            time.sleep(max(0, 1.05 - (time.time() - t0)))    # erlaubtes Tempo der Boerse einhalten


def fund(name):
    """Tageskerzen fuer die Liga-Rechnung."""
    return [(t, o, max(o, c), min(o, c), c, 1e9) for t, o, c in json.load(open(os.path.join(DIR, name + ".json")))]


# ------------------------------------------------------------------------------------------------ Rechnungen
def summary(t, v, start):
    """Ertrag pro Jahr, groesster Rueckgang und Endwert ab einem Stichtag."""
    i = bisect.bisect_left(t, ms(start))
    top, low = 0.0, 0.0
    for x in v[i:]:
        top = max(top, x)
        low = min(low, x / top - 1)
    grew = v[-1] / v[i]
    return {"year": grew ** (YEAR * DAY / (t[-1] - t[i])) - 1 if grew > 0 else -1.0, "low": low, "end": 1000 * grew}


def play(agent, bars, start, end=None):
    own = agent.coins(CFG)
    _, curve, invested = engine.backtest(agent, {c: bars[c] for c in own if bars.get(c)}, 1000.0, CFG["fee_rate"], CFG["slippage"],
                                         start_t=ms(start), end_t=end)
    return [t for t, _ in curve], [v for _, v in curve], invested


def rule_or_hold():
    bars, out = {"PAXG": fund("GOLD"), "QQQ": fund("QQQ")}, []
    trend, hold = lambda u: agents.TrendAgent("", "", u, ""), lambda u: agents.HoldAgent("", "", u, "")
    for label, make in (("Gold", lambda f: f("gold")), ("Nasdaq-100", lambda f: f("stocks")),
                        ("beide, halb und halb", lambda f: agents.TeamAgent("", "", "", [(0.5, f("gold")), (0.5, f("stocks"))]))):
        t, v, _ = play(make(hold), bars, "2001-06-01")
        t2, v2, _ = play(make(trend), bars, "2001-06-01")
        out.append({"label": label, "hold": summary(t, v, "2001-06-01"), "rule": summary(t2, v2, "2001-06-01")})
    return out


def lever(t, v, invested, size, borrow, start, fee=0.0):
    """Dieselbe Strategie ab `start` mit `size`-fachem Einsatz. Geliehenes Geld kostet Zinsen, bei 0 ist Schluss."""
    i = bisect.bisect_left(t, ms(start))
    out = [1.0]
    for k in range(i + 1, len(v)):
        x = 1 + size * (v[k] / v[k - 1] - 1) - max(size * invested[k - 1] - 1, 0) * borrow(t[k]) - fee / 365
        out.append(max(out[-1] * x, 0.0))
    return summary(t[i:], out, start)


def best_lever(t, v, invested, borrow, start):
    """Der Hebel, der im Nachhinein am meisten gebracht haette."""
    return max((dict(lever(t, v, invested, s / 4, borrow, start), size=s / 4) for s in range(2, 61)), key=lambda r: r["year"])


def league_bars():
    return {c: data.load_cache(CACHE, "1d", c) for c in CFG["majors"] + CFG["gold"] + CFG["stocks"]}


def variants():
    """Der Drei-Maerkte-Agent mit anderen Einstellungen: Ist nur genau eine gut, war es Glueck."""
    hold, trend = lambda u: agents.HoldAgent("", "", u, ""), lambda u: agents.TrendAgent("", "", u, "")
    brake = lambda **kw: agents.SafeMomentumAgent("", "", "majors", "", **kw)
    mix = lambda crypto, share=1 / 3, gold=None, stocks=None: [(share, crypto), ((1 - share) / 2, gold or hold("gold")), ((1 - share) / 2, stocks or hold("stocks"))]
    rows = [("**je ein Drittel, Bremse 100 Tage (Liga)**", agents.three_markets()), ("Bremse 50 Tage", mix(brake(filter_n=50))), ("Bremse 200 Tage", mix(brake(filter_n=200))),
            ("Krypto mit Trend-Regel statt Momentum", mix(trend("majors"))), ("Krypto ohne Regel", mix(hold("majors"))), ("mehr Krypto (50 %)", mix(brake(), 0.5)),
            ("weniger Krypto (20 %)", mix(brake(), 0.2)), ("Gold auch mit Trend-Regel", mix(brake(), gold=trend("gold"))), ("Nasdaq auch mit Trend-Regel", mix(brake(), stocks=trend("stocks"))),
            ("nur Gold und Nasdaq halten", [(0.5, hold("gold")), (0.5, hold("stocks"))]), ("nur Nasdaq halten", [(1, hold("stocks"))]), ("nur Gold halten", [(1, hold("gold"))]),
            ("nur große Coins halten", [(1, hold("majors"))])]
    bars, out = league_bars(), []
    for label, parts in rows:
        t, v, _ = play(agents.TeamAgent("", "", "", parts), bars, "2021-04-01")
        out.append({"label": label, "long": summary(t, v, "2021-04-01"), "short": summary(t, v, "2022-01-01"), "last": summary(t, v, "2025-12-28")})
    return out


def three_levers():
    """Der beste Agent der Liga mit immer mehr Hebel."""
    bars = league_bars()
    t, v, e = play(agents.TeamAgent("", "", "", agents.three_markets()), bars, "2021-04-01")
    paid = {}
    for at, r in json.load(open(os.path.join(CACHE, "funding", "BTC.json")))["funding"]:
        paid[at // DAY] = paid.get(at // DAY, 0) + r
    borrow = lambda at: max(paid.get(at // DAY, 0), 0.06 / 365)              # Zinsen der Futures, mindestens 6 % im Jahr
    out = {"starts": ["2021-04-01", "2022-01-01"]}
    out["rows"] = [[size] + [lever(t, v, e, size, borrow, s) for s in out["starts"]] for size in LEVERS]
    out["best"] = [best_lever(t, v, e, borrow, s) for s in out["starts"]]
    return out


def nasdaq_levers():
    """Nasdaq-100 seit 1986, taeglich auf denselben Hebel gestellt (so arbeiten Hebel-Fonds). Kursindex ohne Dividenden."""
    rows, rate = json.load(open(os.path.join(DIR, "NDX.json"))), json.load(open(os.path.join(DIR, "IRX.json")))
    rt, rv = [r[0] for r in rate], [r[2] / 100 for r in rate]
    t, v = [r[0] for r in rows], [r[2] for r in rows]
    # geliehen wird zum US-Geldmarktzins + 0,5 %, dazu 0,95 % Fondsgebuehr im Jahr
    borrow = lambda at: (rv[max(bisect.bisect_right(rt, at) - 1, 0)] + 0.005) / 365
    out = {"starts": ["1986-01-02", "2010-01-04"]}
    out["rows"] = [[size] + [lever(t, v, [1.0] * len(v), size, borrow, s, 0.0095 if size > 1 else 0.0) for s in out["starts"]] for size in LEVERS]
    return out


def points(row):
    h = row["all"]
    return [int(t) for t, _ in h["pnlHistory"]], [float(x) for _, x in h["accountValueHistory"]], [float(x) for _, x in h["pnlHistory"]]


def profit(acc, a, b):
    """Gewinn zwischen zwei Tagen im Verhaeltnis zum hoechsten eingezahlten Geld (so aehnlich rechnet auch die Trading-WM)."""
    t, held, won = acc
    i, j = bisect.bisect_right(t, a) - 1, bisect.bisect_right(t, b) - 1
    if i < 0 or a - t[i] > 20 * DAY or b - t[j] > 20 * DAY or won[i] == won[j]:
        return None
    paid_in = most = held[i]
    for k in range(i + 1, j + 1):
        paid_in += (held[k] - held[k - 1]) - (won[k] - won[k - 1])
        most = max(most, paid_in)
    return (won[j] - won[i]) / most if most >= 1000 else None


def without_gift(acc):
    """Am 29.11.2024 hat die Boerse Gratis-Coins verteilt. Dieser Sprung zaehlt hier als Einzahlung, nicht als Gewinn."""
    t, held, won = acc
    j = bisect.bisect_left(t, ms("2024-11-29"))
    gift = won[j] - won[j - 1] if 0 < j < len(t) else 0
    return (t, held, won[:j] + [w - gift for w in won[j:]]) if gift > 0 else acc


def traders():
    """1 % je Boersentag sind ohne Zinseszins +250 % im Jahr."""
    accs = [points(json.loads(x)) for x in open(os.path.join(CACHE, "copy", "hist.jsonl"), encoding="utf-8")]
    accs = [a for a in accs if len(a[0]) == len(a[1]) == len(a[2]) and len(a[0]) > 2]
    years = [[profit(a, ms(f"{y - 1}-12-28"), ms(f"{y}-12-27")) for a in accs] for y in (2025, 2026)]
    out = {"sample": len(accs), "years": {}}
    for y, r in zip(("2025", "2026"), years):
        r = [x for x in r if x is not None]
        out["years"][y] = {"n": len(r), "median": st.median(r), "best": max(r), "daily": sum(x >= 2.5 for x in r), "lost": sum(x < 0 for x in r),
                           "medallion": sum(x > 0.39 for x in r), "halved": sum(x < -0.5 for x in r)}
    both = [(a, b) for a, b in zip(*years) if a is not None and b is not None]
    out["both"] = {"n": len(both), "daily": sum(min(p) >= 2.5 for p in both), "medallion": sum(min(p) > 0.39 for p in both), "plus": sum(min(p) > 0 for p in both)}
    # strenger: nicht nur Kalenderjahre, sondern jeder Startmonat seit Anfang 2023, je Konto zaehlt der beste
    end, step = ms("2026-12-27"), 360 * DAY
    starts, best, best2 = [end - k * 30 * DAY for k in range(12, 48)], [], []
    for a in map(without_gift, accs):
        y = {s: r for s in starts if (r := profit(a, s, s + step)) is not None}
        pairs = [min(r, y[s + step]) for s, r in y.items() if s + step in y]
        best += [max(y.values())] if y else []
        best2 += [max(pairs)] if pairs else []
    out["any"] = {"n": len(best), "daily": sum(x >= 2.5 for x in best), "n2": len(best2), "daily2": sum(x >= 2.5 for x in best2)}
    return out


def pools():
    P = []
    for x in open(os.path.join(DIR, "toepfe.jsonl"), encoding="utf-8"):
        row = json.loads(x)
        t, held, won = points(row)
        if len(t) > 2:
            pts, v = list(zip(t, held, won)), [1.0]
            for a, b in zip(pts, pts[1:]):
                v.append(v[-1] * max(1 + data.pool_return(a, b), 0.0))
            P.append((row, t, held, v))
    now = max(p[1][-1] for p in P)

    def grown(p, a, b):
        i, j = bisect.bisect_right(p[1], a) - 1, bisect.bisect_right(p[1], b) - 1
        return p[3][j] / p[3][max(i, 0)] - 1 if p[3][max(i, 0)] > 0 else -1.0

    years = {y: (ms(f"{y}-01-01"), ms(f"{y + 1}-01-01")) for y in (2023, 2024, 2025, 2026)}
    big = [{"name": p[0]["name"], "tvl": p[0]["tvl"], "low": min(x / max(p[3][:k + 1]) - 1 for k, x in enumerate(p[3])),
            "by_year": {y: grown(p, a, b) for y, (a, b) in years.items() if p[1][0] < b}}
           for p in sorted(P, key=lambda p: -p[0]["tvl"]) if p[0]["big"]]
    old = [p for p in P if p[1][0] < years[2024][0] and p[2][bisect.bisect_right(p[1], years[2024][0]) - 1] >= 10_000]
    always = [p[0]["name"] for p in old if all(grown(p, *years[y]) > 0 for y in (2024, 2025, 2026))]
    out = {"loaded": len(P), "big": big, "old": len(old), "always": always, "pick": []}
    for look, hold in ((90, 90), (180, 90), (365, 180)):
        after, crowd, money, rounds = [], [], 1.0, 0
        for t in range(ms("2024-07-01"), now - hold * DAY + 5 * DAY, hold * DAY):
            c = []
            for p in P:
                i = bisect.bisect_right(p[1], t) - 1
                if i < 2 or p[2][i] < 10_000 or p[1][0] > t - look * DAY or t - p[1][i] > 20 * DAY:
                    continue
                j = bisect.bisect_right(p[1], t - look * DAY) - 1
                if p[3][i] != p[3][j] and p[3][j] > 0 and p[3][i] > 0:
                    x = grown(p, t, t + hold * DAY)
                    c.append((p[3][i] / p[3][j] - 1, x - 0.1 * max(x, 0)))         # 10 % vom Gewinn bekommt der Leiter
            if len(c) < 15:
                continue
            c.sort(reverse=True)
            top = [x for _, x in c[:max(3, len(c) // 10)]]
            after, crowd, rounds = after + top, crowd + [x for _, x in c], rounds + 1
            money *= 1 + sum(min(x, 3) for x in top) / len(top)
        if after:
            out["pick"].append({"look": look, "hold": hold, "rounds": rounds, "n": len(after), "median": st.median(after), "plus": sum(x > 0 for x in after) / len(after),
                                "halved": sum(x < -0.5 for x in after) / len(after), "crowd_median": st.median(crowd), "crowd_plus": sum(x > 0 for x in crowd) / len(crowd),
                                "end": 1000 * money})
    return out


PARTS = {"rule": rule_or_hold, "variants": variants, "three": three_levers, "nasdaq": nasdaq_levers, "traders": traders, "pools": pools}


def part(name):
    return name, PARTS[name]()


def main():
    with Pool(6) as pool:
        out = dict(pool.map(part, PARTS, chunksize=1))
    json.dump(out, open(os.path.join(DIR, "ergebnis.json"), "w", encoding="utf-8"), ensure_ascii=False)
    show = lambda s: f"{s['year']:+.1%}/Jahr, tief {s['low']:.0%}, 1.000 -> {s['end']:,.0f}"
    for r in out["rule"]:
        print(f"{r['label']}: halten {show(r['hold'])} | Regel {show(r['rule'])}")
    for r in out["variants"]:
        print(f"  {r['label'][:44]:44s} ab 04/2021 {show(r['long'])} | ab 2022 {show(r['short'])} | 12 Monate {r['last']['end'] / 1000 - 1:+.1%}")
    for name in ("three", "nasdaq"):
        print(name, out[name]["starts"], "bester Hebel:", [(r["size"], show(r)) for r in out[name].get("best", [])])
        for size, *rows in out[name]["rows"]:
            print(f"  {size:>4}x ", " | ".join(show(r) for r in rows))
    print("Haendler", out["traders"])
    p = out["pools"]
    print("Toepfe geladen", p["loaded"], "| Anfang 2024 offen ab 10.000 $:", p["old"], "| davon 2024, 2025 und 2026 im Plus:", p["always"])
    for r in p["pick"]:
        print("  ", r)
    for r in p["big"][:12]:
        print("  ", r["name"][:36], f"{r['tvl'] / 1e6:.1f} Mio.", {y: f"{x:+.0%}" for y, x in r["by_year"].items()}, f"tief {r['low']:.0%}")


if __name__ == "__main__":
    download() if sys.argv[1:] == ["laden"] else main()
