"""Schreibt RESULTS.md und die Diagramme in results/ aus .cache/results.json (vorher: python backtest.py)."""
import json
import os
import time

from bot import charts

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH = {"trend": "hold_majors", "momentum": "hold_majors", "meme_trend": "hold_memes", "meme_hunter": "hold_memes",
         "daytrader": "hold_majors", "candles": "hold_majors", "ichimoku": "hold_majors",
         "momentum_safe": "hold_majors", "momentum_safe_majors": "hold_majors", "trend_4h": "hold_majors",
         "dip_buyer": "hold_majors",
         "day_breakout": "hold_majors", "fear_greed": "hold_btc", "gold_trend": "hold_gold", "mix": "hold_majors",
         "carry": "hold_btc", "three_markets": "hold_three", "pool": "hold_btc"}


def pct(x, d=0):
    if x is None:
        return "-"
    x = 0.0 if abs(x) < 0.5 * 10 ** (-2 - d) else x
    return f"{x * 100:{'+' if x else ''},.{d}f} %".replace(",", "X").replace(".", ",").replace("X", ".")


def num(x, d=2):
    return "-" if x is None else f"{x:.{d}f}".replace(".", ",")


def day(t):
    return time.strftime("%d.%m.%Y", time.gmtime(t / 1000))


def share(x):
    return f"{x * 100:.0f} %"


def money(x):
    return f"{x:,.0f}".replace(",", ".")


def cached(*name):
    path = os.path.join(ROOT, ".cache", *name)
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None


def round3():
    """Runde 3: Gold, Daytrading, Bots mit taeglichem Plus und Copy-Trading (Zahlen aus robustness.py und forschung/)."""
    mix, intraday, grid, copy = cached("robust3.json"), cached("gold_daytrading.json"), cached("rasterbot.json"), cached("copy", "ergebnis.json")
    carry = cached("zinsen.json")
    if not (mix and intraday and grid and copy and carry):
        return []
    years = sorted(carry[0]["by_year"])
    L = ["", "## Runde 3: Gold, Daytrading und Copy-Trading (29.12.2026)", "",
         "Die Frage war: Gibt es einen Bot, der verlässlich 1 bis 3 % am Tag bringt? **In diesen Tests nicht. "
         "Verlässlich ging nur mit wenigen Prozent im Jahr.** Die Rechnungen liegen im Ordner [forschung](forschung).", "",
         "### Der Zinsen-Agent: verlässlich, aber klein", "",
         "Er kauft Bitcoin und wettet mit einem Future gleich viel dagegen. Steigt oder fällt der Kurs, gleicht sich das aus. "
         "Übrig bleiben die Zinsen, die Käufer von Futures meistens zahlen (Funding). Genau nachgerechnet mit echten Kursen, "
         "allen Zahlungen und Kosten:", "",
         "| Variante | " + " | ".join(years) + " | größter Rückgang | Monate im Plus |", "|---|" + "---:|" * (len(years) + 2),
         *["| " + r["label"] + " | " + " | ".join(pct(r["by_year"][y], 1) for y in years) + f" | {pct(r['max_dd'], 1)} | {share(r['plus_months'])} |"
           for r in carry], "",
         f"- **Mit Bitcoin war jedes Jahr seit {years[0]} im Plus.** Mit vielen Coins klappt es schlechter: 2022 gab es ein Minusjahr, und an "
         "einzelnen Tagen hätte die Börse die Wette zwangsweise geschlossen.",
         f"- **Der Ertrag ist klein geworden:** zuletzt {pct(carry[0]['last12m'], 1)} in 12 Monaten. Ein "
         "[Bundesschatz](https://www.broker-test.at/news/bundesschatz-12-monate-so-hoch-verzinst-wie-noch-nie-seit-dem-start/) brachte Ende "
         "Dezember 2026 für 12 Monate 3,05 %.",
         "- **Nicht in der Rechnung:** Geht die Börse pleite, ist das Geld weg.",
         "- In den Tabellen oben ist seine Kurve etwas zu glatt (deshalb die hohe Sharpe-Zahl), weil die Liga die kleinen Abstände zwischen "
         "Future und Coin weglässt.", "",
         "### Gold dazumischen: ruhiger, aber nicht verlässlich", "",
         "Neu in der Liga sind auch der **Mix-Agent** (halb große Coins, halb Gold, beides nach der Trend-Regel), der "
         "**Gold-Trend-Agent** und „Nur Gold halten“ als Vergleich. Gold heißt hier PAXG, ein Coin, der den Preis einer "
         "Unze Gold abbildet. Kurse dafür gibt es erst seit Ende August 2020.", "",
         "| Variante | 2023 bis heute | größter Rückgang | letzte 12 Monate | seit April 2021 | größter Rückgang |",
         "|---|---:|---:|---:|---:|---:|"]
    for r in mix:
        c, lg = r["common"], r["long"]
        L.append(f"| {r['label']} | {pct(c['total'])} | {pct(c['max_dd'])} | {pct(c['last12m'])} | {pct(lg['total'])} | {pct(lg['max_dd'])} |")
    L += ["",
          "- **Der Mix schwankt viel weniger als Krypto allein,** weil sich Gold und Bitcoin meistens unabhängig voneinander "
          "bewegen. Garantiert ist das nicht: In den letzten 12 Monaten liefen beide öfter in dieselbe Richtung als früher.",
          "- **Verlässlich ist er trotzdem nicht:** 2022 verlor er 17 %, und auch die letzten 12 Monate waren leicht im Minus.",
          "- Halb und halb ist die einfachste Aufteilung. Der Agent wurde erst nach diesen Tests aufgenommen. Bei ihm zählt "
          "deshalb vor allem, wie er sich ab jetzt live schlägt.", "",
          "### Gold-Daytrading: neun bekannte Regeln", "",
          f"Gold in 15-Minuten-Kerzen, {day(intraday['start'])} bis {day(intraday['end'])}, Kauf und Leerverkauf, ohne Hebel. "
          f"Einfach nur halten brachte in dieser Zeit {pct(intraday['hold'])}.", "",
          "| Regel | Trades pro Jahr | Treffer | Kosten 0,01 % je Order | Kosten 0,05 % je Order |", "|---|---:|---:|---:|---:|"]
    for r in intraday["rules"]:
        L.append(f"| {r['name']} | {r['per_year']:.0f} | {share(r['hits'])} | {pct(r['0.0001']['total'])} | {pct(r['0.0005']['total'])} |")
    lost = sum(r["0.0005"]["total"] < 0 for r in intraday["rules"])
    top = [r for r in grid["one_year"] if r["plus_days"] >= 0.75]
    mean = lambda k: sum(r[k] for r in top) / len(top)
    days = sorted(r["crash_days"] for r in top)[len(top) // 2]
    quiet = [r for r in grid["since_2001"] if r["interest"] > 0]
    crashed = [r for r in quiet if r["crash"]]
    L += ["",
          f"- **Mit 0,05 % Kosten je Order verlieren {lost} von {len(intraday['rules'])} Regeln.** Je öfter gehandelt wird, desto schlimmer.",
          "- **Die +753 % der Bollinger-Umkehr sind ein Trugbild.** Sie entstehen, weil der Gold-Coin in kurzen Kerzen hin und her "
          "zittert. Am echten Gold-Future (Stundenkerzen seit August 2024) blieb +1 % übrig, halten brachte dort +48 %.",
          "- **„Nur über Nacht halten“** enthält keine Zinsen. Bei Gold auf Hebel (CFD) kosten Positionen über Nacht Geld.", "",
          "### Bots, die fast jeden Tag im Plus sind", "",
          "Solche Bots gibt es wirklich. Sie kaufen nach, wenn Gold fällt, und verkaufen erst, wenn alles zusammen im Plus ist. "
          "Dadurch sieht man fast nur Gewinne, bis ein größerer Rückgang kommt. Nachgebaut mit 36 Einstellungen, je 60 "
          "zufälligen Startzeitpunkten und einem Jahr Laufzeit:", "",
          "| | |", "|---|---:|",
          f"| Einstellungen mit mindestens 75 % Plus-Tagen | {len(top)} von {len(grid['one_year'])} |",
          f"| davon im ersten Jahr abgestürzt (Broker schließt zwangsweise) | {share(mean('crashed'))} |",
          f"| typische Zeit bis zum Absturz | {days:.0f} Tage |",
          f"| danach weniger als das Startgeld übrig | {share(mean('below_start'))} |",
          f"| danach weniger als die Hälfte übrig | {share(mean('lost_half'))} |", "",
          f"Auch die vier ruhigsten Einstellungen halten nicht: Mit dem Goldpreis seit 2001 und Start in jedem Jahr von 2001 bis "
          f"2020 stürzten {len(crashed)} von {len(quiet)} Konten irgendwann ab. {sum(r['end'] < 1 for r in quiet)} von {len(quiet)} "
          "hatten am Ende weniger als das Startgeld.", "",
          "### Copy-Trading: die Besten kopieren", "",
          "Auf der Börse Hyperliquid kann jeder jedes Konto sehen. Deshalb lässt sich ehrlich nachrechnen, was mit den besten "
          f"Händlern **danach** passiert. Zufalls-Stichprobe: {money(copy['accounts'])} Konten mit mindestens 1 Mio. $ Umsatz, nicht nach Erfolg "
          "ausgesucht. Jeden Monat (Juni 2025 bis November 2026) werden die besten 10 % ausgewählt und einen Monat lang "
          "kopiert, ohne Kopier-Kosten.", "",
          "| Auswahl | Gewinn davor | Monat danach | im Plus | mehr als halbiert | 1.000 $ nach 18 Monaten | Spanne |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for label, r in copy["studies"].items():
        name, eq = label.split("|")
        if eq == "1000":
            L.append(f"| {name.replace('Gleichmaessigste', 'Gleichmäßigste')} | {pct(r['before_median'])} | {pct(r['after_median'], 1)} | "
                     f"{share(r['after_plus'])} | {share(r['after_halved'])} | {money(r['copy_1000'])} $ | "
                     f"{money(r['low'])} bis {money(r['high'])} $ |")
    r = next(iter(copy["studies"].values()))
    L += [f"| Zum Vergleich: alle Konten | - | {pct(r['all_median'], 1)} | {share(r['all_plus'])} | {share(r['all_halved'])} | {money(r['crowd_1000'])} $ | - |", "",
          "„Gewinn davor“ und „Monat danach“ sind der mittlere Fall (Median). Die Spanne zeigt, wie viel am Zufall hängt: Zieht "
          "man die Konten neu, liegen 8 von 10 Ergebnissen in diesem Bereich.", "",
          "- **Gute Zahlen in der Vergangenheit sagen fast nichts über den nächsten Monat.** Im mittleren Fall kam nach dem Kopieren "
          "nichts mehr dazu, bei den Besten der letzten 30 Tage ging es sogar bergab.",
          "- **Die gleichmäßigsten Händler schneiden am besten ab, lassen sich aber schlecht kopieren.** Sie setzen im mittleren Fall das "
          f"{copy['turnover']['median']:.0f}-Fache ihres Kontos pro Monat um, jeder Vierte mehr als das {copy['turnover']['upper']:.0f}-Fache. "
          f"Schon Kosten von 0,05 % je Umsatz würden im Schnitt {share(copy['turnover']['mean_cost'])} im Monat auffressen.",
          "- **Copy-Pools auf derselben Börse:** Von 7.821 Pools mit Ergebnis sind nur 26 % insgesamt im Plus. Von den Händlern mit "
          "mindestens 1 Mio. $ Umsatz sind es 39 %."]
    return L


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
    r2path = os.path.join(ROOT, ".cache", "robust2.json")
    if os.path.exists(r2path):
        rob2 = json.load(open(r2path))
        L += ["", "## Runde 2: neue Agenten (20.12.2026)", "",
              "Sechs neue Agenten. Die Regeln wurden wieder vor dem Test festgelegt, die Ergebnisse stehen oben in "
              "den Tabellen.",
              "",
              "- **Momentum mit Bremse:** wie der Momentum-Agent, investiert aber nur, solange Bitcoin über seinem "
              "100-Tage-Schnitt liegt.",
              "- **Drei Agenten, die viel öfter handeln:** Trend-Agent schnell, Dip-Käufer und Tagesausbruch.",
              "- **Angst-und-Gier-Agent:** liest den Crypto Fear & Greed Index von alternative.me.",
              "",
              "**Was dabei herauskam:**",
              "",
              "- **Öfter handeln hat nichts gebracht.** Alle drei schnellen Agenten liegen mit normalen Kosten "
              "im Minus. Auch mit sehr günstigen Kosten (0,1 % pro Order) bleiben sie hinter dem langsamen "
              "Trend-Agenten.",
              "- **Die Stimmung half nicht.** Der Agent kaufte bei „extremer Angst“ oft zu früh, der Kurs fiel danach "
              "weiter. Bei „extremer Gier“ verkaufte er oft zu früh.",
              "- **Die Bremse macht Momentum deutlich besser.** Ob das Zufall ist, zeigt diese Tabelle mit anderen "
              "Einstellungen:",
              "",
              "| Variante | 2023 bis heute | größter Rückgang | letzte 12 Monate | seit 2018 | größter Rückgang |",
              "|---|---:|---:|---:|---:|---:|"]
        for r in rob2:
            c, lg = r["common"], r["long"]
            L.append(f"| {r['label']} | {pct(c['total'])} | {pct(c['max_dd'])} | {pct(c.get('last12m'))} | "
                     f"{pct(lg['total'])} | {pct(lg['max_dd'])} |")
        pos = sum(1 for r in rob2 if r["common"]["total"] > 0 and r["long"]["total"] > 0)
        L += ["", f"{pos} von {len(rob2)} Varianten liegen in beiden Zeiträumen im Plus.", "",
              "**Aber Vorsicht:**", "",
              "- **Der Gewinn hängt an wenigen Raketen.** Seit 2023 brachte ein einziger Trade (FLOKI, Februar "
              "bis April 2024, +559 %) mehr als den ganzen Netto-Gewinn. Dazu kamen PEPE, DOGE, PEOPLE und PENGU.",
              "- **Die Coin-Liste ist von heute.** Coins, die damals stiegen und dann verschwanden, fehlen im Test. "
              "Die riesigen Zahlen seit 2018 sind dadurch geschönt.",
              "- **Die Rückgänge sind dagegen echt:** zwischendurch 50 bis 75 % im Minus.",
              "- „Nur große Coins“ wurde erst nach dem Test als eigener Agent in die Liga aufgenommen. Bei ihm "
              "zählt deshalb vor allem, wie er sich ab jetzt live schlägt."]
    L += round3()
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
