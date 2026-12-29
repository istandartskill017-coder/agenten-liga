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
    L += round4()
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
