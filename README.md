# Agenten-Liga mit Spielgeld

> **Nur Spielgeld.** Kein Börsenkonto, keine Schlüssel, keine echten Orders. Jeder Agent hat beim Start 1.000 USDT Spielgeld bekommen und handelt nach einer festen Regel. Gebühr 0,15 % + Schlupf 0,10 % pro Order sind eingerechnet.

**Stand:** 2026-12-29 14:36 UTC · **läuft seit:** 8,9 Tagen · **Lauf:** ok · 6 Spielgeld-Orders in diesem Lauf · **Daten:** binance (78), kraken (3), kraken-zinsen (1), hyperliquid (1)

| Platz | Agent | Wert | seit Start | größter Rückgang | Trades | Treffer | hält gerade |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | **Kerzen-Agent** | 1.040 | +4,0 % | -1,7 % | 9 | 78 % | nur Bargeld |
| 2 | **Angst-und-Gier-Agent** | 1.030 | +3,0 % | -4,3 % | 0 | - | BTC |
| 3 | **Nur Bitcoin halten** | 1.030 | +3,0 % | -4,3 % | 0 | - | BTC |
| 4 | **Meme-Jäger** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 5 | **Ichimoku (alter Bot)** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 6 | **Momentum mit Bremse** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 7 | **Momentum mit Bremse, nur große Coins** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 8 | **Dip-Käufer** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 9 | **Gold-Trend-Agent** (seit 29.12.) | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 10 | **Mix-Agent (Krypto + Gold)** (seit 29.12.) | 1.000 | 0,0 % | 0,0 % | 0 | - | BNB, BTC, ETH, LINK, SOL |
| 11 | **Drei-Märkte-Agent** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | PAXG, QQQ |
| 12 | **Zinsen-Agent** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | BTC-ZINS |
| 13 | **Kopier-Topf (HLP)** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | HLP |
| 14 | **Drei Märkte halten** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | BTC, PAXG, QQQ |
| 15 | **Nur Gold halten** (seit 29.12.) | 997 | -0,3 % | -0,3 % | 0 | - | PAXG |
| 16 | **Trend-Agent** | 996 | -0,4 % | -1,0 % | 5 | 20 % | BNB, BTC, ETH, LINK, SOL |
| 17 | **Tagesausbruch** | 988 | -1,2 % | -1,8 % | 3 | 33 % | nur Bargeld |
| 18 | **Momentum-Agent** | 986 | -1,4 % | -2,8 % | 0 | - | PEPE |
| 19 | **Meme-Trend-Agent** | 981 | -1,9 % | -2,2 % | 13 | 8 % | MEME, PEPE, TRUMP |
| 20 | **Große Coins halten** | 974 | -2,6 % | -5,8 % | 0 | - | ADA, AVAX, BNB, BTC, ETH, LINK, SOL, XRP |
| 21 | **Meme-Coins halten** | 974 | -2,6 % | -6,2 % | 0 | - | 1000SATS, ACT, BOME, BONK, DOGE, DOGS, FLOKI, MEME, NEIRO, PENGU, PEOPLE, PEPE, SHIB, TRUMP, TURBO, WIF |
| 22 | **Trend-Agent schnell** | 971 | -2,9 % | -3,2 % | 16 | 6 % | BNB, BTC, ETH, LINK, SOL |
| 23 | **Daytrader** | 960 | -4,0 % | -4,0 % | 4 | 0 % | PENGU, TRUMP |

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
- **Nur Bitcoin halten** (1d): Vergleich: 100 % Bitcoin, nie verkaufen.
- **Große Coins halten** (1d): Vergleich: 8 große Coins gleich verteilt, monatlich ausgeglichen.
- **Meme-Coins halten** (1d): Vergleich: alle Meme-Coins gleich verteilt, monatlich ausgeglichen.
- **Nur Gold halten** (1d): Vergleich: 100 % Gold (PAXG), nie verkaufen.
- **Drei Märkte halten** (1d): Vergleich: je ein Drittel Bitcoin, Gold und Nasdaq-100, monatlich ausgeglichen.

## Letzte abgeschlossene Trades

| Ende (UTC) | Agent | Coin | Ergebnis | Grund |
|---|---|---|---:|---|
| 2026-12-29 04:55 | Meme-Trend-Agent | DOGE | -3,3 % | Trend 0/4 |
| 2026-12-29 04:55 | Meme-Trend-Agent | FLOKI | -6,0 % | Trend 0/4 |
| 2026-12-29 04:55 | Trend-Agent | XRP | 0,0 % | Trend 0/4 |
| 2026-12-28 12:25 | Trend-Agent schnell | LINK | -4,7 % | Trend 0/4 |
| 2026-12-28 12:25 | Trend-Agent schnell | XRP | -1,1 % | Trend 0/4 |
| 2026-12-28 03:17 | Tagesausbruch | BTC | -3,8 % | Tagesende |
| 2026-12-28 03:17 | Tagesausbruch | ETH | -3,5 % | Tagesende |
| 2026-12-28 03:17 | Meme-Trend-Agent | BONK | -5,5 % | Trend 0/4 |
| 2026-12-28 03:17 | Meme-Trend-Agent | PENGU | -1,6 % | Trend 0/4 |
| 2026-12-28 03:17 | Meme-Trend-Agent | PEPE | -6,3 % | Trend 0/4 |
| 2026-12-28 03:17 | Trend-Agent | ADA | -3,5 % | Trend 0/4 |
| 2026-12-28 03:17 | Trend-Agent schnell | AVAX | -2,3 % | Trend 0/4 |

## Wichtig

- Vergangene und Spielgeld-Ergebnisse sagen nichts Sicheres über die Zukunft voraus.
- Die Vergangenheits-Tests aller Agenten stehen in [RESULTS.md](RESULTS.md).
- Alle Orders: [state/trades.csv](state/trades.csv), Werte je Stunde: [state/equity.csv](state/equity.csv).
