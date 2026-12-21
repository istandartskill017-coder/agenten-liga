# Agenten-Liga mit Spielgeld

> **Nur Spielgeld.** Kein Börsenkonto, keine Schlüssel, keine echten Orders. Jeder Agent hat beim Start 1.000 USDT Spielgeld bekommen und handelt nach einer festen Regel. Gebühr 0,15 % + Schlupf 0,10 % pro Order sind eingerechnet.

**Stand:** 2026-12-21 18:11 UTC · **läuft seit:** 1,0 Tagen · **Lauf:** ok · 6 Spielgeld-Orders in diesem Lauf · **Daten:** binance (75)

| Platz | Agent | Wert | seit Start | größter Rückgang | Trades | Treffer | hält gerade |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | **Momentum-Agent** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 2 | **Meme-Jäger** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 3 | **Daytrader** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 4 | **Ichimoku (alter Bot)** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 5 | **Momentum mit Bremse** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 6 | **Momentum mit Bremse, nur große Coins** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 7 | **Dip-Käufer** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 8 | **Tagesausbruch** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 9 | **Kerzen-Agent** | 998 | -0,2 % | -0,2 % | 0 | - | DOGE, SOL |
| 10 | **Trend-Agent** | 995 | -0,5 % | -0,5 % | 0 | - | ADA, AVAX, ETH, LINK |
| 11 | **Meme-Trend-Agent** | 984 | -1,6 % | -1,6 % | 1 | 0 % | BONK, DOGE, FLOKI, PENGU, PEPE, SHIB, WIF |
| 12 | **Trend-Agent schnell** | 978 | -2,2 % | -2,4 % | 4 | 0 % | ADA, ETH, LINK, SOL |
| 13 | **Angst-und-Gier-Agent** | 957 | -4,3 % | -4,3 % | 0 | - | BTC |
| 14 | **Nur Bitcoin halten** | 957 | -4,3 % | -4,3 % | 0 | - | BTC |
| 15 | **Große Coins halten** | 956 | -4,4 % | -4,7 % | 0 | - | ADA, AVAX, BNB, BTC, ETH, LINK, SOL, XRP |
| 16 | **Meme-Coins halten** | 955 | -4,5 % | -4,9 % | 0 | - | 1000SATS, ACT, BOME, BONK, DOGE, DOGS, FLOKI, MEME, NEIRO, PENGU, PEOPLE, PEPE, SHIB, TRUMP, TURBO, WIF |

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
- **Nur Bitcoin halten** (1d): Vergleich: 100 % Bitcoin, nie verkaufen.
- **Große Coins halten** (1d): Vergleich: 8 große Coins gleich verteilt, monatlich ausgeglichen.
- **Meme-Coins halten** (1d): Vergleich: alle Meme-Coins gleich verteilt, monatlich ausgeglichen.

## Letzte abgeschlossene Trades

| Ende (UTC) | Agent | Coin | Ergebnis | Grund |
|---|---|---|---:|---|
| 2026-12-21 18:11 | Trend-Agent schnell | AVAX | -3,8 % | Trend 0/4 |
| 2026-12-21 18:11 | Trend-Agent schnell | BNB | -3,4 % | Trend 0/4 |
| 2026-12-21 07:51 | Trend-Agent schnell | BTC | -2,4 % | Trend 0/4 |
| 2026-12-21 07:51 | Trend-Agent schnell | XRP | -2,3 % | Trend 0/4 |
| 2026-12-21 01:32 | Meme-Trend-Agent | TRUMP | -1,3 % | Trend 0/4 |

## Wichtig

- Vergangene und Spielgeld-Ergebnisse sagen nichts Sicheres über die Zukunft voraus.
- Die Vergangenheits-Tests aller Agenten stehen in [RESULTS.md](RESULTS.md).
- Alle Orders: [state/trades.csv](state/trades.csv), Werte je Stunde: [state/equity.csv](state/equity.csv).
