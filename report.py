"""Schreibt RESULTS.md und die Diagramme in results/ aus .cache/results.json (vorher: python backtest.py)."""
import json
import os
import time

from bot import charts

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH = {"trend": "hold_majors", "momentum": "hold_majors", "meme_trend": "hold_memes", "meme_hunter": "hold_memes",
         "daytrader": "hold_majors", "candles": "hold_majors", "ichimoku": "hold_majors"}


def pct(x, d=0):
    if x is None:
        return "-"
    x = 0.0 if abs(x) < 0.5 * 10 ** (-2 - d) else x
    return f"{x * 100:+,.{d}f} %".replace(",", "X").replace(".", ",").replace("X", ".")


def num(x, d=2):
    return "-" if x is None else f"{x:.{d}f}".replace(".", ",")


def day(t):
    return time.strftime("%d.%m.%Y", time.gmtime(t / 1000))


def main():
    R = json.load(open(os.path.join(ROOT, ".cache", "results.json")))
    A = R["agents"]
    order = sorted(A, key=lambda k: -(A[k]["common"]["sharpe"] or 0))
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)

    def panels(curve_key):
        out = []
        for k in order:
            if k.startswith("hold_") or curve_key not in A[k]:
                continue
            b = BENCH.get(k)
            bench = A.get(b, {}).get(curve_key)
            out.append({"name": A[k]["name"], "curve": [tuple(p) for p in A[k][curve_key]],
                        "bench": [tuple(p) for p in bench] if bench else None,
                        "bench_name": A.get(b, {}).get("name", "Halten")})
        return out

    first = min(A[k]["common"]["start"] for k in A)
    svg = charts.small_multiples(panels("curve"), f"Backtest {day(first)} bis {day(R['data_end'])}",
                                 "Wert jedes Agenten (Start 1.000 USDT) gegen einfaches Halten, logarithmische Skala")
    open(os.path.join(ROOT, "results", "chart_common.svg"), "w", encoding="utf-8").write(svg)
    long_panels = panels("long_curve")
    if long_panels:
        svg = charts.small_multiples(long_panels, "Lange Sicht seit 2018 (nur Tages-Agenten)",
                                     "Wert gegen einfaches Halten, logarithmische Skala")
        open(os.path.join(ROOT, "results", "chart_long.svg"), "w", encoding="utf-8").write(svg)

    years = sorted({y for k in A for y in A[k]["common"]["by_year"]})
    L = ["# Backtest der Agenten-Liga (Vergangenheit)", "",
         f"Daten: Binance, öffentliche Kurse, {day(first)} bis {day(R['data_end'])}. "
         f"Jeder Agent startet mit 1.000 USDT Spielgeld. Pro Order kosten Gebühr "
         f"{num(R['fee_rate'] * 100)} % und Schlupf {num(R['slippage'] * 100)} %. "
         "Die Regeln wurden vorher festgelegt und nicht auf diese Daten optimiert.", "",
         "Sortiert nach Sharpe-Zahl (Ertrag im Verhältnis zur Schwankung; über 1 ist gut, unter 0,5 ist schwach).", "",
         "## Gleicher Zeitraum für alle", "",
         "| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe | letzte 12 Monate | abgeschl. Trades | Treffer | Gebühren |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in order:
        s, s12 = A[k]["common"], A[k]["last12m"]
        L.append(f"| **{A[k]['name']}** | {pct(s['total'])} | {pct(s['cagr'])} | {pct(s['max_dd'])} | "
                 f"{num(s['sharpe'])} | {pct(s12.get('total'))} | {s['trades'] or '-'} | "
                 f"{pct(s['win_rate']).replace('+', '') if s['win_rate'] is not None else '-'} | {s['fees']:.0f} USDT |")
    L += ["", "![Backtest](results/chart_common.svg)", "",
          "## Jahr für Jahr", "", "| Agent | " + " | ".join(str(y) for y in years) + " |",
          "|---|" + "---:|" * len(years)]
    for k in order:
        by = A[k]["common"]["by_year"]
        L.append(f"| {A[k]['name']} | " + " | ".join(pct(by.get(str(y), by.get(y))) for y in years) + " |")
    L += ["", "## Gebühren-Test", "",
          "Gleicher Zeitraum, nur die Kosten pro Order (Gebühr + Schlupf) verändert.", "",
          "| Agent | günstig (0,1 %) | normal (0,25 %) | teuer (0,5 %) |", "|---|---:|---:|---:|"]
    for k in order:
        f = A[k]["fee_sensitivity"]
        L.append(f"| {A[k]['name']} | {pct(f['0.10'])} | {pct(f['0.25'])} | {pct(f['0.50'])} |")
    longs = [k for k in order if "long" in A[k]]
    if longs:
        L += ["", "## Lange Sicht seit 2018 (nur Tages-Agenten)", "",
              "| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe |", "|---|---:|---:|---:|---:|"]
        for k in longs:
            s = A[k]["long"]
            L.append(f"| {A[k]['name']} | {pct(s['total'])} | {pct(s['cagr'])} | {pct(s['max_dd'])} | {num(s['sharpe'])} |")
        L += ["", "![Lange Sicht](results/chart_long.svg)"]
    rpath = os.path.join(ROOT, ".cache", "robust.json")
    if os.path.exists(rpath):
        rob = json.load(open(rpath))
        L += ["", "## Robustheit: andere Einstellungen", "",
              "Wenn nur genau eine Einstellung gut ist, war es Glück. Hier dieselben Regeln mit anderen Zahlen "
              "(nur große Coins, gleiche Kosten). Die Liga benutzt die markierte Zeile, ausgewählt **vor** dem Test.", "",
              "| Variante | 2023 bis heute | größter Rückgang | seit 2018 | größter Rückgang |", "|---|---:|---:|---:|---:|"]
        for r in rob:
            c, lg = r["common"], r["long"]
            L.append(f"| {r['label']} | {pct(c['total'])} | {pct(c['max_dd'])} | {pct(lg['total'])} | {pct(lg['max_dd'])} |")
        pos = sum(1 for r in rob if r["common"]["total"] > 0 and r["long"]["total"] > 0)
        L += ["", f"{pos} von {len(rob)} Varianten liegen in beiden Zeiträumen im Plus. "
              "Bei Ichimoku war „ohne festes Ziel“ in diesem Test am besten. Die Liga bleibt trotzdem bei der alten "
              "Regel, weil eine Auswahl nach dem Test die Vergangenheit schönrechnet."]
    L += ["", "## Grenzen dieses Tests", "",
          "- **Überlebende:** Getestet wurden nur Coins, die es heute noch auf Binance gibt. Tausende Meme-Coins, "
          "die auf null gefallen und verschwunden sind, fehlen. Meme-Ergebnisse sind dadurch eher zu gut.",
          "- **Viele Versuche:** Mehrere Strategien getestet heißt: Die beste sieht zum Teil durch Glück gut aus.",
          "- **Schlupf bei kleinen Coins:** Bei wenig gehandelten Meme-Coins ist der echte Schlupf oft größer als 0,1 %.",
          "- **Ausführung:** Entscheidungen fallen am Kerzenschluss, gekauft wird zur nächsten Eröffnung. "
          "Stopps werden am Schlusskurs geprüft, nicht in der Kerze.",
          "- **Vergangenheit ist keine Garantie.** Ein Markt kann sich anders verhalten als in diesen Jahren.", ""]
    open(os.path.join(ROOT, "RESULTS.md"), "w", encoding="utf-8").write("\n".join(L))
    print("RESULTS.md und results/*.svg geschrieben")


if __name__ == "__main__":
    main()
