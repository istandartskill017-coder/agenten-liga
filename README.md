# Agenten-Liga mit Spielgeld

> **Nur Spielgeld.** Kein Börsenkonto, keine Schlüssel, keine echten Orders. Jeder Agent hat beim Start 1.000 USDT Spielgeld bekommen und handelt nach einer festen Regel. Gebühr 0,15 % + Schlupf 0,10 % pro Order sind eingerechnet.

**Stand:** 2026-12-31 07:18 UTC · **läuft seit:** 10,6 Tagen · **Lauf:** ok · 11 Spielgeld-Orders in diesem Lauf · **Daten:** binance (78), kraken (3), kraken-zinsen (1), hyperliquid (1)

| Platz | Agent | Wert | seit Start | größter Rückgang | Trades | Treffer | hält gerade |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | **Angst-und-Gier-Agent** | 1.087 | +8,7 % | -4,5 % | 0 | - | BTC |
| 2 | **Nur Bitcoin halten** | 1.087 | +8,7 % | -4,5 % | 0 | - | BTC |
| 3 | **Kerzen-Agent** | 1.057 | +5,7 % | -1,7 % | 11 | 73 % | BNB, SOL |
| 4 | **Meme-Coins halten** | 1.025 | +2,5 % | -6,2 % | 0 | - | 1000SATS, ACT, BOME, BONK, DOGE, DOGS, FLOKI, MEME, NEIRO, PENGU, PEOPLE, PEPE, SHIB, TRUMP, TURBO, WIF |
| 5 | **Große Coins halten** | 1.012 | +1,2 % | -5,8 % | 0 | - | ADA, AVAX, BNB, BTC, ETH, LINK, SOL, XRP |
| 6 | **Drei Märkte halten** (seit 29.12.) | 1.011 | +1,1 % | -1,0 % | 0 | - | BTC, PAXG, QQQ |
| 7 | **Dip-Käufer** | 1.008 | +0,8 % | -0,1 % | 1 | 100 % | nur Bargeld |
| 8 | **Mix-Agent (Krypto + Gold)** (seit 29.12.) | 1.001 | +0,1 % | -0,1 % | 1 | 0 % | ADA, BNB, BTC, ETH, LINK, SOL |
| 9 | **Meme-Jäger** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 10 | **Ichimoku (alter Bot)** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 11 | **Momentum mit Bremse** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 12 | **Momentum mit Bremse, nur große Coins** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 13 | **Gold-Trend-Agent** (seit 29.12.) | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 14 | **Trend-Agent** | 999 | -0,1 % | -1,0 % | 6 | 17 % | ADA, BNB, BTC, ETH, LINK, SOL |
| 15 | **Momentum-Agent** | 999 | -0,1 % | -2,8 % | 0 | - | PEPE |
| 16 | **Kopier-Topf (HLP)** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | HLP |
| 17 | **Zinsen-Agent** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | BTC-ZINS |
| 18 | **Maximum-Bot ohne Hebel** (seit 29.12.) | 996 | -0,4 % | -0,4 % | 0 | - | siehe unten |
| 19 | **Drei-Märkte-Agent** (seit 29.12.) | 993 | -0,7 % | -1,1 % | 0 | - | PAXG, QQQ |
| 20 | **Nur Gold halten** (seit 29.12.) | 993 | -0,7 % | -1,9 % | 0 | - | PAXG |
| 21 | **Maximum-Bot auf Kraken** (seit 29.12.) | 992 | -0,8 % | -0,8 % | 0 | - | siehe unten |
| 22 | **Maximum-Bot** (seit 29.12.) | 989 | -1,1 % | -1,1 % | 0 | - | siehe unten |
| 23 | **Meme-Trend-Agent** | 988 | -1,2 % | -2,2 % | 13 | 8 % | BONK, MEME, PENGU, PEPE, TRUMP, WIF |
| 24 | **Tagesausbruch** | 987 | -1,3 % | -1,9 % | 3 | 33 % | BNB, ETH |
| 25 | **Trend-Agent schnell** | 985 | -1,5 % | -3,4 % | 17 | 6 % | ADA, AVAX, BNB, BTC, ETH, LINK, SOL |
| 26 | **Daytrader** | 945 | -5,5 % | -5,8 % | 6 | 0 % | BTC, PEPE |

![Verlauf](state/chart.svg)

## Was die Agenten tun

- **Trend-Agent** (1d): Große Coins, nur im Aufwärtstrend investiert (4 Durchschnitte), wilde Coins bekommen kleinere Positionen.
- **Momentum-Agent** (1d): Jeden Montag die 3 stärksten Coins (groß + Meme) der letzten 3 Wochen, sonst Bargeld.
- **Meme-Trend-Agent** (1d): Meme-Coins, nur im Aufwärtstrend, nur wenn genug gehandelt wird.
- **Meme-Jäger** (1d): Springt auf Meme-Coins nach +20 % in 7 Tagen, raus wenn der kurze Trend bricht.
- **Daytrader** (1h): Stunden-Ausbrüche mit doppeltem Volumen, Stopp und Nachzieh-Stopp, nach 24 h raus.
- **Kerzen-Agent** (4h): Engulfing- und Hammer-Kerzen (4 h) im Aufwärtstrend, Stopp unter der Kerze, Ziel 2:1.
- **Ichimoku (alter Bot)** (1d): Regel deines alten Bitpanda-Bots: Kurs über der Ichimoku-Wolke.
- **Momentum mit Bremse** (1d): Wie der Momentum-Agent, aber nur solange Bitcoin über seinem 100-Tage-Schnitt liegt, sonst sofort alles in Bargeld.
- **Momentum mit Bremse, nur große Coins** (1d): Wie „Momentum mit Bremse“, aber ohne Meme-Coins (nach dem Test hinzugefügt, deshalb zählt hier vor allem der Live-Verlauf).
- **Trend-Agent schnell** (4h): Trend-Regel auf 4-Stunden-Kerzen (Durchschnitte über 5 bis 40 Tage), reagiert schneller und handelt öfter.
- **Dip-Käufer** (4h): Kauft kurze Rücksetzer im Aufwärtstrend (4 h, RSI(2) unter 10), verkauft nach der Erholung, spätestens nach 2 Tagen.
- **Tagesausbruch** (1h): Daytrading: Kauf über Tageseröffnung + halbe Spanne von gestern, Verkauf immer zum Tagesende.
- **Angst-und-Gier-Agent** (1d): Kauft Bitcoin bei extremer Angst im Markt (Fear-&-Greed-Index unter 25), verkauft bei extremer Gier (über 75).
- **Gold-Trend-Agent** (1d): Nur Gold (PAXG), dieselbe Regel wie der Trend-Agent: investiert, solange der Goldkurs über seinen Durchschnitten liegt.
- **Mix-Agent (Krypto + Gold)** (1d): Halb Trend-Agent, halb Gold-Trend-Agent in einem Konto. Soll weniger schwanken als Krypto allein.
- **Zinsen-Agent** (1d): Kauft Bitcoin und wettet mit einem Future gleich viel dagegen. Der Kurs ist damit egal, übrig bleiben die Zinsen, die Käufer von Futures meistens zahlen. Kleiner, aber ruhiger Ertrag.
- **Drei-Märkte-Agent** (1d): Ein Drittel Gold und ein Drittel US-Technik-Aktien (Nasdaq-100 als Token QQQ) werden gehalten, ein Drittel ist Krypto nach der Regel „Momentum mit Bremse, nur große Coins“. Die drei Märkte bewegen sich meistens unabhängig.
- **Kopier-Topf (HLP)** (1d): Legt alles in den größten Kopier-Topf der Börse Hyperliquid und lässt es dort. Ein Programm handelt für alle Einzahler zusammen.
- **Maximum-Bot** (1d): 12.000 Mini-Strategien stimmen jeden Tag über die 200 meistgehandelten Coins ab und lernen jeden Monat neu dazu. Die besten Coins werden gekauft, bei den schlechtesten wird auf fallende Kurse gewettet, mit 3-fachem Einsatz. Das Ergebnis des Drei-Märkte-Agenten kommt dazu. Höchster Ertrag im Rückblick, aber auch hohes Risiko.
- **Maximum-Bot ohne Hebel** (1d): Dieselben Käufe und Wetten auf fallende Kurse, aber mit einfachem Einsatz und ohne den Drei-Märkte-Agenten.
- **Maximum-Bot auf Kraken** (1d): Der Maximum-Bot mit voller Stufe, aber nur mit den Coins, Kursen und Zinsen, die Kraken Privatkunden in der EU anbietet: 8 statt 15 Coins je Seite, dazu Gold, Nasdaq-100 und große Coins. Auch hier nur Spielgeld.
- **Nur Bitcoin halten** (1d): Vergleich: 100 % Bitcoin, nie verkaufen.
- **Große Coins halten** (1d): Vergleich: 8 große Coins gleich verteilt, monatlich ausgeglichen.
- **Meme-Coins halten** (1d): Vergleich: alle Meme-Coins gleich verteilt, monatlich ausgeglichen.
- **Nur Gold halten** (1d): Vergleich: 100 % Gold (PAXG), nie verkaufen.
- **Drei Märkte halten** (1d): Vergleich: je ein Drittel Bitcoin, Gold und Nasdaq-100, monatlich ausgeglichen.

## Was der Maximum-Bot gerade macht

Abgerechnet bis 2026-12-29. Entschieden wird jeden Vormittag, ausgeführt zum nächsten Tagesschluss (00:00 Uhr UTC). Die Prozente sind der Anteil am Konto beim 3-fachen Einsatz. Je Order werden 0,05 % Gebühr und 0,10 % Schlupf auf den vollen Einsatz abgezogen.

- **Gekauft:** 26 Coins, die größten: TRX 29,7 %, HYPE 15,2 %, CC 14,7 %, BTC 13,0 %, ETH 11,9 %, LTC 8,3 %, VVV 8,1 %, AZTEC 7,7 %
- **Wette auf fallende Kurse:** 28 Coins, die größten: NEAR 16,5 %, FET 16,4 %, WLD 13,5 %, Q 13,5 %, ASTER 9,2 %, MMT 7,9 %, ARIA 7,1 %, SIREN 6,1 %
- **Plan, kaufen:** 26 Coins, die größten: TRX 30,5 %, ETH 15,4 %, BTC 13,3 %, HYPE 12,1 %, CC 11,5 %, VVV 8,5 %, AZTEC 7,9 %, IDOL 6,4 %
- **Plan, auf fallende Kurse wetten:** 31 Coins, die größten: FET 16,8 %, NEAR 16,6 %, WLD 11,0 %, Q 10,3 %, ASTER 9,2 %, BIGTIME 8,7 %, MMT 8,7 %, ARIA 7,1 %

## Was der Maximum-Bot auf Kraken gerade macht

Abgerechnet bis 2026-12-29. Entschieden wird jeden Vormittag, ausgeführt zum nächsten Tagesschluss (00:00 Uhr UTC). Die Prozente sind der Anteil am Konto, PAXG ist Gold und QQQX der Nasdaq-100. Je Order werden 0,05 % Gebühr und 0,10 % Schlupf auf den vollen Einsatz abgezogen.

- **Gekauft:** 17 Coins, die größten: TRX 39,1 %, PAXG 33,3 %, QQQX 33,3 %, HYPE 20,0 %, ETH 19,7 %, BTC 17,1 %, LTC 14,4 %, BONK 10,2 %
- **Wette auf fallende Kurse:** 13 Coins, die größten: NEAR 23,5 %, FET 23,3 %, ASTER 23,2 %, WLD 19,3 %, ETHFI 14,7 %, FIL 9,2 %, EGLD 8,9 %, RIVER 6,4 %
- **Plan, kaufen:** 16 Coins, die größten: TRX 40,5 %, PAXG 33,3 %, QQQX 33,3 %, ETH 20,4 %, BTC 17,7 %, HYPE 16,2 %, LTC 10,9 %, APE 9,5 %
- **Plan, auf fallende Kurse wetten:** 16 Coins, die größten: FET 23,3 %, NEAR 22,9 %, ASTER 22,6 %, WLD 15,0 %, ETHFI 14,7 %, FIL 8,6 %, RIVER 6,2 %, EGLD 5,6 %

## Letzte abgeschlossene Trades

| Ende (UTC) | Agent | Coin | Ergebnis | Grund |
|---|---|---|---:|---|
| 2026-12-31 07:18 | Kerzen-Agent | BTC | +3,9 % | Ziel erreicht |
| 2026-12-30 23:20 | Kerzen-Agent | SOL | -1,9 % | Stopp |
| 2026-12-30 09:52 | Dip-Käufer | ETH | +2,3 % | Erholt (über dem 5er-Schnitt) |
| 2026-12-30 02:13 | Daytrader | TRUMP | -0,4 % | 24 Stunden vorbei |
| 2026-12-30 02:13 | Mix-Agent (Krypto + Gold) | LINK | -2,6 % | Trend 0/4 |
| 2026-12-30 02:13 | Trend-Agent | LINK | -6,9 % | Trend 0/4 |
| 2026-12-29 21:31 | Daytrader | PENGU | -7,4 % | Stopp |
| 2026-12-29 16:22 | Trend-Agent schnell | LINK | -3,4 % | Trend 0/4 |
| 2026-12-29 04:55 | Meme-Trend-Agent | DOGE | -3,3 % | Trend 0/4 |
| 2026-12-29 04:55 | Meme-Trend-Agent | FLOKI | -6,0 % | Trend 0/4 |
| 2026-12-29 04:55 | Trend-Agent | XRP | 0,0 % | Trend 0/4 |
| 2026-12-28 12:25 | Trend-Agent schnell | LINK | -4,7 % | Trend 0/4 |

## Wichtig

- Vergangene und Spielgeld-Ergebnisse sagen nichts Sicheres über die Zukunft voraus.
- Die Vergangenheits-Tests aller Agenten stehen in [RESULTS.md](RESULTS.md).
- Alle Orders: [state/trades.csv](state/trades.csv), Werte je Stunde: [state/equity.csv](state/equity.csv).
