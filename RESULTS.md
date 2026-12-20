# Backtest der Agenten-Liga (Vergangenheit)

Daten: Binance, öffentliche Kurse, 01.01.2023 bis 19.12.2026. Jeder Agent startet mit 1.000 USDT Spielgeld. Pro Order kosten Gebühr 0,15 % und Schlupf 0,10 %. Die Regeln wurden vorher festgelegt und nicht auf diese Daten optimiert.

Sortiert nach Sharpe-Zahl (Ertrag im Verhältnis zur Schwankung; über 1 ist gut, unter 0,5 ist schwach).

## Gleicher Zeitraum für alle

| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe | letzte 12 Monate | abgeschl. Trades | Treffer | Gebühren |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Ichimoku (alter Bot)** | +94 % | +18 % | -25 % | 0,92 | -2 % | 210 | 40 % | 123 USDT |
| **Trend-Agent** | +127 % | +23 % | -31 % | 0,87 | -2 % | 362 | 14 % | 198 USDT |
| **Nur Bitcoin halten** | +182 % | +30 % | -65 % | 0,79 | -47 % | - | - | 1 USDT |
| **Große Coins halten** | +124 % | +23 % | -73 % | 0,64 | -48 % | - | - | 17 USDT |
| **Momentum-Agent** | +110 % | +21 % | -84 % | 0,62 | -77 % | 202 | 34 % | 1026 USDT |
| **Meme-Trend-Agent** | +60 % | +13 % | -60 % | 0,48 | -30 % | 704 | 15 % | 307 USDT |
| **Meme-Jäger** | -60 % | -21 % | -93 % | 0,19 | -48 % | 145 | 31 % | 380 USDT |
| **Meme-Coins halten** | -72 % | -27 % | -94 % | 0,12 | -58 % | - | - | 19 USDT |
| **Daytrader** | -94 % | -50 % | -94 % | -1,23 | -64 % | 2381 | 35 % | 750 USDT |
| **Kerzen-Agent** | -80 % | -33 % | -82 % | -1,26 | -53 % | 1190 | 38 % | 693 USDT |

![Backtest](results/chart_common.svg)

## Jahr für Jahr

| Agent | 2023 | 2024 | 2025 | 2026 |
|---|---:|---:|---:|---:|
| Ichimoku (alter Bot) | +51 % | +37 % | -4 % | -2 % |
| Trend-Agent | +61 % | +53 % | -6 % | -2 % |
| Nur Bitcoin halten | +153 % | +121 % | -6 % | -46 % |
| Große Coins halten | +196 % | +94 % | -26 % | -47 % |
| Momentum-Agent | +145 % | +274 % | -2 % | -77 % |
| Meme-Trend-Agent | +6 % | +204 % | -29 % | -30 % |
| Meme-Jäger | -40 % | +455 % | -73 % | -56 % |
| Meme-Coins halten | +8 % | +167 % | -78 % | -56 % |
| Daytrader | -56 % | -24 % | -53 % | -60 % |
| Kerzen-Agent | -9 % | -28 % | -40 % | -49 % |

## Gebühren-Test

Gleicher Zeitraum, nur die Kosten pro Order (Gebühr + Schlupf) verändert.

| Agent | günstig (0,1 %) | normal (0,25 %) | teuer (0,5 %) |
|---|---:|---:|---:|
| Ichimoku (alter Bot) | +109 % | +94 % | +72 % |
| Trend-Agent | +153 % | +127 % | +90 % |
| Nur Bitcoin halten | +182 % | +182 % | +182 % |
| Große Coins halten | +126 % | +124 % | +124 % |
| Momentum-Agent | +166 % | +110 % | +50 % |
| Meme-Trend-Agent | +91 % | +60 % | +21 % |
| Meme-Jäger | -51 % | -60 % | -72 % |
| Meme-Coins halten | -71 % | -72 % | -72 % |
| Daytrader | -51 % | -94 % | -98 % |
| Kerzen-Agent | -43 % | -80 % | -96 % |

## Lange Sicht seit 2018 (nur Tages-Agenten)

| Agent | Ergebnis | pro Jahr | größter Rückgang | Sharpe |
|---|---:|---:|---:|---:|
| Ichimoku (alter Bot) | +1.095 % | +32 % | -29 % | 1,46 |
| Trend-Agent | +1.360 % | +35 % | -42 % | 1,16 |
| Nur Bitcoin halten | +250 % | +15 % | -81 % | 0,54 |
| Große Coins halten | +1.716 % | +38 % | -85 % | 0,81 |
| Momentum-Agent | +13.050 % | +72 % | -86 % | 1,06 |
| Meme-Trend-Agent | +1.765 % | +48 % | -60 % | 0,89 |
| Meme-Jäger | +64 % | +7 % | -93 % | 0,47 |
| Meme-Coins halten | +1.791 % | +48 % | -96 % | 0,74 |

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

## Grenzen dieses Tests

- **Überlebende:** Getestet wurden nur Coins, die es heute noch auf Binance gibt. Tausende Meme-Coins, die auf null gefallen und verschwunden sind, fehlen. Meme-Ergebnisse sind dadurch eher zu gut.
- **Viele Versuche:** Mehrere Strategien getestet heißt: Die beste sieht zum Teil durch Glück gut aus.
- **Schlupf bei kleinen Coins:** Bei wenig gehandelten Meme-Coins ist der echte Schlupf oft größer als 0,1 %.
- **Ausführung:** Entscheidungen fallen am Kerzenschluss, gekauft wird zur nächsten Eröffnung. Stopps werden am Schlusskurs geprüft, nicht in der Kerze.
- **Vergangenheit ist keine Garantie.** Ein Markt kann sich anders verhalten als in diesen Jahren.
