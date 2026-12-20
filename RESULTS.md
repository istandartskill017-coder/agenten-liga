# Backtest der Agenten-Liga (Vergangenheit)

Daten: Binance, öffentliche Kurse, 01.01.2023 bis 19.12.2026. Jeder Agent startet mit 1.000 USDT Spielgeld. Pro Order kosten Gebühr 0,15 % und Schlupf 0,10 %. Die Regeln wurden vorher festgelegt und nicht auf diese Daten optimiert.

Sortiert nach Sharpe-Zahl (Ertrag im Verhältnis zur Schwankung; über 1 ist gut, unter 0,5 ist schwach).

## Gleicher Zeitraum für alle

| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe | letzte 12 Monate | abgeschl. Trades | Treffer | Gebühren |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Ichimoku (alter Bot)** | +94 % | +18 % | -25 % | 0,92 | -2 % | 210 | 40 % | 123 USDT |
| **Trend-Agent** | +127 % | +23 % | -31 % | 0,87 | -2 % | 362 | 14 % | 198 USDT |
| **Momentum mit Bremse, nur große Coins** | +222 % | +34 % | -51 % | 0,87 | -2 % | 142 | 41 % | 302 USDT |
| **Momentum mit Bremse** | +275 % | +40 % | -59 % | 0,80 | -46 % | 167 | 36 % | 725 USDT |
| **Nur Bitcoin halten** | +182 % | +30 % | -65 % | 0,79 | -47 % | - | - | 1 USDT |
| **Große Coins halten** | +124 % | +23 % | -73 % | 0,64 | -48 % | - | - | 17 USDT |
| **Momentum-Agent** | +110 % | +21 % | -84 % | 0,62 | -77 % | 202 | 34 % | 1026 USDT |
| **Meme-Trend-Agent** | +60 % | +13 % | -60 % | 0,48 | -30 % | 704 | 15 % | 307 USDT |
| **Meme-Jäger** | -60 % | -21 % | -93 % | 0,19 | -48 % | 145 | 31 % | 380 USDT |
| **Meme-Coins halten** | -72 % | -27 % | -94 % | 0,12 | -58 % | - | - | 19 USDT |
| **Angst-und-Gier-Agent** | -16 % | -4 % | -55 % | 0,01 | -33 % | 3 | 67 % | 14 USDT |
| **Trend-Agent schnell** | -17 % | -5 % | -54 % | -0,03 | -34 % | 1973 | 8 % | 763 USDT |
| **Tagesausbruch** | -64 % | -23 % | -68 % | -0,93 | -23 % | 1575 | 42 % | 785 USDT |
| **Daytrader** | -94 % | -50 % | -94 % | -1,23 | -64 % | 2381 | 35 % | 750 USDT |
| **Kerzen-Agent** | -80 % | -33 % | -82 % | -1,26 | -53 % | 1190 | 38 % | 693 USDT |
| **Dip-Käufer** | -78 % | -31 % | -80 % | -1,73 | -33 % | 1017 | 50 % | 594 USDT |

![Backtest](results/chart_common.svg)

## Jahr für Jahr

| Agent | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|
| Ichimoku (alter Bot) | +51 % | +37 % | -4 % | -2 % |
| Trend-Agent | +61 % | +53 % | -6 % | -2 % |
| Momentum mit Bremse, nur große Coins | +130 % | +25 % | +14 % | -2 % |
| Momentum mit Bremse | +107 % | +253 % | -4 % | -46 % |
| Nur Bitcoin halten | +153 % | +121 % | -6 % | -46 % |
| Große Coins halten | +196 % | +94 % | -26 % | -47 % |
| Momentum-Agent | +145 % | +274 % | -2 % | -77 % |
| Meme-Trend-Agent | +6 % | +204 % | -29 % | -30 % |
| Meme-Jäger | -40 % | +455 % | -73 % | -56 % |
| Meme-Coins halten | +8 % | +167 % | -78 % | -56 % |
| Angst-und-Gier-Agent | +0 % | +28 % | -4 % | -32 % |
| Trend-Agent schnell | +37 % | +12 % | -22 % | -31 % |
| Tagesausbruch | -18 % | -8 % | -41 % | -19 % |
| Daytrader | -56 % | -24 % | -53 % | -60 % |
| Kerzen-Agent | -9 % | -28 % | -40 % | -49 % |
| Dip-Käufer | -22 % | -34 % | -35 % | -33 % |

## Gebühren-Test

Gleicher Zeitraum, nur die Kosten pro Order (Gebühr + Schlupf) verändert.

| Agent | günstig (0,1 %) | normal (0,25 %) | teuer (0,5 %) |
|---|---:|---:|---:|
| Ichimoku (alter Bot) | +109 % | +94 % | +72 % |
| Trend-Agent | +153 % | +127 % | +90 % |
| Momentum mit Bremse, nur große Coins | +271 % | +222 % | +155 % |
| Momentum mit Bremse | +343 % | +275 % | +185 % |
| Nur Bitcoin halten | +182 % | +182 % | +182 % |
| Große Coins halten | +126 % | +124 % | +124 % |
| Momentum-Agent | +166 % | +110 % | +50 % |
| Meme-Trend-Agent | +91 % | +60 % | +21 % |
| Meme-Jäger | -51 % | -60 % | -72 % |
| Meme-Coins halten | -71 % | -72 % | -72 % |
| Angst-und-Gier-Agent | -15 % | -16 % | -18 % |
| Trend-Agent schnell | +58 % | -17 % | -72 % |
| Tagesausbruch | +17 % | -64 % | -95 % |
| Daytrader | -51 % | -94 % | -98 % |
| Kerzen-Agent | -43 % | -80 % | -96 % |
| Dip-Käufer | -38 % | -78 % | -96 % |

## Lange Sicht seit 2018 (nur Tages-Agenten)

| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe |
|---|---:|---:|---:|---:|
| Ichimoku (alter Bot) | +1.095 % | +32 % | -29 % | 1,46 |
| Trend-Agent | +1.360 % | +35 % | -42 % | 1,16 |
| Momentum mit Bremse, nur große Coins | +85.706 % | +112 % | -54 % | 1,61 |
| Momentum mit Bremse | +100.255 % | +116 % | -62 % | 1,43 |
| Nur Bitcoin halten | +250 % | +15 % | -81 % | 0,54 |
| Große Coins halten | +1.716 % | +38 % | -85 % | 0,81 |
| Momentum-Agent | +13.050 % | +72 % | -86 % | 1,06 |
| Meme-Trend-Agent | +1.765 % | +48 % | -60 % | 0,89 |
| Meme-Jäger | +64 % | +7 % | -93 % | 0,47 |
| Meme-Coins halten | +1.791 % | +48 % | -96 % | 0,74 |
| Angst-und-Gier-Agent | -31 % | -4 % | -78 % | 0,19 |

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

## Grenzen dieses Tests

- **Überlebende:** Getestet wurden nur Coins, die es heute noch auf Binance gibt. Tausende Meme-Coins, die auf null gefallen und verschwunden sind, fehlen. Meme-Ergebnisse sind dadurch eher zu gut.
- **Viele Versuche:** Mehrere Strategien getestet heißt: Die beste sieht zum Teil durch Glück gut aus.
- **Schlupf bei kleinen Coins:** Bei wenig gehandelten Meme-Coins ist der echte Schlupf oft größer als 0,1 %.
- **Ausführung:** Entscheidungen fallen am Kerzenschluss, gekauft wird zur nächsten Eröffnung. Stopps werden am Schlusskurs geprüft, nicht in der Kerze.
- **Vergangenheit ist keine Garantie.** Ein Markt kann sich anders verhalten als in diesen Jahren.
