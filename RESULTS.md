# Backtest der Agenten-Liga (Vergangenheit)

Daten: Binance, öffentliche Kurse, 01.01.2023 bis 28.12.2026. Jeder Agent startet mit 1.000 USDT Spielgeld. Pro Order kosten Gebühr 0,15 % und Schlupf 0,10 %. Die Regeln wurden vorher festgelegt und nicht auf diese Daten optimiert.

Sortiert nach Sharpe-Zahl (Ertrag im Verhältnis zur Schwankung; über 1 ist gut, unter 0,5 ist schwach).

## Gleicher Zeitraum für alle

| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe | letzte 12 Monate | abgeschl. Trades | Treffer | Gebühren |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Zinsen-Agent** | +19 % | +4 % | 0 % | 13,79 | +2 % | - | - | 1 USDT |
| **Kopier-Topf (HLP)** | +240 % | +40 % | -6 % | 7,14 | +10 % | - | - | 1 USDT |
| **Maximum-Bot** | +17.000 % | +263 % | -50 % | 2,48 | +305 % | - | - | schon abgezogen |
| **Maximum-Bot ohne Hebel** | +347 % | +46 % | -21 % | 2,03 | +71 % | - | - | schon abgezogen |
| **Maximum-Bot auf Kraken** | +7.053 % | +192 % | -46 % | 2,02 | +58 % | - | - | schon abgezogen |
| **Drei-Märkte-Agent** | +180 % | +29 % | -16 % | 1,39 | -4 % | 142 | 41 % | 95 USDT |
| **Drei Märkte halten** | +175 % | +29 % | -29 % | 1,28 | -19 % | - | - | 9 USDT |
| **Mix-Agent (Krypto + Gold)** | +105 % | +20 % | -16 % | 1,16 | -4 % | 385 | 14 % | 179 USDT |
| **Nur Gold halten** | +96 % | +18 % | -36 % | 0,92 | -21 % | - | - | 1 USDT |
| **Ichimoku (alter Bot)** | +94 % | +18 % | -25 % | 0,92 | -2 % | 210 | 40 % | 123 USDT |
| **Trend-Agent** | +126 % | +23 % | -31 % | 0,87 | -3 % | 366 | 14 % | 199 USDT |
| **Momentum mit Bremse, nur große Coins** | +222 % | +34 % | -51 % | 0,86 | -2 % | 142 | 41 % | 302 USDT |
| **Gold-Trend-Agent** | +63 % | +13 % | -23 % | 0,84 | -7 % | 19 | 11 % | 145 USDT |
| **Nur Bitcoin halten** | +194 % | +31 % | -65 % | 0,81 | -44 % | - | - | 1 USDT |
| **Momentum mit Bremse** | +275 % | +39 % | -59 % | 0,80 | -46 % | 167 | 36 % | 725 USDT |
| **Große Coins halten** | +120 % | +22 % | -73 % | 0,63 | -49 % | - | - | 17 USDT |
| **Momentum-Agent** | +107 % | +20 % | -85 % | 0,61 | -79 % | 202 | 34 % | 1027 USDT |
| **Meme-Trend-Agent** | +55 % | +12 % | -61 % | 0,46 | -33 % | 715 | 15 % | 309 USDT |
| **Meme-Jäger** | -60 % | -21 % | -93 % | 0,19 | -58 % | 145 | 31 % | 380 USDT |
| **Meme-Coins halten** | -73 % | -28 % | -94 % | 0,10 | -61 % | - | - | 19 USDT |
| **Angst-und-Gier-Agent** | -13 % | -3 % | -55 % | 0,04 | -30 % | 3 | 67 % | 14 USDT |
| **Trend-Agent schnell** | -21 % | -6 % | -55 % | -0,07 | -34 % | 1998 | 8 % | 768 USDT |
| **Tagesausbruch** | -64 % | -23 % | -68 % | -0,94 | -21 % | 1580 | 42 % | 786 USDT |
| **Kerzen-Agent** | -79 % | -33 % | -83 % | -1,22 | -49 % | 1203 | 38 % | 695 USDT |
| **Daytrader** | -94 % | -50 % | -94 % | -1,25 | -62 % | 2394 | 35 % | 751 USDT |
| **Dip-Käufer** | -78 % | -31 % | -80 % | -1,73 | -33 % | 1018 | 50 % | 595 USDT |

Der Maximum-Bot rechnet anders als die übrigen: 0,05 % Gebühr und 0,10 % Schlupf je Order auf den vollen Einsatz, und seine Einstellungen wurden mit den Jahren bis 2024 gewählt. Nur 2025 und 2026 sind bei ihm echte Prüfungsjahre (siehe Runde 5). Die riesige Summe seit 2023 ist nur Rechnung: Mit viel Geld bewegt man bei kleinen Coins selbst den Kurs, dann wird das Ergebnis schlechter.

![Backtest](results/chart_common.svg)

## Jahr für Jahr

| Agent | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|
| Zinsen-Agent | +5 % | +8 % | +3 % | +2 % |
| Kopier-Topf (HLP) | +68 % | +57 % | +17 % | +10 % |
| Maximum-Bot | +108 % | +309 % | +398 % | +303 % |
| Maximum-Bot ohne Hebel | +9 % | +50 % | +62 % | +69 % |
| Maximum-Bot auf Kraken | +50 % | +284 % | +702 % | +55 % |
| Drei-Märkte-Agent | +62 % | +32 % | +34 % | -2 % |
| Drei Märkte halten | +67 % | +58 % | +25 % | -17 % |
| Mix-Agent (Krypto + Gold) | +31 % | +33 % | +19 % | -1 % |
| Nur Gold halten | +11 % | +30 % | +65 % | -17 % |
| Ichimoku (alter Bot) | +51 % | +37 % | -4 % | -2 % |
| Trend-Agent | +61 % | +53 % | -6 % | -3 % |
| Momentum mit Bremse, nur große Coins | +130 % | +25 % | +14 % | -2 % |
| Gold-Trend-Agent | +3 % | +12 % | +44 % | -2 % |
| Nur Bitcoin halten | +153 % | +121 % | -6 % | -44 % |
| Momentum mit Bremse | +107 % | +253 % | -4 % | -46 % |
| Große Coins halten | +196 % | +94 % | -26 % | -48 % |
| Momentum-Agent | +145 % | +274 % | -2 % | -77 % |
| Meme-Trend-Agent | +6 % | +204 % | -29 % | -32 % |
| Meme-Jäger | -40 % | +455 % | -73 % | -56 % |
| Meme-Coins halten | +8 % | +167 % | -78 % | -58 % |
| Angst-und-Gier-Agent | 0 % | +28 % | -4 % | -30 % |
| Trend-Agent schnell | +37 % | +12 % | -22 % | -34 % |
| Tagesausbruch | -18 % | -8 % | -41 % | -20 % |
| Kerzen-Agent | -9 % | -28 % | -40 % | -47 % |
| Daytrader | -56 % | -24 % | -53 % | -61 % |
| Dip-Käufer | -22 % | -34 % | -35 % | -33 % |

## Gebühren-Test

Gleicher Zeitraum, nur die Kosten pro Order (Gebühr + Schlupf) verändert.

| Agent | günstig (0,1 %) | normal (0,25 %) | teuer (0,5 %) |
|---|---:|---:|---:|
| Zinsen-Agent | +19 % | +19 % | +19 % |
| Kopier-Topf (HLP) | +240 % | +240 % | +239 % |
| Maximum-Bot | +30.646 % | +5.306 % | +197 % |
| Maximum-Bot ohne Hebel | +445 % | +205 % | +16 % |
| Maximum-Bot auf Kraken | +12.748 % | +2.114 % | +18 % |
| Drei-Märkte-Agent | +195 % | +180 % | +158 % |
| Drei Märkte halten | +176 % | +175 % | +173 % |
| Mix-Agent (Krypto + Gold) | +129 % | +105 % | +71 % |
| Nur Gold halten | +96 % | +96 % | +95 % |
| Ichimoku (alter Bot) | +109 % | +94 % | +72 % |
| Trend-Agent | +152 % | +126 % | +89 % |
| Momentum mit Bremse, nur große Coins | +271 % | +222 % | +155 % |
| Gold-Trend-Agent | +83 % | +63 % | +35 % |
| Nur Bitcoin halten | +194 % | +194 % | +193 % |
| Momentum mit Bremse | +343 % | +275 % | +185 % |
| Große Coins halten | +121 % | +120 % | +120 % |
| Momentum-Agent | +163 % | +107 % | +48 % |
| Meme-Trend-Agent | +85 % | +55 % | +17 % |
| Meme-Jäger | -51 % | -60 % | -72 % |
| Meme-Coins halten | -73 % | -73 % | -74 % |
| Angst-und-Gier-Agent | -12 % | -13 % | -14 % |
| Trend-Agent schnell | +52 % | -21 % | -73 % |
| Tagesausbruch | +16 % | -64 % | -95 % |
| Kerzen-Agent | -41 % | -79 % | -96 % |
| Daytrader | -52 % | -94 % | -98 % |
| Dip-Käufer | -38 % | -78 % | -96 % |

## Lange Sicht seit 2018 (nur Tages-Agenten)

| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe |
|---|---:|---:|---:|---:|
| Ichimoku (alter Bot) | +1.095 % | +32 % | -29 % | 1,46 |
| Trend-Agent | +1.351 % | +35 % | -42 % | 1,15 |
| Momentum mit Bremse, nur große Coins | +85.706 % | +112 % | -54 % | 1,61 |
| Nur Bitcoin halten | +264 % | +15 % | -81 % | 0,55 |
| Momentum mit Bremse | +100.255 % | +116 % | -62 % | 1,42 |
| Große Coins halten | +1.679 % | +38 % | -85 % | 0,81 |
| Momentum-Agent | +12.862 % | +72 % | -86 % | 1,06 |
| Meme-Trend-Agent | +1.704 % | +47 % | -61 % | 0,88 |
| Meme-Jäger | +64 % | +7 % | -93 % | 0,47 |
| Meme-Coins halten | +1.685 % | +47 % | -96 % | 0,74 |
| Angst-und-Gier-Agent | -28 % | -4 % | -78 % | 0,20 |

![Lange Sicht](results/chart_long.svg)

## Robustheit: andere Einstellungen

Wenn nur genau eine Einstellung gut ist, war es Glück. Hier dieselben Regeln mit anderen Zahlen (nur große Coins, gleiche Kosten). Die Liga benutzt die markierte Zeile, ausgewählt **vor** dem Test.

| Variante | 2023 bis heute | größter Rückgang | seit 2018 | größter Rückgang |
|---|---:|---:|---:|---:|
| Trend 10/20/50/100, Ziel-Schwankung 0.4 | +98 % | -26 % | +788 % | -31 % |
| Trend 10/20/50/100, Ziel-Schwankung 0.6 | +126 % | -36 % | +1.630 % | -42 % |
| Trend 10/20/50/100, Ziel-Schwankung 0.8 | +133 % | -41 % | +2.751 % | -48 % |
| Trend 20/50/100/200, Ziel-Schwankung 0.4 | +98 % | -23 % | +673 % | -33 % |
| Trend 20/50/100/200, Ziel-Schwankung 0.6 (Liga) | +127 % | -31 % | +1.360 % | -42 % |
| Trend 20/50/100/200, Ziel-Schwankung 0.8 | +141 % | -36 % | +2.184 % | -49 % |
| Trend 50/100/150/200, Ziel-Schwankung 0.4 | +100 % | -22 % | +611 % | -34 % |
| Trend 50/100/150/200, Ziel-Schwankung 0.6 | +120 % | -30 % | +1.097 % | -46 % |
| Trend 50/100/150/200, Ziel-Schwankung 0.8 | +137 % | -35 % | +1.742 % | -51 % |
| Ichimoku 9/26/52, Stopp 1.5x ATR, Ziel 4.5x ATR | +148 % | -32 % | +1.451 % | -36 % |
| Ichimoku 9/26/52, Stopp 2x ATR, Ziel 6x ATR (Liga) | +94 % | -25 % | +1.095 % | -29 % |
| Ichimoku 9/26/52, Stopp 3x ATR, Ziel 9x ATR | +84 % | -18 % | +641 % | -20 % |
| Ichimoku 9/26/52, Stopp 2x ATR, ohne festes Ziel | +207 % | -25 % | +3.023 % | -31 % |
| Ichimoku 20/60/120, Stopp 1.5x ATR, Ziel 4.5x ATR | +87 % | -30 % | +811 % | -37 % |
| Ichimoku 20/60/120, Stopp 2x ATR, Ziel 6x ATR | +92 % | -26 % | +521 % | -28 % |
| Ichimoku 20/60/120, Stopp 3x ATR, Ziel 9x ATR | +69 % | -19 % | +409 % | -19 % |
| Ichimoku 20/60/120, Stopp 2x ATR, ohne festes Ziel | +138 % | -26 % | +2.253 % | -43 % |

17 von 17 Varianten liegen in beiden Zeiträumen im Plus. Bei Ichimoku war „ohne festes Ziel“ in diesem Test am besten. Die Liga bleibt trotzdem bei der alten Regel, weil eine Auswahl nach dem Test die Vergangenheit schönrechnet.

## Runde 2: neue Agenten (20.12.2026)

Sechs neue Agenten. Die Regeln wurden wieder vor dem Test festgelegt, die Ergebnisse stehen oben in den Tabellen.

- **Momentum mit Bremse:** wie der Momentum-Agent, investiert aber nur, solange Bitcoin über seinem 100-Tage-Schnitt liegt.
- **Drei Agenten, die viel öfter handeln:** Trend-Agent schnell, Dip-Käufer und Tagesausbruch.
- **Angst-und-Gier-Agent:** liest den Crypto Fear & Greed Index von alternative.me.

**Was dabei herauskam:**

- **Öfter handeln hat nichts gebracht.** Alle drei schnellen Agenten liegen mit normalen Kosten im Minus. Auch mit sehr günstigen Kosten (0,1 % pro Order) bleiben sie hinter dem langsamen Trend-Agenten.
- **Die Stimmung half nicht.** Der Agent kaufte bei „extremer Angst“ oft zu früh, der Kurs fiel danach weiter. Bei „extremer Gier“ verkaufte er oft zu früh.
- **Die Bremse macht Momentum deutlich besser.** Ob das Zufall ist, zeigt diese Tabelle mit anderen Einstellungen:

| Variante | 2023 bis heute | größter Rückgang | letzte 12 Monate | seit 2018 | größter Rückgang |
|---|---:|---:|---:|---:|---:|
| Bremse 100 Tage, Top 3, 21 Tage (Liga) | +275 % | -59 % | -46 % | +100.255 % | -62 % |
| Bremse 50 Tage, Top 3, 21 Tage | +287 % | -74 % | -66 % | +60.430 % | -74 % |
| Bremse 200 Tage, Top 3, 21 Tage | +340 % | -62 % | -30 % | +37.865 % | -62 % |
| Bremse 100 Tage, Top 2, 21 Tage | +1.317 % | -55 % | -47 % | +387.438 % | -71 % |
| Bremse 100 Tage, Top 5, 21 Tage | +164 % | -59 % | -30 % | +80.146 % | -59 % |
| Bremse 100 Tage, Top 3, 14 Tage | +295 % | -60 % | -32 % | +125.483 % | -60 % |
| Bremse 100 Tage, Top 3, 28 Tage | +215 % | -65 % | -37 % | +113.355 % | -65 % |
| Nur große Coins, ohne Meme-Coins | +222 % | -51 % | -2 % | +85.706 % | -54 % |

8 von 8 Varianten liegen in beiden Zeiträumen im Plus.

**Aber Vorsicht:**

- **Der Gewinn hängt an wenigen Raketen.** Seit 2023 brachte ein einziger Trade (FLOKI, Februar bis April 2024, +559 %) mehr als den ganzen Netto-Gewinn. Dazu kamen PEPE, DOGE, PEOPLE und PENGU.
- **Die Coin-Liste ist von heute.** Coins, die damals stiegen und dann verschwanden, fehlen im Test. Die riesigen Zahlen seit 2018 sind dadurch geschönt.
- **Die Rückgänge sind dagegen echt:** zwischendurch 50 bis 75 % im Minus.
- „Nur große Coins“ wurde erst nach dem Test als eigener Agent in die Liga aufgenommen. Bei ihm zählt deshalb vor allem, wie er sich ab jetzt live schlägt.

## Runde 3: Gold, Daytrading und Copy-Trading (29.12.2026)

Die Frage war: Gibt es einen Bot, der verlässlich 1 bis 3 % am Tag bringt? **In diesen Tests nicht. Verlässlich ging nur mit wenigen Prozent im Jahr.** Die Rechnungen liegen im Ordner [forschung](forschung).

### Der Zinsen-Agent: verlässlich, aber klein

Er kauft Bitcoin und wettet mit einem Future gleich viel dagegen. Steigt oder fällt der Kurs, gleicht sich das aus. Übrig bleiben die Zinsen, die Käufer von Futures meistens zahlen (Funding). Genau nachgerechnet mit echten Kursen, allen Zahlungen und Kosten:

| Variante | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | größter Rückgang | Monate im Plus |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Bitcoin, immer dabei (Liga) | +22,3 % | +2,3 % | +5,4 % | +8,0 % | +3,2 % | +2,0 % | -0,4 % | 92 % |
| Bitcoin, nur bei positiven Zinsen der letzten 30 Tage | +21,8 % | +1,8 % | +5,4 % | +7,6 % | +3,2 % | +1,7 % | -0,8 % | 89 % |
| Bitcoin und Ethereum, immer dabei | +25,1 % | +1,1 % | +5,5 % | +8,4 % | +3,1 % | +1,6 % | -0,6 % | 92 % |
| Alle 8 großen Coins, immer dabei | +24,4 % | -5,3 % | +3,0 % | +6,9 % | +1,2 % | +0,9 % | -6,0 % | 74 % |
| Alle 8 großen Coins, nur bei positiven Zinsen | +24,5 % | +0,1 % | +3,6 % | +7,2 % | +1,2 % | +0,2 % | -0,7 % | 74 % |

- **Mit Bitcoin war jedes Jahr seit 2021 im Plus.** Mit vielen Coins klappt es schlechter: 2022 gab es ein Minusjahr, und an einzelnen Tagen hätte die Börse die Wette zwangsweise geschlossen.
- **Der Ertrag ist klein geworden:** zuletzt +2,0 % in 12 Monaten. Ein [Bundesschatz](https://www.broker-test.at/news/bundesschatz-12-monate-so-hoch-verzinst-wie-noch-nie-seit-dem-start/) brachte Ende Dezember 2026 für 12 Monate 3,05 %.
- **Nicht in der Rechnung:** Geht die Börse pleite, ist das Geld weg.
- In den Tabellen oben ist seine Kurve etwas zu glatt (deshalb die hohe Sharpe-Zahl), weil die Liga die kleinen Abstände zwischen Future und Coin weglässt.

### Gold dazumischen: ruhiger, aber nicht verlässlich

Neu in der Liga sind auch der **Mix-Agent** (halb große Coins, halb Gold, beides nach der Trend-Regel), der **Gold-Trend-Agent** und „Nur Gold halten“ als Vergleich. Gold heißt hier PAXG, ein Coin, der den Preis einer Unze Gold abbildet. Kurse dafür gibt es erst seit Ende August 2020.

| Variante | 2023 bis heute | größter Rückgang | letzte 12 Monate | seit April 2021 | größter Rückgang |
|---|---:|---:|---:|---:|---:|
| Krypto-Trend allein | +126 % | -31 % | -3 % | +171 % | -42 % |
| Gold-Trend allein | +63 % | -23 % | -7 % | +44 % | -23 % |
| Mix, halb Gold (Liga) | +105 % | -16 % | -4 % | +115 % | -25 % |
| Mix, 25 % Gold | +118 % | -21 % | -3 % | +146 % | -34 % |
| Mix, 75 % Gold | +86 % | -19 % | -5 % | +79 % | -19 % |
| Mix, halb Gold, Durchschnitte 10/20/50/100 | +90 % | -20 % | -7 % | +100 % | -25 % |
| Mix, halb Gold, Durchschnitte 50/100/150/200 | +115 % | -15 % | -4 % | +115 % | -27 % |

- **Der Mix schwankt viel weniger als Krypto allein,** weil sich Gold und Bitcoin meistens unabhängig voneinander bewegen. Garantiert ist das nicht: In den letzten 12 Monaten liefen beide öfter in dieselbe Richtung als früher.
- **Verlässlich ist er trotzdem nicht:** 2022 verlor er 17 %, und auch die letzten 12 Monate waren leicht im Minus.
- Halb und halb ist die einfachste Aufteilung. Der Agent wurde erst nach diesen Tests aufgenommen. Bei ihm zählt deshalb vor allem, wie er sich ab jetzt live schlägt.

### Gold-Daytrading: neun bekannte Regeln

Gold in 15-Minuten-Kerzen, 28.08.2020 bis 29.12.2026, Kauf und Leerverkauf, ohne Hebel. Einfach nur halten brachte in dieser Zeit +81 %.

| Regel | Trades pro Jahr | Treffer | Kosten 0,01 % je Order | Kosten 0,05 % je Order |
|---|---:|---:|---:|---:|
| Londoner Ausbruch (Spanne 0 bis 7 Uhr) | 157 | 53 % | +4 % | -53 % |
| New Yorker Ausbruch (Spanne 13:30 bis 14:30 Uhr) | 194 | 45 % | -36 % | -76 % |
| Durchschnitte 9/21 kreuzen sich, Ziel 2:1 | 804 | 25 % | -99 % | -100 % |
| RSI-Umkehr bei 30/70, Ziel 1:1 | 493 | 50 % | -50 % | -96 % |
| Bollinger-Umkehr, Ziel 1:1 | 1689 | 56 % | +753 % | -100 % |
| Scalping: Ausbruch, 0,2 % Stopp und 0,2 % Ziel | 3695 | 41 % | -100 % | -100 % |
| Tagesrichtung ab 14:30 Uhr mitgehen | 253 | 46 % | -39 % | -83 % |
| Nur tagsüber halten (7 bis 20 Uhr) | 261 | 49 % | -54 % | -88 % |
| Nur über Nacht halten (20 bis 7 Uhr) | 261 | 51 % | +74 % | -54 % |

- **Mit 0,05 % Kosten je Order verlieren 9 von 9 Regeln.** Je öfter gehandelt wird, desto schlimmer.
- **Die +753 % der Bollinger-Umkehr sind ein Trugbild.** Sie entstehen, weil der Gold-Coin in kurzen Kerzen hin und her zittert. Am echten Gold-Future (Stundenkerzen seit August 2024) blieb +1 % übrig, halten brachte dort +48 %.
- **„Nur über Nacht halten“** enthält keine Zinsen. Bei Gold auf Hebel (CFD) kosten Positionen über Nacht Geld.

### Bots, die fast jeden Tag im Plus sind

Solche Bots gibt es wirklich. Sie kaufen nach, wenn Gold fällt, und verkaufen erst, wenn alles zusammen im Plus ist. Dadurch sieht man fast nur Gewinne, bis ein größerer Rückgang kommt. Nachgebaut mit 36 Einstellungen, je 60 zufälligen Startzeitpunkten und einem Jahr Laufzeit:

| | |
|---|---:|
| Einstellungen mit mindestens 75 % Plus-Tagen | 7 von 36 |
| davon im ersten Jahr abgestürzt (Broker schließt zwangsweise) | 99 % |
| typische Zeit bis zum Absturz | 26 Tage |
| danach weniger als das Startgeld übrig | 79 % |
| danach weniger als die Hälfte übrig | 59 % |

Auch die vier ruhigsten Einstellungen halten nicht: Mit dem Goldpreis seit 2001 und Start in jedem Jahr von 2001 bis 2020 stürzten 71 von 80 Konten irgendwann ab. 68 von 80 hatten am Ende weniger als das Startgeld.

### Copy-Trading: die Besten kopieren

Auf der Börse Hyperliquid kann jeder jedes Konto sehen. Deshalb lässt sich ehrlich nachrechnen, was mit den besten Händlern **danach** passiert. Zufalls-Stichprobe: 1.600 Konten mit mindestens 1 Mio. $ Umsatz, nicht nach Erfolg ausgesucht. Jeden Monat (Juni 2025 bis November 2026) werden die besten 10 % ausgewählt und einen Monat lang kopiert, ohne Kopier-Kosten.

| Auswahl | Gewinn davor | Monat danach | im Plus | mehr als halbiert | 1.000 $ nach 18 Monaten | Spanne |
|---|---:|---:|---:|---:|---:|---:|
| Beste 10 % der letzten 30 Tage | +74 % | -8,2 % | 41 % | 26 % | 172 $ | 103 bis 280 $ |
| Beste 10 % der letzten 90 Tage | +144 % | 0,0 % | 48 % | 16 % | 513 $ | 322 bis 959 $ |
| Gleichmäßigste 10 % der letzten 180 Tage | +136 % | 0,0 % | 50 % | 6 % | 1.316 $ | 869 bis 2.182 $ |
| Zum Vergleich: alle Konten | - | -0,4 % | 46 % | 14 % | 384 $ | - |

„Gewinn davor“ und „Monat danach“ sind der mittlere Fall (Median). Die Spanne zeigt, wie viel am Zufall hängt: Zieht man die Konten neu, liegen 8 von 10 Ergebnissen in diesem Bereich.

- **Gute Zahlen in der Vergangenheit sagen fast nichts über den nächsten Monat.** Im mittleren Fall kam nach dem Kopieren nichts mehr dazu, bei den Besten der letzten 30 Tage ging es sogar bergab.
- **Die gleichmäßigsten Händler schneiden am besten ab, lassen sich aber schlecht kopieren.** Sie setzen im mittleren Fall das 18-Fache ihres Kontos pro Monat um, jeder Vierte mehr als das 189-Fache. Schon Kosten von 0,05 % je Umsatz würden im Schnitt 9 % im Monat auffressen.
- **Copy-Pools auf derselben Börse:** Von 7.821 Pools mit Ergebnis sind nur 26 % insgesamt im Plus. Von den Händlern mit mindestens 1 Mio. $ Umsatz sind es 39 %.

## Runde 4: Was ist das Maximum? (29.12.2026)

Die Frage war: Was ist beim Traden oder Kopieren höchstens möglich, egal womit und egal was es kostet? **Kurz: Über Jahrzehnte sind rund 39 % im Jahr das beste belegte Ergebnis, also etwa 0,13 % pro Börsentag.** Es gibt Leute, die in kurzer Zeit und mit kleinen Konten viel mehr geschafft haben. 1 % am Tag, zwei Jahre lang, schaffte in einer Stichprobe eines von 415 echten Konten.

### Die besten belegten Ergebnisse

| Zeitraum | Wer | Ergebnis | Was man dazu wissen muss |
|---|---|---:|---|
| Jahrzehnte | [Medallion-Fonds](https://en.wikipedia.org/wiki/Renaissance_Technologies) | 39 % im Jahr (vor Gebühren 66 %) | seit 1993 für Fremde geschlossen |
| 13 Jahre, kopierbar | [Jeppe Kirk Bonde auf eToro](https://www.etoro.com/people/jeppekirkbonde/stats) | 24,5 % im Jahr | seit 2018 nur 15,5 %, der Nasdaq-100 brachte in dieser Zeit 17,6 % |
| ein Jahr, Rekord | [Larry Williams, Trading-WM 1987](https://www.worldcupchampionships.com/) | +11.376 % | [zwischendurch von 2 Mio. auf 700.000 $ gefallen](https://ungeracademy.com/blog/larry-williams-10000-to-1-million-trading) |
| ein Jahr, 2026 | [Patrick Pomer, Trading-WM](https://www.worldcupchampionships.com/world-cup-trading-championship-standings) | +463 % | Platz 1, Stand 28.12.2026 |
| ein Quartal | [David Trullas Vila, Trading-WM](https://www.worldcupchampionships.com/world-cup-trading-championship-standings) | +2.223 % | sieben Quartale in Folge mindestens +291 %, im Jahresbewerb 2026 „nur“ +433 % |

Eine bessere belegte Serie über Jahrzehnte als die vom Medallion-Fonds habe ich nicht gefunden. Die riesigen Zahlen der Trading-WM sind echt, aber anders zu lesen:

- **Es zählt nur das beste Konto.** Laut [Vertrag für 2027](https://robbinstrading.com/wp-content/uploads/2026/12/2027_WCC_Futures_Entry_Agreement.pdf) darf man mehrere eröffnen. Die Ergebnisse der anderen Teilnehmer [veröffentlicht der Veranstalter nicht](https://kagels-trading.com/blog/world-cup-trading-championship/).
- **Die Quartale kann man nicht hintereinander rechnen.** Sonst wären bei Trullas Vila aus 2.500 $ in sieben Quartalen rund 17 Milliarden $ geworden. In Wirklichkeit beginnt jedes Quartal neu, oft mit einem kleinen Konto ([ab 2.500 $](https://www.worldcupchampionships.com/events)).

### Wer schafft 1 % am Tag?

1 % an jedem Börsentag sind auch ohne Zinseszins +250 % im Jahr. Zufalls-Stichprobe von 1.600 echten Konten der Börse Hyperliquid, Gewinn im Verhältnis zum eingezahlten Geld:

| | 2025 | 2026 | beide Jahre |
|---|---:|---:|---:|
| Konten mit genug Daten | 483 | 743 | 337 |
| **1 % am Tag oder mehr** | **2** | **11** | **0** |
| mehr als 39 % im Jahr | 75 | 170 | 18 |
| im Plus | 165 | 314 | 72 |
| mehr als halbiert | 179 | 245 | - |
| mittleres Ergebnis | -25 % | -9 % | - |

Strenger geprüft, mit jedem möglichen Startmonat seit 2023 und ohne die Gratis-Coins, die die Börse 2024 verschenkt hat: 87 von 1.104 Konten hatten irgendwann zwölf solche Monate. **Zwei solche Jahre hintereinander schaffte genau ein Konto von 415.**

### Die Regel des Quartals-Siegers als Bot

David Trullas Vila handelt selbst. [Ein Bericht über seinen Vortrag](https://www.binance.com/en/square/post/382028636347244) beschreibt seine Regel so: Macht der Kurs ein neues Hoch, der Schwung-Anzeiger MACD aber keines mehr, dann läuft die Bewegung aus, und der Kurs holt oft zwei Drittel davon zurück. Bei neuen Tiefs umgekehrt. Nachgebaut mit je vier Einstellungen, ohne Hebel:

| Markt | Kerzen | Trades pro Jahr | Treffer | Kosten 0,01 % je Order | Kosten 0,05 % je Order |
|---|---|---:|---:|---:|---:|
| Gold (6,3 Jahre) | 15 Minuten | 397 | 24 % | -75 bis -47 % | -96 bis -94 % |
| Gold (6,3 Jahre) | 1 Stunde | 107 | 22 % | -41 bis -17 % | -65 bis -52 % |
| Gold (6,3 Jahre) | 4 Stunden | 30 | 17 % | -33 bis -14 % | -43 bis -26 % |
| Bitcoin (6,3 Jahre) | 15 Minuten | 297 | 24 % | -48 bis -18 % | -88 bis -81 % |
| Bitcoin (6,3 Jahre) | 1 Stunde | 93 | 25 % | -40 bis -3 % | -62 bis -40 % |
| Bitcoin (6,3 Jahre) | 4 Stunden | 29 | 17 % | -63 bis -48 % | -68 bis -55 % |
| Nasdaq-Future (2,4 Jahre) | 1 Stunde | 125 | 12 % | -33 bis -21 % | -47 bis -38 % |
| Nasdaq-Future (2,4 Jahre) | 4 Stunden | 27 | 13 % | -21 bis -15 % | -25 bis -19 % |

- **32 von 32 Einstellungen verlieren,** obwohl 0,01 % sehr billig ist. Auch ganz ohne Kosten wären 29 im Minus.
- **Die Regel allein ist also nicht das Geheimnis.** Er sucht sich selbst aus, welche Trades er nimmt. Das kann ich nicht nachbauen, und von außen sieht man nicht, wie viel davon Können ist und wie viel Risiko.

### Hebel: Ab wann mehr Risiko weniger Geld bringt

Mit Hebel handelt man mit geliehenem Geld. Links der Drei-Märkte-Agent (siehe unten) seit 2022, rechts der Nasdaq-100 seit 1986, beide mit Zinsen auf das geliehene Geld:

| Hebel | Drei Märkte pro Jahr | größter Rückgang | aus 1.000 werden | Nasdaq pro Jahr | größter Rückgang |
|---|---:|---:|---:|---:|---:|
| 1-fach | +17 % | -25 % | 2.220 | +14,0 % | -83 % |
| 1,5-fach | +23 % | -36 % | 2.799 | +15,4 % | -95 % |
| 2-fach | +26 % | -46 % | 3.122 | +16,0 % | -99 % |
| 3-fach | +28 % | -63 % | 3.381 | +11,2 % | fast alles weg |
| 4-fach | +25 % | -76 % | 3.051 | -0,8 % | fast alles weg |
| 6-fach | +7 % | -91 % | 1.420 | -38,3 % | fast alles weg |
| 10-fach | -51 % | -99,4 % | 28 | alles weg | alles weg |

- **Beim Drei-Märkte-Agenten lag das Maximum bei 3-fachem Hebel: +28 % im Jahr, aber zwischendurch waren 63 % weg.** Welcher Hebel der beste war, weiß man erst hinterher. Wer mehr nimmt, bekommt weniger.
- Mit 10-fachem Hebel blieb fast nichts übrig, obwohl derselbe Bot ohne Hebel gut verdient hat.

### Die Trend-Regel hilft bei Gold und Nasdaq nicht

| Seit Juni 2001 | nur halten, pro Jahr | größter Rückgang | mit Trend-Regel, pro Jahr | größter Rückgang |
|---|---:|---:|---:|---:|
| Gold | +10,7 % | -44 % | +0,1 % | -61 % |
| Nasdaq-100 | +11,1 % | -59 % | +1,6 % | -36 % |
| beide, halb und halb | +11,8 % | -33 % | +1,3 % | -29 % |

Deshalb hält der neue Agent Gold und Nasdaq einfach. Für den Gold-Trend-Agenten und die Gold-Hälfte vom Mix-Agenten heißt das: Über 25 Jahre hätte ihre Regel geschadet. Sie bleiben in der Liga, damit man es live sieht.

### Kopier-Töpfe: das Geld einem Profi geben

Auf Hyperliquid kann man in fremde Töpfe einzahlen. Ausgewertet sind 2.625 von 3.233 Töpfen, in denen mehr als 1.000 $ bewegt wurden (die 40 größten, der Rest zufällig gezogen, auch geschlossene). Der Test: immer die besten 10 % nehmen, eine Zeit lang drinbleiben, dann neu auswählen (ab Juli 2024, mindestens 10.000 $ im Topf).

| Auswahl | drinbleiben | mittleres Ergebnis | im Plus | mehr als halbiert | aus 1.000 $ werden |
|---|---:|---:|---:|---:|---:|
| Beste der letzten 90 Tage | 90 Tage | -15 % | 40 % | 38 % | 141 $ |
| Beste der letzten 180 Tage | 90 Tage | -15 % | 36 % | 34 % | 88 $ |
| Beste der letzten 365 Tage | 180 Tage | -51 % | 25 % | 50 % | 151 $ |

- **Die besten Töpfe von gestern sind nicht die besten von morgen.** Oft haben sie einfach das meiste Risiko genommen.
- **Die Ausnahme ist HLP,** der Topf der Börse selbst (140 Mio. $): 2023 +79 %, 2024 +62 %, 2025 +17 %, 2026 +10 %. Von 37 Töpfen, die Anfang 2024 schon mindestens 10.000 $ hatten, war nur er seither jedes Jahr im Plus.
- **Er wird aber schwächer,** und sicher ist er nicht. Im März 2025 stand er durch einen Trick anderer Händler kurz mit [rund 13 Mio. $ im Minus](https://hotfix.coindesk.com/markets/2025/03/26/hyperliquid-delists-jellyjelly-after-vault-squeezed-in-usd13m-tussle), im November 2025 kostete ihn so ein Trick [fast 5 Mio. $](https://cointelegraph.com/news/hyperliquid-hlp-popcat-attack-3m-wipeout). Hyperliquid hat [keine EU-Zulassung](https://cryptoticker.io/en/hyperliquid-germany-mica-licence/), es hilft also niemand, wenn etwas schiefgeht. Das Geld ist nach jeder Einzahlung [4 Tage gesperrt](https://hyperliquid.gitbook.io/hyperliquid-docs/hypercore/vaults/protocol-vaults).

### Neu in der Liga (Spielgeld)

- **Drei-Märkte-Agent:** ein Drittel große Coins mit der Regel „Momentum mit Bremse“, ein Drittel Gold, ein Drittel Nasdaq-100. Er hat im Rückblick das beste Verhältnis von Ertrag zu Risiko von allen Agenten, die auf steigende Kurse setzen: seit 2022 +17 % im Jahr, größter Rückgang -25 %.
- **Kopier-Topf (HLP):** rechnet mit, was eine Einzahlung in diesen Topf bringt. In den Tabellen oben ist seine Kurve zu glatt (deshalb die hohe Sharpe-Zahl), weil es für die Vergangenheit nur etwa alle 12 Tage einen Messpunkt gibt.
- **Drei Märkte halten:** zum Vergleich je ein Drittel Bitcoin, Gold und Nasdaq ohne Regel.

Ist der Drei-Märkte-Agent nur Glück? Dieselbe Rechnung mit anderen Einstellungen, ganz unten zum Vergleich einfaches Halten:

| Variante | seit April 2021 pro Jahr | größter Rückgang | seit 2022 pro Jahr | größter Rückgang | letzte 12 Monate |
|---|---:|---:|---:|---:|---:|
| **je ein Drittel, Bremse 100 Tage (Liga)** | +29 % | -28 % | +17 % | -25 % | -4 % |
| Bremse 50 Tage | +26 % | -33 % | +15 % | -30 % | -11 % |
| Bremse 200 Tage | +27 % | -20 % | +21 % | -17 % | -3 % |
| Krypto mit Trend-Regel statt Momentum | +17 % | -27 % | +13 % | -23 % | -4 % |
| Krypto ohne Regel | +18 % | -46 % | +10 % | -42 % | -21 % |
| mehr Krypto (50 %) | +36 % | -33 % | +19 % | -29 % | -4 % |
| weniger Krypto (20 %) | +23 % | -27 % | +16 % | -24 % | -5 % |
| Gold auch mit Trend-Regel | +26 % | -29 % | +16 % | -25 % | +1 % |
| Nasdaq auch mit Trend-Regel | +25 % | -28 % | +14 % | -24 % | -9 % |
| nur Gold und Nasdaq halten | +14 % | -24 % | +14 % | -23 % | -6 % |
| nur Nasdaq halten | +14 % | -36 % | +11 % | -35 % | +9 % |
| nur Gold halten | +13 % | -36 % | +14 % | -36 % | -21 % |
| nur große Coins halten | +5 % | -81 % | -11 % | -75 % | -49 % |

- Alle Varianten mit Regel für Krypto waren im Plus, es hängt also nicht an einer einzelnen Zahl. Mit 200 Tagen wäre es besser gelaufen. Der Agent bleibt trotzdem bei 100, weil eine Auswahl nach dem Test die Vergangenheit schönrechnet.
- **Der Vorsprung ist klein:** Nur Gold und Nasdaq halten brachte seit 2022 auch +14 % im Jahr, ganz ohne Bot.
- **Vorsicht:** Dass Gold und Nasdaq nur gehalten werden, habe ich nach dem Test entschieden, und die Coin-Liste ist von heute. Beides macht die Vergangenheit schöner. In den letzten 12 Monaten war der Agent leicht im Minus. Es zählt, wie er sich ab jetzt schlägt.

## Runde 5: Der Maximum-Bot (29.12.2026)

Die Aufgabe war: alles zusammenknüpfen, bis es wirklich nicht mehr weitergeht, egal mit welchem Markt. **Kurz: In den zwei Jahren, die der Bot vorher nicht kannte (2025 und 2026), hätte er +350 % im Jahr gemacht, im Schnitt +0,48 % am Tag. Zwischendurch waren 50 % weg. Das ist mit alten Kursen gerechnet, echtes Geld hat damit noch niemand verdient.**

### Was nicht funktioniert: die beste Strategie von gestern nehmen

- Ausprobiert wurden **360.000 Strategien** auf allen Krypto-Futures von Binance, auch auf Coins, die es nicht mehr gibt (Juli 2020 bis Ende 2024). Nach Kosten waren nur 26 % davon im Plus.
- Die beste sieht im Nachhinein traumhaft aus: +514 % im Jahr. Wer aber jeden Monat die Strategie mit dem höchsten Gewinn der letzten zwölf Monate nimmt, macht in 3,5 Jahren aus 1.000 $ nur mehr **44 $**.
- Von 18 solchen Auswahl-Regeln brachte die beste +65 % im Jahr, die mittlere +2 %, alle mit mindestens 52 % Rückgang zwischendurch.

### Was funktioniert: alle gemeinsam abstimmen lassen

- Für jeden Coin gibt es jeden Tag 100 Kennzahlen, zum Beispiel Trend, Schwankung, Umsatz, Zinsen und wie viele gerade kaufen. Daraus entstehen 12.000 zufällig gemischte Mini-Strategien.
- Jede hat eine Stimme. Wie viel sie zählt, lernt der Bot jeden Monat neu, und zwar nur aus der Vergangenheit.
- Jeden Tag kauft er die 15 Coins mit der besten Note und wettet bei den 15 schlechtesten auf fallende Kurse, mit gleich viel Geld. Ob der ganze Markt steigt oder fällt, ist damit fast egal.

Die Einstellungen wurden nur mit den Jahren bis 2024 gewählt. 2025 und 2026 wurden erst geöffnet, als sie feststanden:

| Fassung | 2021 bis 2024, pro Jahr | größter Rückgang | **2025 und 2026, pro Jahr** | größter Rückgang |
|---|---:|---:|---:|---:|
| ohne Hebel | +48 % | -14 % | +66 % | -21 % |
| 3-facher Einsatz | +195 % | -39 % | +288 % | -53 % |
| **Maximum-Bot** (3-facher Einsatz + Drei-Märkte-Agent) | +301 % | -30 % | +350 % | -50 % |

Zwei Dinge kamen erst danach dazu. Gehandelt wird einen Tag später, weil die Cloud die Kurse erst am nächsten Vormittag bekommt. Das macht das Ergebnis schlechter. Und der Drei-Märkte-Agent stammt aus Runde 4, bei ihm kannte ich 2025 und 2026 schon. **Die sauberste Zahl ist deshalb die mittlere Zeile: +288 % im Jahr.**

| Jahr für Jahr | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|---:|---:|
| ohne Hebel | +97 % | +46 % | +10 % | +50 % | +62 % | +69 % |
| 3-facher Einsatz | +560 % | +195 % | +27 % | +206 % | +265 % | +308 % |
| **Maximum-Bot** (3-facher Einsatz + Drei-Märkte-Agent) | +1.176 % | +136 % | +110 % | +310 % | +398 % | +303 % |

![Maximum-Bot](results/chart_maxbot.svg)

Und so fühlt sich das an, Maximum-Bot in den Jahren 2025 und 2026:

| | am Tag | im Monat |
|---|---:|---:|
| im Schnitt | +0,48 % | +13 % |
| in der Mitte | +0,40 % | +13 % |
| im Plus | 55 % der Tage | 71 % der Monate |
| schlechtester | -17 % | -19 % |

### Noch mehr Einsatz?

| Einsatz | 2021 bis 2024, pro Jahr | größter Rückgang | 2025 und 2026, pro Jahr | größter Rückgang |
|---|---:|---:|---:|---:|
| 1-fach | +99 % | -15 % | +90 % | -20 % |
| 2-fach | +187 % | -20 % | +201 % | -36 % |
| 3-fach | +301 % | -30 % | +350 % | -50 % |
| 4-fach | +447 % | -38 % | +541 % | -62 % |
| 5-fach | **pleite** | alles weg | +765 % | -72 % |
| 6-fach | **pleite** | alles weg | **pleite** | alles weg |
| 10-fach | **pleite** | alles weg | **pleite** | alles weg |

**Hier ist das Ende:** 4-fach hätte gerade noch überlebt, mit -62 % zwischendurch. Ab 5-fach war das Konto in mindestens einem der beiden Zeiträume leer. Der Bot nimmt deshalb 3-fach.

### Woran könnte es liegen, dass es zu gut aussieht?

Dieselbe Rechnung ohne Hebel, jedes Mal mit einer anderen Erschwernis:

| Prüfung | 2021 bis 2024, pro Jahr | 2025 und 2026, pro Jahr | größter Rückgang |
|---|---:|---:|---:|
| so wie in der Liga (ohne Hebel) | +48 % | +66 % | -21 % |
| sofort gehandelt statt einen Tag später | +58 % | +70 % | -18 % |
| drei Tage zu spät gehandelt | +30 % | +56 % | -19 % |
| Kosten 0,25 % je Order | +34 % | +51 % | -23 % |
| Kosten 0,40 % je Order | +16 % | +30 % | -26 % |
| nur 5 Coins je Seite | +73 % | +67 % | -29 % |
| nur 30 Coins je Seite | +37 % | +40 % | -16 % |
| nur Coins ab 20 Mio. $ Umsatz am Tag | +42 % | +59 % | -19 % |
| ohne seine 10 besten Coins | +27 % | +25 % | -24 % |
| ab 2025 nie mehr dazugelernt | +48 % | +26 % | -18 % |
| nur kaufen, keine Wetten auf fallende Kurse, Kosten 0,25 % | +53 % | -22 % | -59 % |
| nur kaufen, solange Bitcoin über seinem 100-Tage-Schnitt liegt, Kosten 0,25 % | +76 % | +8 % | -33 % |
| Coins zufällig ausgewählt | -19 % | -23 % | -43 % |

- **Zufall ist es nicht:** Mit zufällig gewählten Coins bleibt nur Verlust übrig (-23 % im Jahr).
- **Kein Blick in die Zukunft:** Schneidet man die Daten an einem Tag ab und rechnet alles neu, kommt dieselbe Entscheidung heraus.
- **Es liegt nicht an der Börse:** Bybit führt nur rund die Hälfte dieser Coins. Für sie kommt mit den Kursen von dort dasselbe heraus wie mit denen von Binance.
- **Der Gewinn kommt aus den Wetten auf fallende Kurse.** Wer nur kaufen darf, hätte 2025 und 2026 -22 % im Jahr gemacht, mit einer Bitcoin-Bremse +8 %.
- **Er muss ständig weiterlernen:** Hätte er nach 2024 nicht mehr dazugelernt, wären es 2025 noch +54 % gewesen und 2026 nur mehr +4 %.
- **Mehr war nicht drin:** Mit 15 statt 4 Modellen, anderen Haltedauern oder schnellerem Vergessen kam fast dasselbe heraus.
- **Die Kosten sind eher zu hoch gerechnet:** Am 29.12.2026 lag die halbe Spanne zwischen Kauf- und Verkaufskurs auf Binance bei 0,01 % (größte Coins) bis 0,04 % (kleinste). Mit 0,05 % Gebühr kostet eine kleine Order also rund 0,08 %. Gerechnet wird mit 0,15 %.

### Geht es noch besser? Schneller handeln, ruhiger umschichten

Zwei Wege sahen in den bekannten Jahren viel besser aus. Hier ohne Hebel und mit 0,15 % Kosten je Order:

| Bauweise | 2021 bis 2024, pro Jahr | größter Rückgang | Sharpe | **ab 2025, pro Jahr** | größter Rückgang | Sharpe |
|---|---:|---:|---:|---:|---:|---:|
| **Maximum-Bot wie in der Liga**, ohne Hebel | +48 % | -14 % | 2,4 | +66 % | -21 % | 2,3 |
| Ruhezone: alle Coins nach Note, umgeschichtet wird nur bei deutlicher Änderung | +47 % | -9 % | 3,0 | +34 % | -13 % | 2,1 |
| alle 4 Stunden handeln statt einmal am Tag, mit Ruhezone | +54 % | -7 % | 3,4 | +40 % | -11 % | 2,3 |
| alle drei zusammen | +50 % | -8 % | 3,2 | +47 % | -13 % | 2,4 |

- **In den Prüfungsjahren blieb davon nichts übrig.** Alle Wege enden bei fast derselben Sharpe-Zahl (2,1 bis 2,4). Der Bot bleibt deshalb, wie er ist.
- **Ein Fehler unterwegs:** Zuerst sah der schnelle Takt mehr als doppelt so gut aus (+67 statt +28 % im Jahr von 2022 bis 2024). Er kannte die Zinsen eines Tages schon am Morgen. So leicht entsteht eine Traumzahl.

### Helfen neue Datenquellen? Offene Wetten, Top-Trader, Handel mit echten Coins

Binance veröffentlicht jeden Tag, wie viele Wetten auf jeden Coin offen sind und ob die größten Trader auf steigende oder fallende Kurse setzen. Dazu kommt der Handel mit echten Coins statt mit Futures. Beide Quellen bekamen eine eigene Abstimmung und durften halb so laut mitreden, wieder ohne Hebel:

| | allein, Juli 2022 bis 2024 | mit dem Bot, Juli 2022 bis 2024 | **mit dem Bot, ab 2025** |
|---|---:|---:|---:|
| **Maximum-Bot wie in der Liga**, ohne Hebel | | +33 % (Sharpe 2,0) | +66 % (Sharpe 2,3) |
| dazu offene Wetten und Top-Trader | +5 % (Sharpe 0,4) | +40 % (Sharpe 2,4) | +48 % (Sharpe 1,8) |
| dazu Handel mit echten Coins | +1 % (Sharpe 0,1) | +31 % (Sharpe 1,9) | nicht mehr geprüft |

- **Auch das macht den Bot nicht besser.** Die offenen Wetten sahen in den bekannten Jahren gut aus, ab 2025 schadeten sie. Vorher stand fest: Eingebaut wird nur, was Ertrag und Sharpe verbessert. Der Handel mit echten Coins half schon vorher nicht.
- **Warum?** Coins, auf die plötzlich viel mehr gewettet wird, fallen danach meistens. Ein paar wenige steigen aber so stark, dass vom Gewinn nichts übrig bleibt.
- **Nicht geprüft:** Handel in Sekunden, Orderbücher, Nachrichten und soziale Medien.

### Was dagegen spricht

- **Es ist ein Rückblick.** Echte Ergebnisse sind fast immer schlechter als gerechnete. Der Beweis fängt erst jetzt an, in der Liga.
- **Der Weg ist brutal.** Wer am falschen Tag einsteigt, sieht zuerst -50 %.
- **In der EU geht das nur mit weniger Coins** und deutlich schwächer, siehe Runde 6.
- **Es funktioniert nur mit kleinen Beträgen.** Er hält rund 63 Coins gleichzeitig, viele davon werden wenig gehandelt.

### So läuft er in der Liga (Spielgeld)

Jeden Vormittag veröffentlicht Binance die Kurse vom Vortag. Damit rechnet er ab und legt fest, was zum nächsten Tagesschluss gekauft und verkauft wird. Der Plan steht dann schon öffentlich im Repo, bevor der Kurs feststeht. So lässt sich nichts schönrechnen. Je Order sind 0,05 % Gebühr und 0,10 % Schlupf eingerechnet, dazu die Zinsen der Futures (im laufenden Monat geschätzt, weil Binance sie erst danach veröffentlicht).

Gerechnet bis 28.12.2026. Nachrechnen: `python -m maxbot.daten`, dann `python forschung/maxbot_test.py`, `python forschung/strategien.py`, `python forschung/schneller.py` und `python forschung/neue_daten.py`.

## Runde 6: Dasselbe auf einer Börse in der EU (29.12.2026)

In Runde 5 stand hier zuerst, in der EU gehe das kaum. **Das war falsch.** Kraken bietet Privatkunden in Österreich [solche Futures mit bis zu 10-fachem Einsatz an](https://www.kraken.com/de-at/features/futures), derzeit [knapp 200 Stück](https://support.kraken.com/articles/perpetual-contract-specifications-for-clients-in-the-eea). Davon sind 87 unter den 200 Coins, aus denen der Maximum-Bot auswählt.

Nachgerechnet ist alles mit den Kursen, Zinsen und Handelstagen von Kraken, auch für die vielen Coins, die dort wieder gelöscht wurden. Weil die Auswahl kleiner ist, nimmt der Bot je Seite 8 statt 15 Coins. Das wurde nur mit den Jahren bis 2024 entschieden:

| Einsatz | Juli 2022 bis 2024, pro Jahr | größter Rückgang | **2025 und 2026, pro Jahr** | größter Rückgang | nur 2025 | nur 2026 |
|---|---:|---:|---:|---:|---:|---:|
| ein Drittel | +40 % | -18 % | +61 % | -16 % | +112 % | +21 % |
| zwei Drittel | +89 % | -33 % | +145 % | -30 % | +324 % | +40 % |
| voll, wie in der Liga | +149 % | -46 % | +254 % | -43 % | +698 % | +55 % |

**2026 blieb viel weniger übrig als mit allen Coins von Binance.** Mit vollem Einsatz waren 2025 und 2026 56 % der Tage im Plus, am schlechtesten Tag waren 14 % weg.

| Prüfung mit vollem Einsatz | Juli 2022 bis 2024, pro Jahr | größter Rückgang | 2025 und 2026, pro Jahr | größter Rückgang |
|---|---:|---:|---:|---:|
| sofort gehandelt statt einen Tag später | +159 % | -43 % | +293 % | -40 % |
| drei Tage zu spät gehandelt | +104 % | -54 % | +176 % | -45 % |
| Kosten 0,25 % je Order | +84 % | -49 % | +167 % | -49 % |
| Kosten 0,40 % je Order | +18 % | -63 % | +74 % | -62 % |
| nur die Wetten, 3-fach | +91 % | -57 % | +212 % | -48 % |
| nur der ruhige Teil | +28 % | -17 % | +11 % | -18 % |
| ohne seine 10 besten Coins | +18 % | -63 % | +35 % | -59 % |

- **Die Kosten sind eher zu hoch gerechnet:** Laut Orderbuch vom 29.12.2026 kostet eine Order samt Gebühr rund 0,10 %, gerechnet wird mit 0,15 %.
- **Der Einsatz könnte sinken.** Die Aufsicht ESMA stuft solche Futures [wahrscheinlich als CFDs ein](https://cms.law/en/int/regulatory-news/esma-statement-on-identifying-derivatives-within-the-scope-of-the-national-product-intervention-measures-on-cfds). Dann wäre bei Krypto für Private nur noch 2-facher Einsatz erlaubt, und der Bot käme auf rund 40 % des vollen Einsatzes.
- **Live-Vergleich:** Seit 30.12.2026 spielt diese Fassung als „Maximum-Bot auf Kraken“ in der Liga mit, mit Spielgeld und den echten Kursen und Zinsen von Kraken. Bei Kraken wird hier nur gelesen, nicht gehandelt.

### Gibt es eine bessere Börse?

Derselbe Bot, jedes Mal nur mit den Coins, die eine Börse am 29.12.2026 anbietet, überall mit den Kursen von Binance. Die Listen sind von heute, für früher ist das Ergebnis deshalb geschönt. Es zählt der Vergleich.

| Börse | Coins von 200 | halbe Spanne | 2025 und 2026 mit gleichen Kosten, pro Jahr | mit den Kosten dort | größter Rückgang |
|---|---:|---:|---:|---:|---:|
| Kraken | 87 | 0,07 % | +248 % | +280 % | -42 % |
| OKX Europa | 101 | 0,13 % | +183 % | +160 % | -43 % |
| Backpack | 57 | nicht gemessen | +141 % | - | -38 % |
| Bitstamp | 16 | nicht gemessen | zu wenige Coins | - | - |
| Hyperliquid (ohne EU-Zulassung) | 100 | 0,11 % | +220 % | +215 % | -38 % |

[Binance selbst bedient seit Sommer 2026 keine Kunden in der EU mehr](https://cryptobriefing.com/binance-stops-eu-services-mica-licence/).

### Wie viel Geld braucht er?

Mit den Mindestmengen von Kraken, Änderungen unter 5 $ fallen aus. Start am 1. Jänner, Ergebnis am Jahresende:

| Start mit | 2025, ein Drittel | 2025, voll | 2026, ein Drittel | 2026, voll |
|---:|---:|---:|---:|---:|
| 100 € | 173 € | 809 € | 120 € | 145 € |
| 200 € | 417 € | 1.628 € | 252 € | 291 € |
| 500 € | 1.115 € | 3.996 € | 586 € | 761 € |
| 1.000 € | 2.146 € | 7.863 € | 1.209 € | 1.520 € |
| 10.000 € | 21.211 € | 78.289 € | 12.072 € | 15.251 € |

### Wie oft wäre man im Minus gewesen?

Jeder Tag seit Juli 2022 einmal als erster Tag. In Klammern das schlechteste Ergebnis:

| | nach 1 Monat | nach 3 Monaten | nach 6 Monaten | nach 1 Jahr |
|---|---:|---:|---:|---:|
| Liga | 27 % (-44 %) | 12 % (-49 %) | 2 % (-17 %) | 0 % (+63 %) |
| Kraken, Stufe 3 | 31 % (-33 %) | 24 % (-43 %) | 18 % (-31 %) | 1 % (-10 %) |
| Kraken, Stufe 2 | 30 % (-23 %) | 23 % (-31 %) | 17 % (-20 %) | 0 % (-3 %) |
| Kraken, Stufe 1 | 29 % (-12 %) | 22 % (-16 %) | 15 % (-10 %) | 0 % (0 %) |

Das sind viereinhalb Jahre, die sich stark überschneiden, also nur wenige unabhängige Versuche.

### Geht auf Kraken noch mehr? (30.12.2026)

Entschieden wird wieder nur mit den Jahren bis 2024, nach dem Sharpe (Gewinn im Verhältnis zum Auf und Ab). 2025 und 2026 zeigen, ob es hält.

**Mehr Coins zur Auswahl oder eine andere Aufteilung: nein.** Die heutige Fassung ist die beste, mit mehr Coins waren 2025 und 2026 deutlich schlechter:

| Auswahl | Juli 2022 bis 2024, pro Jahr | größter Rückgang | Sharpe bis 2024 | 2025 | 2026 | größter Rückgang |
|---|---:|---:|---:|---:|---:|---:|
| 87 Coins (aus den 200 größten), 6 je Seite | +145 % | -54 % | 1,82 | +674 % | +75 % | -54 % |
| **87 Coins (aus den 200 größten), 8 je Seite, wie jetzt** | +149 % | -46 % | 1,97 | +698 % | +55 % | -43 % |
| 87 Coins (aus den 200 größten), 10 je Seite | +109 % | -42 % | 1,74 | +670 % | +43 % | -37 % |
| 87 Coins (aus den 200 größten), 12 je Seite | +105 % | -38 % | 1,80 | +533 % | +38 % | -37 % |
| 110 Coins (aus den 300 größten), 8 je Seite | +130 % | -44 % | 1,87 | +521 % | +50 % | -68 % |
| 118 Coins (aus den 400 größten), 8 je Seite | +130 % | -44 % | 1,87 | +345 % | +6 % | -73 % |

**Mehr Einsatz: auf dem Papier ja, aber der Preis ist hoch.** 2026 kam kaum mehr heraus, zwischendurch war viel mehr weg:

| Wetten | Juli 2022 bis 2024, pro Jahr | größter Rückgang | 2025 | 2026 | größter Rückgang |
|---|---:|---:|---:|---:|---:|
| 3-fach, wie jetzt | +149 % | -46 % | +698 % | +55 % | -43 % |
| 4-fach | +216 % | -57 % | +1.320 % | +65 % | -55 % |
| 5-fach | +289 % | -66 % | +2.285 % | +68 % | -64 % |
| 6-fach | +364 % | -73 % | +3.685 % | +64 % | -72 % |
| 8-fach | **pleite** | alles weg | **pleite** | - | alles weg |

**Billigere Orders: Das wäre der einzige Hebel ohne mehr Risiko:**

| Kosten je Order | Juli 2022 bis 2024, pro Jahr | größter Rückgang | 2025 | 2026 | größter Rückgang |
|---|---:|---:|---:|---:|---:|
| 0,05 % | +235 % | -43 % | +980 % | +102 % | -37 % |
| 0,10 % | +188 % | -44 % | +829 % | +77 % | -40 % |
| 0,15 %, so wird gerechnet | +149 % | -46 % | +698 % | +55 % | -43 % |

Der Versuch dazu: sich 12 Minuten lang zum besseren Preis anstellen, statt sofort zuzuschlagen. Zugesehen bei 87 Coins mit den echten Kursen und Geschäften in der Nacht auf den 30.12.2026, bestellt wurde nichts. Sofort kostet eine Order samt Gebühr 0,12 %, mit Geduld 0,10 %. Im ersten Durchgang waren es 0,05 % weniger, im zweiten 0,01 % mehr. **Zu wenig und zu unsicher, deshalb handelt der Bot weiter sofort.**

Nachrechnen: `python forschung/kraken_test.py`, `python forschung/kraken_fragen.py`, `python forschung/kraken_mehr.py` und `python forschung/kraken_geduld.py`.

## Grenzen dieses Tests

- **Überlebende:** Getestet wurden nur Coins, die es heute noch auf Binance gibt. Tausende Meme-Coins, die auf null gefallen und verschwunden sind, fehlen. Meme-Ergebnisse sind dadurch eher zu gut.
- **Viele Versuche:** Mehrere Strategien getestet heißt: Die beste sieht zum Teil durch Glück gut aus.
- **Schlupf bei kleinen Coins:** Bei wenig gehandelten Meme-Coins ist der echte Schlupf oft größer als 0,1 %.
- **Ausführung:** Entscheidungen fallen am Kerzenschluss, gekauft wird zur nächsten Eröffnung. Stopps werden am Schlusskurs geprüft, nicht in der Kerze.
- **Vergangenheit ist keine Garantie.** Ein Markt kann sich anders verhalten als in diesen Jahren.
