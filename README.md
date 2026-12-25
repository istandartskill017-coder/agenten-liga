# Agenten-Liga mit Spielgeld

> **Nur Spielgeld.** Kein Börsenkonto, keine Schlüssel, keine echten Orders. Jeder Agent hat beim Start 1.000 USDT Spielgeld bekommen und handelt nach einer festen Regel. Gebühr 0,15 % + Schlupf 0,10 % pro Order sind eingerechnet.

**Stand:** 2026-12-25 06:56 UTC · **läuft seit:** 4,6 Tagen · **Lauf:** ok · 6 Spielgeld-Orders in diesem Lauf · **Daten:** binance (75)

| Platz | Agent | Wert | seit Start | größter Rückgang | Trades | Treffer | hält gerade |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | **Angst-und-Gier-Agent** | 1.060 | +6,0 % | -4,3 % | 0 | - | BTC |
| 2 | **Nur Bitcoin halten** | 1.060 | +6,0 % | -4,3 % | 0 | - | BTC |
| 3 | **Kerzen-Agent** | 1.052 | +5,2 % | -1,6 % | 6 | 100 % | nur Bargeld |
| 4 | **Große Coins halten** | 1.021 | +2,1 % | -5,8 % | 0 | - | ADA, AVAX, BNB, BTC, ETH, LINK, SOL, XRP |
| 5 | **Meme-Coins halten** | 1.011 | +1,1 % | -6,2 % | 0 | - | 1000SATS, ACT, BOME, BONK, DOGE, DOGS, FLOKI, MEME, NEIRO, PENGU, PEOPLE, PEPE, SHIB, TRUMP, TURBO, WIF |
| 6 | **Tagesausbruch** | 1.006 | +0,6 % | -0,1 % | 1 | 100 % | nur Bargeld |
| 7 | **Trend-Agent** | 1.004 | +0,4 % | -0,6 % | 2 | 0 % | ADA, AVAX, BNB, BTC, ETH, LINK, SOL, XRP |
| 8 | **Trend-Agent schnell** | 1.004 | +0,4 % | -2,6 % | 9 | 11 % | ADA, AVAX, BNB, BTC, ETH, LINK, SOL, XRP |
| 9 | **Meme-Jäger** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 10 | **Ichimoku (alter Bot)** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 11 | **Momentum mit Bremse** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 12 | **Momentum mit Bremse, nur große Coins** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 13 | **Dip-Käufer** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 14 | **Momentum-Agent** | 999 | -0,1 % | -1,7 % | 0 | - | PEPE |
| 15 | **Meme-Trend-Agent** | 995 | -0,5 % | -1,8 % | 5 | 0 % | BONK, DOGE, FLOKI, MEME, PENGU, PEPE, SHIB, TRUMP, WIF |
| 16 | **Daytrader** | 976 | -2,4 % | -2,4 % | 3 | 0 % | nur Bargeld |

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
| 2026-12-25 06:56 | Kerzen-Agent | ADA | +3,9 % | Zeit vorbei |
| 2026-12-25 06:56 | Tagesausbruch | BTC | +2,5 % | Tagesende |
| 2026-12-24 19:14 | Kerzen-Agent | LINK | +1,6 % | Ziel erreicht |
| 2026-12-24 19:14 | Kerzen-Agent | XRP | +3,4 % | Ziel erreicht |
| 2026-12-24 03:41 | Meme-Trend-Agent | SHIB | -0,8 % | Trend 0/4 |
| 2026-12-23 23:29 | Daytrader | BTC | -0,5 % | 24 Stunden vorbei |
| 2026-12-23 18:12 | Daytrader | DOGE | -3,1 % | Stopp |
| 2026-12-23 18:12 | Trend-Agent schnell | ADA | -0,4 % | Trend 0/4 |
| 2026-12-23 18:12 | Trend-Agent schnell | XRP | -0,5 % | Trend 0/4 |
| 2026-12-23 10:52 | Trend-Agent schnell | AVAX | -1,0 % | Trend 0/4 |
| 2026-12-23 02:54 | Kerzen-Agent | BNB | +2,3 % | Ziel erreicht |
| 2026-12-23 02:54 | Kerzen-Agent | DOGE | +4,1 % | Ziel erreicht |

## Wichtig

- Vergangene und Spielgeld-Ergebnisse sagen nichts Sicheres über die Zukunft voraus.
- Die Vergangenheits-Tests aller Agenten stehen in [RESULTS.md](RESULTS.md).
- Alle Orders: [state/trades.csv](state/trades.csv), Werte je Stunde: [state/equity.csv](state/equity.csv).
