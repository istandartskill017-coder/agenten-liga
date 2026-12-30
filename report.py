"""Schreibt RESULTS.md und die Diagramme in results/ aus .cache/results.json (vorher: python backtest.py)."""
import calendar
import json
import os
import time

from bot import charts, data

ROOT = os.path.dirname(os.path.abspath(__file__))
BENCH = {"trend": "hold_majors", "momentum": "hold_majors", "meme_trend": "hold_memes", "meme_hunter": "hold_memes",
         "daytrader": "hold_majors", "candles": "hold_majors", "ichimoku": "hold_majors",
         "momentum_safe": "hold_majors", "momentum_safe_majors": "hold_majors", "trend_4h": "hold_majors",
         "dip_buyer": "hold_majors",
         "day_breakout": "hold_majors", "fear_greed": "hold_btc", "gold_trend": "hold_gold", "mix": "hold_majors",
         "carry": "hold_btc", "three_markets": "hold_three", "pool": "hold_btc", "maximum_kraken": "maximum"}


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


def champion(rows):
    """Die Regel des Quartals-Siegers der Trading-WM, einem Programm gegeben (forschung/divergenz.py)."""
    span = lambda v: pct(v[0]) if pct(v[0]) == pct(v[-1]) else f"{pct(v[0]).replace(' %', '')} bis {pct(v[-1])}"
    L = ["### Die Regel des Quartals-Siegers als Bot", "",
         "David Trullas Vila handelt selbst. [Ein Bericht über seinen Vortrag](https://www.binance.com/en/square/post/382028636347244) beschreibt seine "
         "Regel so: Macht der Kurs ein neues Hoch, der Schwung-Anzeiger MACD aber keines mehr, dann läuft die Bewegung aus, und der Kurs holt oft zwei "
         "Drittel davon zurück. Bei neuen Tiefs umgekehrt. Nachgebaut mit je vier Einstellungen, ohne Hebel:", "",
         "| Markt | Kerzen | Trades pro Jahr | Treffer | Kosten 0,01 % je Order | Kosten 0,05 % je Order |", "|---|---|---:|---:|---:|---:|"]
    for market, minutes in dict.fromkeys((r["market"], r["minutes"]) for r in rows):
        g = [r for r in rows if (r["market"], r["minutes"]) == (market, minutes)]
        ends = {c: sorted(r[c]["total"] for r in g) for c in ("0.0001", "0.0005")}
        L.append(f"| {market} ({num(g[0]['years'], 1)} Jahre) | {minutes if minutes < 60 else minutes // 60} {'Minuten' if minutes < 60 else 'Stunden' if minutes > 60 else 'Stunde'} | "
                 f"{sum(r['trades'] / r['years'] for r in g) / len(g):.0f} | {share(sum(r['hits'] for r in g) / len(g))} | {span(ends['0.0001'])} | {span(ends['0.0005'])} |")
    lost = {c: sum(r[c]["total"] < 0 for r in rows) for c in ("0.0000", "0.0001")}
    return L + ["",
                f"- **{lost['0.0001']} von {len(rows)} Einstellungen verlieren,** obwohl 0,01 % sehr billig ist. Auch ganz ohne Kosten wären {lost['0.0000']} im Minus.",
                "- **Die Regel allein ist also nicht das Geheimnis.** Er sucht sich selbst aus, welche Trades er nimmt. Das kann ich nicht nachbauen, und von "
                "außen sieht man nicht, wie viel davon Können ist und wie viel Risiko.", ""]


def round4():
    """Runde 4: Was ist das Maximum? (Zahlen aus forschung/maximum.py und forschung/divergenz.py)"""
    m, div = cached("max", "ergebnis.json"), cached("max", "divergenz.json")
    if not (m and div):
        return []
    T, P = m["traders"], m["pools"]
    y5, y6, both = T["years"]["2025"], T["years"]["2026"], T["both"]
    wm = "https://www.worldcupchampionships.com/world-cup-trading-championship-standings"
    L = ["", "## Runde 4: Was ist das Maximum? (29.12.2026)", "",
         "Die Frage war: Was ist beim Traden oder Kopieren höchstens möglich, egal womit und egal was es kostet? **Kurz: Über Jahrzehnte sind rund "
         "39 % im Jahr das beste belegte Ergebnis, also etwa 0,13 % pro Börsentag.** Es gibt Leute, die in kurzer Zeit und mit kleinen Konten viel "
         f"mehr geschafft haben. 1 % am Tag, zwei Jahre lang, schaffte in einer Stichprobe {'eines' if T['any']['daily2'] == 1 else T['any']['daily2']} von "
         f"{T['any']['n2']} echten Konten.", "",
         "### Die besten belegten Ergebnisse", "",
         "| Zeitraum | Wer | Ergebnis | Was man dazu wissen muss |", "|---|---|---:|---|",
         "| Jahrzehnte | [Medallion-Fonds](https://en.wikipedia.org/wiki/Renaissance_Technologies) | 39 % im Jahr (vor Gebühren 66 %) | "
         "seit 1993 für Fremde geschlossen |",
         "| 13 Jahre, kopierbar | [Jeppe Kirk Bonde auf eToro](https://www.etoro.com/people/jeppekirkbonde/stats) | 24,5 % im Jahr | "
         "seit 2018 nur 15,5 %, der Nasdaq-100 brachte in dieser Zeit 17,6 % |",
         "| ein Jahr, Rekord | [Larry Williams, Trading-WM 1987](https://www.worldcupchampionships.com/) | +11.376 % | "
         "[zwischendurch von 2 Mio. auf 700.000 $ gefallen](https://ungeracademy.com/blog/larry-williams-10000-to-1-million-trading) |",
         f"| ein Jahr, 2026 | [Patrick Pomer, Trading-WM]({wm}) | +463 % | Platz 1, Stand 28.12.2026 |",
         f"| ein Quartal | [David Trullas Vila, Trading-WM]({wm}) | +2.223 % | sieben Quartale in Folge mindestens +291 %, im Jahresbewerb 2026 "
         "„nur“ +433 % |", "",
         "Eine bessere belegte Serie über Jahrzehnte als die vom Medallion-Fonds habe ich nicht gefunden. Die riesigen Zahlen der Trading-WM sind echt, "
         "aber anders zu lesen:", "",
         "- **Es zählt nur das beste Konto.** Laut [Vertrag für 2027]"
         "(https://robbinstrading.com/wp-content/uploads/2026/12/2027_WCC_Futures_Entry_Agreement.pdf) darf man mehrere eröffnen. Die Ergebnisse der "
         "anderen Teilnehmer [veröffentlicht der Veranstalter nicht](https://kagels-trading.com/blog/world-cup-trading-championship/).",
         "- **Die Quartale kann man nicht hintereinander rechnen.** Sonst wären bei Trullas Vila aus 2.500 $ in sieben Quartalen rund 17 Milliarden $ "
         "geworden. In Wirklichkeit beginnt jedes Quartal neu, oft mit einem kleinen Konto ([ab 2.500 $](https://www.worldcupchampionships.com/events)).", "",
         "### Wer schafft 1 % am Tag?", "",
         f"1 % an jedem Börsentag sind auch ohne Zinseszins +250 % im Jahr. Zufalls-Stichprobe von {money(T['sample'])} echten Konten der Börse "
         "Hyperliquid, Gewinn im Verhältnis zum eingezahlten Geld:", "",
         "| | 2025 | 2026 | beide Jahre |", "|---|---:|---:|---:|",
         f"| Konten mit genug Daten | {y5['n']} | {y6['n']} | {both['n']} |",
         f"| **1 % am Tag oder mehr** | **{y5['daily']}** | **{y6['daily']}** | **{both['daily']}** |",
         f"| mehr als 39 % im Jahr | {y5['medallion']} | {y6['medallion']} | {both['medallion']} |",
         f"| im Plus | {y5['n'] - y5['lost']} | {y6['n'] - y6['lost']} | {both['plus']} |",
         f"| mehr als halbiert | {y5['halved']} | {y6['halved']} | - |",
         f"| mittleres Ergebnis | {pct(y5['median'])} | {pct(y6['median'])} | - |", "",
         f"Strenger geprüft, mit jedem möglichen Startmonat seit 2023 und ohne die Gratis-Coins, die die Börse 2024 verschenkt hat: "
         f"{T['any']['daily']} von {money(T['any']['n'])} Konten hatten irgendwann zwölf solche Monate. **Zwei solche Jahre hintereinander schaffte "
         f"{'genau ein Konto' if T['any']['daily2'] == 1 else str(T['any']['daily2']) + ' Konten'} von {T['any']['n2']}.**", ""]
    L += champion(div)
    three, ndx = m["three"], m["nasdaq"]
    top = three["best"][1]
    L += ["### Hebel: Ab wann mehr Risiko weniger Geld bringt", "",
          "Mit Hebel handelt man mit geliehenem Geld. Links der Drei-Märkte-Agent (siehe unten) seit 2022, rechts der Nasdaq-100 seit 1986, beide mit "
          "Zinsen auf das geliehene Geld:", "",
          "| Hebel | Drei Märkte pro Jahr | größter Rückgang | aus 1.000 werden | Nasdaq pro Jahr | größter Rückgang |", "|---|---:|---:|---:|---:|---:|"]
    for (size, _, r), (_, n, _) in zip(three["rows"], ndx["rows"]):
        L.append(f"| {num(size, 1) if size % 1 else size}-fach | {pct(r['year'])} | {pct(r['low'], 1 if r['low'] < -0.99 else 0)} | {money(r['end'])} | "
                 + ("alles weg | alles weg |" if n["year"] <= -1 else f"{pct(n['year'], 1)} | {'fast alles weg' if n['low'] < -0.995 else pct(n['low'])} |"))
    L += ["",
          f"- **Beim Drei-Märkte-Agenten lag das Maximum bei {num(top['size'], 0)}-fachem Hebel: {pct(top['year'])} im Jahr, aber zwischendurch waren "
          f"{share(-top['low'])} weg.** Welcher Hebel der beste war, weiß man erst hinterher. Wer mehr nimmt, bekommt weniger.",
          "- Mit 10-fachem Hebel blieb fast nichts übrig, obwohl derselbe Bot ohne Hebel gut verdient hat.", "",
          "### Die Trend-Regel hilft bei Gold und Nasdaq nicht", "",
          "| Seit Juni 2001 | nur halten, pro Jahr | größter Rückgang | mit Trend-Regel, pro Jahr | größter Rückgang |", "|---|---:|---:|---:|---:|"]
    for r in m["rule"]:
        h, u = r["hold"], r["rule"]
        L.append(f"| {r['label']} | {pct(h['year'], 1)} | {pct(h['low'])} | {pct(u['year'], 1)} | {pct(u['low'])} |")
    L += ["",
          "Deshalb hält der neue Agent Gold und Nasdaq einfach. Für den Gold-Trend-Agenten und die Gold-Hälfte vom Mix-Agenten heißt das: "
          "Über 25 Jahre hätte ihre Regel geschadet. Sie bleiben in der Liga, damit man es live sieht.", "",
          "### Kopier-Töpfe: das Geld einem Profi geben", "",
          f"Auf Hyperliquid kann man in fremde Töpfe einzahlen. Ausgewertet sind {money(P['loaded'])} von 3.233 Töpfen, in denen mehr als 1.000 $ bewegt "
          "wurden (die 40 größten, der Rest zufällig gezogen, auch geschlossene). Der Test: immer "
          "die besten 10 % nehmen, eine Zeit lang drinbleiben, dann neu auswählen (ab Juli 2024, mindestens 10.000 $ im Topf).", "",
          "| Auswahl | drinbleiben | mittleres Ergebnis | im Plus | mehr als halbiert | aus 1.000 $ werden |", "|---|---:|---:|---:|---:|---:|"]
    for r in P["pick"]:
        L.append(f"| Beste der letzten {r['look']} Tage | {r['hold']} Tage | {pct(r['median'])} | {share(r['plus'])} | {share(r['halved'])} | {money(r['end'])} $ |")
    hlp, steady = P["big"][0], len(P["always"])
    L += ["",
          "- **Die besten Töpfe von gestern sind nicht die besten von morgen.** Oft haben sie einfach das meiste Risiko genommen.",
          f"- **Die Ausnahme ist HLP,** der Topf der Börse selbst ({hlp['tvl'] / 1e6:.0f} Mio. $): "
          + ", ".join(f"{y} {pct(x)}" for y, x in sorted(hlp["by_year"].items())) + f". Von {P['old']} Töpfen, die Anfang 2024 schon mindestens "
          f"10.000 $ hatten, {'war nur er' if steady == 1 else f'waren nur {steady}'} seither jedes Jahr im Plus.",
          "- **Er wird aber schwächer,** und sicher ist er nicht. Im März 2025 stand er durch einen Trick anderer Händler kurz mit "
          "[rund 13 Mio. $ im Minus](https://hotfix.coindesk.com/markets/2025/03/26/hyperliquid-delists-jellyjelly-after-vault-squeezed-in-usd13m-tussle), "
          "im November 2025 kostete ihn so ein Trick [fast 5 Mio. $](https://cointelegraph.com/news/hyperliquid-hlp-popcat-attack-3m-wipeout). "
          "Hyperliquid hat [keine EU-Zulassung](https://cryptoticker.io/en/hyperliquid-germany-mica-licence/), es hilft also niemand, wenn etwas schiefgeht. "
          "Das Geld ist nach jeder Einzahlung [4 Tage gesperrt](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/protocol-vaults).", "",
          "### Neu in der Liga (Spielgeld)", "",
          "- **Drei-Märkte-Agent:** ein Drittel große Coins mit der Regel „Momentum mit Bremse“, ein Drittel Gold, ein Drittel Nasdaq-100. Er hat im "
          "Rückblick das beste Verhältnis von Ertrag zu Risiko von allen Agenten, die auf steigende Kurse setzen: seit 2022 "
          f"{pct(three['rows'][0][2]['year'])} im Jahr, größter Rückgang {pct(three['rows'][0][2]['low'])}.",
          "- **Kopier-Topf (HLP):** rechnet mit, was eine Einzahlung in diesen Topf bringt. In den Tabellen oben ist seine Kurve zu glatt (deshalb die "
          "hohe Sharpe-Zahl), weil es für die Vergangenheit nur etwa alle 12 Tage einen Messpunkt gibt.",
          "- **Drei Märkte halten:** zum Vergleich je ein Drittel Bitcoin, Gold und Nasdaq ohne Regel.", "",
          "Ist der Drei-Märkte-Agent nur Glück? Dieselbe Rechnung mit anderen Einstellungen, ganz unten zum Vergleich einfaches Halten:", "",
          "| Variante | seit April 2021 pro Jahr | größter Rückgang | seit 2022 pro Jahr | größter Rückgang | letzte 12 Monate |", "|---|---:|---:|---:|---:|---:|"]
    for r in m["variants"]:
        a, b = r["long"], r["short"]
        L.append(f"| {r['label']} | {pct(a['year'])} | {pct(a['low'])} | {pct(b['year'])} | {pct(b['low'])} | {pct(r['last']['end'] / 1000 - 1)} |")
    simple = next(r for r in m["variants"] if r["label"].startswith("nur Gold und Nasdaq"))["short"]
    L += ["",
          "- Alle Varianten mit Regel für Krypto waren im Plus, es hängt also nicht an einer einzelnen Zahl. Mit 200 Tagen wäre es besser gelaufen. "
          "Der Agent bleibt trotzdem bei 100, weil eine Auswahl nach dem Test die Vergangenheit schönrechnet.",
          f"- **Der Vorsprung ist klein:** Nur Gold und Nasdaq halten brachte seit 2022 auch {pct(simple['year'])} im Jahr, ganz ohne Bot.",
          "- **Vorsicht:** Dass Gold und Nasdaq nur gehalten werden, habe ich nach dem Test entschieden, und die Coin-Liste ist von heute. Beides macht "
          "die Vergangenheit schöner. In den letzten 12 Monaten war der Agent leicht im Minus. Es zählt, wie er sich ab jetzt schlägt."]
    return L


def schneller():
    """Zwei Versuche, den Maximum-Bot zu schlagen (forschung/schneller.py)."""
    x = cached("maxbot", "schneller.json")
    if not x:
        return []
    names = {"liga": "**Maximum-Bot wie in der Liga**, ohne Hebel", "ruhig": "Ruhezone: alle Coins nach Note, umgeschichtet wird nur bei deutlicher Änderung",
             "schnell": "alle 4 Stunden handeln statt einmal am Tag, mit Ruhezone", "alle": "alle drei zusammen"}
    lo, hi = (f([x[k]["unbekannt"]["sharpe"] for k in names]) for f in (min, max))
    L = ["### Geht es noch besser? Schneller handeln, ruhiger umschichten", "",
         "Zwei Wege sahen in den bekannten Jahren viel besser aus. Hier ohne Hebel und mit 0,15 % Kosten je Order:", "",
         "| Bauweise | 2021 bis 2024, pro Jahr | größter Rückgang | Sharpe | **ab 2025, pro Jahr** | größter Rückgang | Sharpe |", "|---|---:|---:|---:|---:|---:|---:|"]
    for k, name in names.items():
        a, b = x[k]["bekannt"], x[k]["unbekannt"]
        L.append(f"| {name} | {pct(a['year'])} | {pct(a['low'])} | {num(a['sharpe'], 1)} | {pct(b['year'])} | {pct(b['low'])} | {num(b['sharpe'], 1)} |")
    return L + ["", f"- **In den Prüfungsjahren blieb davon nichts übrig.** Alle Wege enden bei fast derselben Sharpe-Zahl ({num(lo, 1)} bis {num(hi, 1)}). Der Bot bleibt deshalb, wie er ist.",
                "- **Ein Fehler unterwegs:** Zuerst sah der schnelle Takt mehr als doppelt so gut aus (+67 statt +28 % im Jahr von 2022 bis 2024). Er kannte die Zinsen eines Tages schon am Morgen. "
                "So leicht entsteht eine Traumzahl.", ""]


def neue_daten():
    """Offene Wetten, Top-Trader und Spot-Handel als zweite Stimme (forschung/neue_daten.py)."""
    x = cached("maxbot", "neue_daten.json")
    if not x:
        return []
    cell = lambda r: f"{pct(r['year'])} (Sharpe {num(r['sharpe'], 1)})"
    L = ["### Helfen neue Datenquellen? Offene Wetten, Top-Trader, Handel mit echten Coins", "",
         "Binance veröffentlicht jeden Tag, wie viele Wetten auf jeden Coin offen sind und ob die größten Trader auf steigende oder fallende Kurse setzen. "
         "Dazu kommt der Handel mit echten Coins statt mit Futures. Beide Quellen bekamen eine eigene Abstimmung und durften halb so laut mitreden, wieder ohne Hebel:", "",
         "| | allein, Juli 2022 bis 2024 | mit dem Bot, Juli 2022 bis 2024 | **mit dem Bot, ab 2025** |", "|---|---:|---:|---:|",
         f"| **Maximum-Bot wie in der Liga**, ohne Hebel | | {cell(x['bisher']['entwurf'])} | {cell(x['bisher']['pruefung'])} |",
         f"| dazu offene Wetten und Top-Trader | {cell(x['wetten']['allein'])} | {cell(x['wetten']['entwurf'])} | {cell(x['wetten']['pruefung'])} |",
         f"| dazu Handel mit echten Coins | {cell(x['spot']['allein'])} | {cell(x['spot']['entwurf'])} | nicht mehr geprüft |", ""]
    return L + ["- **Auch das macht den Bot nicht besser.** Die offenen Wetten sahen in den bekannten Jahren gut aus, ab 2025 schadeten sie. Vorher stand fest: Eingebaut wird nur, "
                "was Ertrag und Sharpe verbessert. Der Handel mit echten Coins half schon vorher nicht.",
                "- **Warum?** Coins, auf die plötzlich viel mehr gewettet wird, fallen danach meistens. Ein paar wenige steigen aber so stark, dass vom Gewinn nichts übrig bleibt.",
                "- **Nicht geprüft:** Handel in Sekunden, Orderbücher, Nachrichten und soziale Medien.", ""]


def round5():
    """Der Maximum-Bot: Zahlen aus forschung/maxbot_test.py, die Suche davor ist im Text beschrieben."""
    m, s = cached("maxbot", "rueckblick.json"), cached("maxbot", "strategien.json")
    if not m or not s:
        return []
    chase = next(r for r in s["regeln"] if (r["nach"], r["monate"], r["anzahl"]) == ("Ertrag", 12, 1))
    F, stamp = m["fassungen"], time.strftime("%d.%m.%Y", time.gmtime(m["end_ms"] / 1000))
    top, solo, one = F["Maximum-Bot"], F["3-fach"], F["ohne Hebel"]
    new, old = top["unbekannt"], top["bekannt"]
    names = {"ohne Hebel": "ohne Hebel", "3-fach": "3-facher Einsatz", "Maximum-Bot": "**Maximum-Bot** (3-facher Einsatz + Drei-Märkte-Agent)"}
    L = ["", "## Runde 5: Der Maximum-Bot (29.12.2026)", "",
         "Die Aufgabe war: alles zusammenknüpfen, bis es wirklich nicht mehr weitergeht, egal mit welchem Markt. "
         f"**Kurz: In den zwei Jahren, die der Bot vorher nicht kannte (2025 und 2026), hätte er {pct(new['year'])} im Jahr gemacht, im Schnitt "
         f"{pct(new['day'], 2)} am Tag. Zwischendurch waren {share(-new['low'])} weg. Das ist mit alten Kursen gerechnet, echtes Geld hat damit noch niemand verdient.**", "",
         "### Was nicht funktioniert: die beste Strategie von gestern nehmen", "",
         f"- Ausprobiert wurden **{money(s['alle'])} Strategien** auf allen Krypto-Futures von Binance, auch auf Coins, die es nicht mehr gibt (Juli 2020 bis Ende 2024). "
         f"Nach Kosten waren nur {share(s['plus'])} davon im Plus.",
         f"- Die beste sieht im Nachhinein traumhaft aus: {pct(s['beste'])} im Jahr. Wer aber jeden Monat die Strategie mit dem höchsten Gewinn der letzten zwölf Monate nimmt, "
         f"macht in {num(s['jahre'], 1)} Jahren aus 1.000 $ nur mehr **{money(chase['end'])} $**.",
         f"- Von {len(s['regeln'])} solchen Auswahl-Regeln brachte die beste {pct(max(r['year'] for r in s['regeln']))} im Jahr, die mittlere {pct(sorted(r['year'] for r in s['regeln'])[len(s['regeln']) // 2])}, "
         f"alle mit mindestens {share(-max(r['low'] for r in s['regeln']))} Rückgang zwischendurch.", "",
         "### Was funktioniert: alle gemeinsam abstimmen lassen", "",
         f"- Für jeden Coin gibt es jeden Tag 100 Kennzahlen, zum Beispiel Trend, Schwankung, Umsatz, Zinsen und wie viele gerade kaufen. Daraus entstehen "
         f"{money(m['mini'] * m['modelle'])} zufällig gemischte Mini-Strategien.",
         "- Jede hat eine Stimme. Wie viel sie zählt, lernt der Bot jeden Monat neu, und zwar nur aus der Vergangenheit.",
         "- Jeden Tag kauft er die 15 Coins mit der besten Note und wettet bei den 15 schlechtesten auf fallende Kurse, mit gleich viel Geld. Ob der ganze Markt steigt oder fällt, ist damit fast egal.", "",
         "Die Einstellungen wurden nur mit den Jahren bis 2024 gewählt. 2025 und 2026 wurden erst geöffnet, als sie feststanden:", "",
         "| Fassung | 2021 bis 2024, pro Jahr | größter Rückgang | **2025 und 2026, pro Jahr** | größter Rückgang |", "|---|---:|---:|---:|---:|"]
    for k, f in F.items():
        a, b = f["bekannt"], f["unbekannt"]
        L.append(f"| {names[k]} | {pct(a['year'])} | {pct(a['low'])} | {pct(b['year'])} | {pct(b['low'])} |")
    L += ["", "Zwei Dinge kamen erst danach dazu. Gehandelt wird einen Tag später, weil die Cloud die Kurse erst am nächsten Vormittag bekommt. Das macht das Ergebnis schlechter. "
          "Und der Drei-Märkte-Agent stammt aus Runde 4, bei ihm kannte ich 2025 und 2026 schon. **Die sauberste Zahl ist deshalb die mittlere Zeile: "
          f"{pct(solo['unbekannt']['year'])} im Jahr.**"]
    years = sorted(top["alles"]["years"])
    L += ["", "| Jahr für Jahr | " + " | ".join(years) + " |", "|---|" + "---:|" * len(years)]
    for k, f in F.items():
        L.append(f"| {names[k]} | " + " | ".join(pct(f["alles"]["years"][y]) for y in years) + " |")
    L += ["", "![Maximum-Bot](results/chart_maxbot.svg)", "",
          "Und so fühlt sich das an, Maximum-Bot in den Jahren 2025 und 2026:", "",
          "| | am Tag | im Monat |", "|---|---:|---:|",
          f"| im Schnitt | {pct(new['day'], 2)} | {pct((1 + new['year']) ** (1 / 12) - 1)} |",
          f"| in der Mitte | {pct(new['mid_day'], 2)} | {pct(new['mid_month'])} |",
          f"| im Plus | {share(new['plus_days'])} der Tage | {share(new['plus_months'])} der Monate |",
          f"| schlechtester | {pct(new['worst_day'])} | {pct(new['worst_month'])} |", "",
          "### Noch mehr Einsatz?", "",
          "| Einsatz | 2021 bis 2024, pro Jahr | größter Rückgang | 2025 und 2026, pro Jahr | größter Rückgang |", "|---|---:|---:|---:|---:|"]
    cell = lambda r: "**pleite** | alles weg" if r["pleite"] else f"{pct(r['year'])} | {pct(r['low'])}"
    for h, a, b in m["hebel"]:
        L.append(f"| {h}-fach | {cell(a)} | {cell(b)} |")
    last = max(h for h, a, b in m["hebel"] if not a["pleite"] and not b["pleite"])
    L += ["", f"**Hier ist das Ende:** {last}-fach hätte gerade noch überlebt, mit {pct(next(b for h, a, b in m['hebel'] if h == last)['low'])} zwischendurch. "
          f"Ab {last + 1}-fach war das Konto in mindestens einem der beiden Zeiträume leer. Der Bot nimmt deshalb 3-fach.", "",
          "### Woran könnte es liegen, dass es zu gut aussieht?", "",
          "Dieselbe Rechnung ohne Hebel, jedes Mal mit einer anderen Erschwernis:", "",
          "| Prüfung | 2021 bis 2024, pro Jahr | 2025 und 2026, pro Jahr | größter Rückgang |", "|---|---:|---:|---:|"]
    for n, a, b in m["proben"]:
        L.append(f"| {n} | {pct(a['year'])} | {pct(b['year'])} | {pct(b['low'])} |")
    P = {n: (a, b) for n, a, b in m["proben"]}
    kauf, brems = (next(b for n, (a, b) in P.items() if n.startswith(x)) for x in ("nur kaufen, keine", "nur kaufen, solange"))
    fest, zufall = P["ab 2025 nie mehr dazugelernt"][1], P["Coins zufällig ausgewählt"][1]
    L += ["",
          f"- **Zufall ist es nicht:** Mit zufällig gewählten Coins bleibt nur Verlust übrig ({pct(zufall['year'])} im Jahr).",
          "- **Kein Blick in die Zukunft:** Schneidet man die Daten an einem Tag ab und rechnet alles neu, kommt dieselbe Entscheidung heraus.",
          "- **Es liegt nicht an der Börse:** Bybit führt nur rund die Hälfte dieser Coins. Für sie kommt mit den Kursen von dort dasselbe heraus wie mit denen von Binance.",
          f"- **Der Gewinn kommt aus den Wetten auf fallende Kurse.** Wer nur kaufen darf, hätte 2025 und 2026 {pct(kauf['year'])} im Jahr gemacht, mit einer Bitcoin-Bremse {pct(brems['year'])}.",
          f"- **Er muss ständig weiterlernen:** Hätte er nach 2024 nicht mehr dazugelernt, wären es 2025 noch {pct(fest['years']['2025'])} gewesen und 2026 nur mehr {pct(fest['years']['2026'])}.",
          "- **Mehr war nicht drin:** Mit 15 statt 4 Modellen, anderen Haltedauern oder schnellerem Vergessen kam fast dasselbe heraus.",
          "- **Die Kosten sind eher zu hoch gerechnet:** Am 29.12.2026 lag die halbe Spanne zwischen Kauf- und Verkaufskurs auf Binance bei 0,01 % (größte Coins) bis 0,04 % (kleinste). "
          "Mit 0,05 % Gebühr kostet eine kleine Order also rund 0,08 %. Gerechnet wird mit 0,15 %.", ""]
    L += schneller() + neue_daten()
    L += ["### Was dagegen spricht", "",
          "- **Es ist ein Rückblick.** Echte Ergebnisse sind fast immer schlechter als gerechnete. Der Beweis fängt erst jetzt an, in der Liga.",
          f"- **Der Weg ist brutal.** Wer am falschen Tag einsteigt, sieht zuerst {pct(new['low'])}.",
          "- **In der EU geht das nur mit weniger Coins** und deutlich schwächer, siehe Runde 6.",
          f"- **Es funktioniert nur mit kleinen Beträgen.** Er hält rund {m['depot']['coins']:.0f} Coins gleichzeitig, viele davon werden wenig gehandelt.", "",
          "### So läuft er in der Liga (Spielgeld)", "",
          "Jeden Vormittag veröffentlicht Binance die Kurse vom Vortag. Damit rechnet er ab und legt fest, was zum nächsten Tagesschluss gekauft und verkauft wird. "
          "Der Plan steht dann schon öffentlich im Repo, bevor der Kurs feststeht. So lässt sich nichts schönrechnen. Je Order sind 0,05 % Gebühr und 0,10 % Schlupf eingerechnet, "
          "dazu die Zinsen der Futures (im laufenden Monat geschätzt, weil Binance sie erst danach veröffentlicht).", "",
          f"Gerechnet bis {stamp}. Nachrechnen: `python -m maxbot.daten`, dann `python forschung/maxbot_test.py`, `python forschung/strategien.py`, `python forschung/schneller.py` und `python forschung/neue_daten.py`."]
    return L


def round6():
    """Der Maximum-Bot auf einer Boerse, die es in der EU gibt: Zahlen aus forschung/kraken_test.py."""
    k = cached("maxbot", "kraken.json")
    if not k:
        return []
    cell = lambda r: "**pleite** | alles weg" if r["pleite"] else f"{pct(r['year'])} | {pct(r['low'])}"
    voll = k["stufen"][-1][2]
    L = ["", "## Runde 6: Dasselbe auf einer Börse in der EU (29.12.2026)", "",
         "In Runde 5 stand hier zuerst, in der EU gehe das kaum. **Das war falsch.** Kraken bietet Privatkunden in Österreich "
         "[solche Futures mit bis zu 10-fachem Einsatz an](https://www.kraken.com/de-at/features/futures), derzeit "
         "[knapp 200 Stück](https://support.kraken.com/articles/perpetual-contract-specifications-for-clients-in-the-eea). "
         f"Davon sind {list(k['topf'].values())[-1]} unter den 200 Coins, aus denen der Maximum-Bot auswählt.", "",
         "Nachgerechnet ist alles mit den Kursen, Zinsen und Handelstagen von Kraken, auch für die vielen Coins, die dort wieder gelöscht wurden. Weil die Auswahl kleiner ist, nimmt der Bot "
         "je Seite 8 statt 15 Coins. Das wurde nur mit den Jahren bis 2024 entschieden:", "",
         "| Einsatz | Juli 2022 bis 2024, pro Jahr | größter Rückgang | **2025 und 2026, pro Jahr** | größter Rückgang | nur 2025 | nur 2026 |", "|---|---:|---:|---:|---:|---:|---:|"]
    for (_, a, b), name in zip(k["stufen"], ("ein Drittel", "zwei Drittel", "voll, wie in der Liga")):
        L.append(f"| {name} | {cell(a)} | {cell(b)} | {pct(b['years']['2025'])} | {pct(b['years']['2026'])} |")
    L += ["", f"**2026 blieb viel weniger übrig als mit allen Coins von Binance.** Mit vollem Einsatz waren 2025 und 2026 {share(voll['plus_days'])} der Tage im Plus, am schlechtesten Tag waren {share(-voll['worst_day'])} weg.", "",
          "| Prüfung mit vollem Einsatz | Juli 2022 bis 2024, pro Jahr | größter Rückgang | 2025 und 2026, pro Jahr | größter Rückgang |", "|---|---:|---:|---:|---:|"]
    L += [f"| {n} | {cell(a)} | {cell(b)} |" for n, a, b in k["proben"][1:]]
    return L + ["", "- **Die Kosten sind eher zu hoch gerechnet:** Laut Orderbuch vom 29.12.2026 kostet eine Order samt Gebühr rund 0,10 %, gerechnet wird mit 0,15 %.",
                "- **Der Einsatz könnte sinken.** Die Aufsicht ESMA stuft solche Futures [wahrscheinlich als CFDs ein]"
                "(https://cms.law/en/int/regulatory-news/esma-statement-on-identifying-derivatives-within-the-scope-of-the-national-product-intervention-measures-on-cfds). "
                "Dann wäre bei Krypto für Private nur noch 2-facher Einsatz erlaubt, und der Bot käme auf rund 40 % des vollen Einsatzes.",
                "- **Live-Vergleich:** Seit 30.12.2026 spielt diese Fassung als „Maximum-Bot auf Kraken“ in der Liga mit, mit Spielgeld und den echten Kursen und Zinsen von Kraken. "
                "Bei Kraken wird hier nur gelesen, nicht gehandelt."] + kraken_fragen() + kraken_mehr() + ["", "Nachrechnen: `python forschung/kraken_test.py`, `python forschung/kraken_fragen.py`, `python forschung/kraken_mehr.py` und `python forschung/kraken_geduld.py`."]


def kraken_fragen():
    """Bessere Boerse? Wie viel Geld? Wie oft im Minus? (Zahlen aus forschung/kraken_fragen.py)"""
    x = cached("maxbot", "fragen.json")
    if not x:
        return []
    L = ["", "### Gibt es eine bessere Börse?", "",
         f"Derselbe Bot, jedes Mal nur mit den Coins, die eine Börse am {day(calendar.timegm(time.strptime(x['ende'], '%Y-%m-%d')) * 1000)} anbietet, überall mit den Kursen von Binance. "
         "Die Listen sind von heute, für früher ist das Ergebnis deshalb geschönt. Es zählt der Vergleich.", "",
         f"| Börse | Coins von {x['topf']} | halbe Spanne | 2025 und 2026 mit gleichen Kosten, pro Jahr | mit den Kosten dort | größter Rückgang |", "|---|---:|---:|---:|---:|---:|"]
    for b, r in x["boersen"].items():
        a, c = r.get("gleiche Kosten"), r.get("Kosten dort")
        L.append(f"| {b} | {r['coins']} | {num(100 * r['spanne'], 2) + ' %' if r['spanne'] else 'nicht gemessen'} | " + (f"{pct(a['year'])} | {pct(c['year']) if c else '-'} | {pct(a['low'])} |" if a else "zu wenige Coins | - | - |"))
    L += ["", "[Binance selbst bedient seit Sommer 2026 keine Kunden in der EU mehr](https://cryptobriefing.com/binance-stops-eu-services-mica-licence/).", "",
          "### Wie viel Geld braucht er?", "",
          "Mit den Mindestmengen von Kraken, Änderungen unter 5 $ fallen aus. Start am 1. Jänner, Ergebnis am Jahresende:", "",
          "| Start mit | " + " | ".join(f"{j}, {n}" for j in (2025, 2026) for n in ("ein Drittel", "voll")) + " |", "|---:|" + "---:|" * 4]
    for e in x["betrag"]["1"]:
        L.append(f"| {money(int(e))} € | " + " | ".join(f"{money(x['betrag'][s][e][j][0])} €" for j in (0, 1) for s in ("1", "3")) + " |")
    L += ["", "### Wie oft wäre man im Minus gewesen?", "", "Jeder Tag seit Juli 2022 einmal als erster Tag. In Klammern das schlechteste Ergebnis:", "",
          "| | " + " | ".join("nach " + k.replace("Monate", "Monaten") for k in x["start"]["Liga"]) + " |", "|---|" + "---:|" * 4]
    for n, r in x["start"].items():
        L.append(f"| {n} | " + " | ".join(f"{share(v[0])} ({pct(v[2])})" for v in r.values()) + " |")
    return L + ["", "Das sind viereinhalb Jahre, die sich stark überschneiden, also nur wenige unabhängige Versuche."]


def kraken_mehr():
    """Mehr Coins, mehr Einsatz, billigere Orders? (Zahlen aus forschung/kraken_mehr.py)"""
    x = cached("maxbot", "mehr.json")
    if not x:
        return []
    kopf = "| {} | Juli 2022 bis 2024, pro Jahr | größter Rückgang | {}2025 | 2026 | größter Rückgang |"
    zeile = lambda n, a, b, extra="": f"| {n} | " + ("**pleite** | alles weg | " if a["pleite"] else f"{pct(a['year'])} | {pct(a['low'])} | ") + extra + (
        "**pleite** | - | alles weg |" if b["pleite"] else f"{pct(b['years']['2025'])} | {pct(b['years']['2026'])} | {pct(b['low'])} |")
    L = ["", "### Geht auf Kraken noch mehr? (30.12.2026)", "",
         "Entschieden wird wieder nur mit den Jahren bis 2024, nach dem Sharpe (Gewinn im Verhältnis zum Auf und Ab). 2025 und 2026 zeigen, ob es hält.", "",
         "**Mehr Coins zur Auswahl oder eine andere Aufteilung: nein.** Die heutige Fassung ist die beste, mit mehr Coins waren 2025 und 2026 deutlich schlechter:", "",
         kopf.format("Auswahl", "Sharpe bis 2024 | "), "|---|---:|---:|---:|---:|---:|---:|"]
    bester = max(x["auswahl"], key=lambda r: r[3]["sharpe"])
    for r in x["auswahl"]:
        if r[0] == 200 or r[2] == 8:
            n = f"{r[1]} Coins (aus den {r[0]} größten), {r[2]} je Seite"
            L.append(zeile(f"**{n}, wie jetzt**" if r is bester and r[:3:2] == [200, 8] else n, r[3], r[4], num(r[3]["sharpe"]) + " | "))
    L += ["", "**Mehr Einsatz: auf dem Papier ja, aber der Preis ist hoch.** 2026 kam kaum mehr heraus, zwischendurch war viel mehr weg:", "", kopf.format("Wetten", ""), "|---|---:|---:|---:|---:|---:|"]
    L += [zeile(f"{3 * r[0]:.0f}-fach" + (", wie jetzt" if r[0] == 1 else ""), r[1], r[2]) for r in x["einsatz"] if r[0] >= 1]
    L += ["", "**Billigere Orders: Das wäre der einzige Hebel ohne mehr Risiko:**", "", kopf.format("Kosten je Order", ""), "|---|---:|---:|---:|---:|---:|"]
    L += [zeile(f"{num(100 * r[0])} %" + (", so wird gerechnet" if r[0] == 0.0015 else ""), r[1], r[2]) for r in x["kosten"]]
    g = cached("maxbot", "geduld.json")
    if g:
        w = g["werte"]
        teil = lambda z: (sum(r[1] for r in z) / len(z), sum(r[2] + r[3] for r in z) / len(z) / 2)
        (sofort, geduldig), halb = teil(w), [a - b for a, b in map(teil, (w[:len(w) // 2], w[len(w) // 2:]))]
        L += ["", f"Der Versuch dazu: sich {g['minuten']} Minuten lang zum besseren Preis anstellen, statt sofort zuzuschlagen. Zugesehen bei {len({r[0] for r in w})} Coins mit den echten Kursen "
              f"und Geschäften in der Nacht auf den {g['zeit'][8:10]}.{g['zeit'][5:7]}.{g['zeit'][:4]}, bestellt wurde nichts. Sofort kostet eine Order samt Gebühr {num(100 * sofort)} %, mit Geduld {num(100 * geduldig)} %. "
              f"Im ersten Durchgang waren es {num(100 * halb[0])} % weniger, im zweiten {num(-100 * halb[1])} % mehr. **Zu wenig und zu unsicher, deshalb handelt der Bot weiter sofort.**"]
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

    m = cached("maxbot", "rueckblick.json")
    if m:
        start = calendar.timegm((2025, 1, 1, 0, 0, 0)) * 1000       # nur die Jahre, die der Bot vorher nicht kannte

        def rebased(curve):
            part = [(t, v) for t, v in curve if start - 86_400_000 <= t <= m["end_ms"]]      # Startwert: Schluss am 31.12.2024
            return [(t, 1000 * v / part[0][1]) for t, v in part]
        btc = rebased([(x[0], x[4]) for x in data.load_cache(os.path.join(ROOT, ".cache"), "1d", "BTC")])
        svg = charts.small_multiples([{"name": n, "curve": rebased(m["kurven"][k]), "bench": btc, "bench_name": "Bitcoin"}
                                      for k, n in (("ohne Hebel", "Maximum-Bot ohne Hebel"), ("Maximum-Bot", "Maximum-Bot (3-fach + Drei-Märkte-Agent)"))],
                                     f"Die zwei Prüfungsjahre: 2025 bis {day(m['end_ms'])}", "Wert (Start 1.000 USDT) gegen Bitcoin, logarithmische Skala")
        open(os.path.join(ROOT, "results", "chart_maxbot.svg"), "w", encoding="utf-8").write(svg)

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
                 f"{pct(s['win_rate']).replace('+', '') if s['win_rate'] is not None else '-'} | "
                 + ("schon abgezogen |" if A[k]["universe"] == "maxbot" else f"{s['fees']:.0f} USDT |"))
    if m:
        L += ["", f"Der Maximum-Bot rechnet anders als die übrigen: 0,05 % Gebühr und 0,10 % Schlupf je Order auf den vollen Einsatz, und seine Einstellungen wurden mit den Jahren bis 2024 "
              "gewählt. Nur 2025 und 2026 sind bei ihm echte Prüfungsjahre (siehe Runde 5). Die riesige Summe seit 2023 ist nur Rechnung: Mit viel Geld bewegt man bei "
              "kleinen Coins selbst den Kurs, dann wird das Ergebnis schlechter."]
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
    L += round4()
    L += round5()
    L += round6()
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
