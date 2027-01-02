# Agenten-Liga mit Spielgeld

> **Nur Spielgeld.** Kein Börsenkonto, keine Schlüssel, keine echten Orders. Jeder Agent hat beim Start 1.000 USDT Spielgeld bekommen und handelt nach einer festen Regel. Gebühr 0,15 % + Schlupf 0,10 % pro Order sind eingerechnet.

**Stand:** 2027-01-02 08:30 UTC · **läuft seit:** 12,6 Tagen · **Lauf:** ok · 1 Spielgeld-Orders in diesem Lauf · **Daten:** binance (78), kraken (3), kraken-zinsen (1), hyperliquid (1)

| Platz | Agent | Wert | seit Start | größter Rückgang | Trades | Treffer | hält gerade |
|---:|---|---:|---:|---:|---:|---:|---|
| 1 | **Maximum-Bot** (seit 29.12.) | 1.032 | +3,2 % | -2,2 % | 0 | - | siehe unten |
| 2 | **Kerzen-Agent** | 1.014 | +1,4 % | -4,0 % | 13 | 62 % | nur Bargeld |
| 3 | **Maximum-Bot ohne Hebel** (seit 29.12.) | 1.014 | +1,4 % | -0,7 % | 0 | - | siehe unten |
| 4 | **Dip-Käufer** | 1.004 | +0,4 % | -0,4 % | 1 | 100 % | ETH |
| 5 | **Meme-Jäger** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 6 | **Ichimoku (alter Bot)** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 7 | **Momentum mit Bremse** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 8 | **Momentum mit Bremse, nur große Coins** | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 9 | **Gold-Trend-Agent** (seit 29.12.) | 1.000 | 0,0 % | 0,0 % | 0 | - | nur Bargeld |
| 10 | **Angst-und-Gier-Agent** | 998 | -0,2 % | -8,2 % | 0 | - | BTC |
| 11 | **Nur Bitcoin halten** | 998 | -0,2 % | -8,2 % | 0 | - | BTC |
| 12 | **Kopier-Topf (HLP)** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | HLP |
| 13 | **Zinsen-Agent** (seit 29.12.) | 998 | -0,2 % | -0,2 % | 0 | - | BTC-ZINS |
| 14 | **Mix-Agent (Krypto + Gold)** (seit 29.12.) | 996 | -0,4 % | -0,5 % | 5 | 0 % | BTC, ETH |
| 15 | **Maximum-Bot auf Kraken** (seit 29.12.) | 996 | -0,4 % | -5,6 % | 0 | - | siehe unten |
| 16 | **Trend-Agent** | 989 | -1,1 % | -1,5 % | 10 | 10 % | BTC, ETH |
| 17 | **Nur Gold halten** (seit 29.12.) | 988 | -1,2 % | -1,9 % | 0 | - | PAXG |
| 18 | **Drei-Märkte-Agent** (seit 29.12.) | 982 | -1,8 % | -1,8 % | 0 | - | PAXG, QQQ |
| 19 | **Tagesausbruch** | 974 | -2,6 % | -3,3 % | 5 | 20 % | nur Bargeld |
| 20 | **Drei Märkte halten** (seit 29.12.) | 971 | -2,9 % | -4,0 % | 0 | - | BTC, PAXG, QQQ |
| 21 | **Meme-Trend-Agent** | 966 | -3,4 % | -3,5 % | 16 | 6 % | MEME, PENGU, WIF |
| 22 | **Momentum-Agent** | 954 | -4,6 % | -5,6 % | 0 | - | PEPE |
| 23 | **Trend-Agent schnell** | 938 | -6,2 % | -6,6 % | 25 | 4 % | ETH |
| 24 | **Meme-Coins halten** | 937 | -6,3 % | -8,5 % | 0 | - | 1000SATS, ACT, BOME, BONK, DOGE, DOGS, FLOKI, MEME, NEIRO, PENGU, PEOPLE, PEPE, SHIB, TRUMP, TURBO, WIF |
| 25 | **Große Coins halten** | 937 | -6,3 % | -8,2 % | 0 | - | ADA, AVAX, BNB, BTC, ETH, LINK, SOL, XRP |
| 26 | **Daytrader** | 926 | -7,4 % | -7,4 % | 8 | 0 % | nur Bargeld |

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

Abgerechnet bis 2027-01-01. Entschieden wird jeden Vormittag, ausgeführt zum nächsten Tagesschluss (00:00 Uhr UTC). Die Prozente sind der Anteil am Konto beim 3-fachen Einsatz. Je Order werden 0,05 % Gebühr und 0,10 % Schlupf auf den vollen Einsatz abgezogen.

- **Gekauft:** 26 Coins, die größten: TRX 33,2 %, ETH 16,6 %, BTC 14,4 %, VVV 9,2 %, IDOL 7,3 %, AZTEC 6,8 %, APE 6,3 %, HYPE 6,3 %
- **Wette auf fallende Kurse:** 31 Coins, die größten: FET 16,7 %, NEAR 15,5 %, BIGTIME 14,3 %, ASTER 12,3 %, MMT 9,6 %, TIA 7,9 %, FIL 5,6 %, WLD 5,6 %
- **Plan, kaufen:** 26 Coins, die größten: TRX 34,4 %, ETH 13,6 %, BTC 11,8 %, IDOL 7,8 %, PHAROS 7,1 %, AZTEC 7,1 %, VVV 7,0 %, HYPE 6,8 %
- **Plan, auf fallende Kurse wetten:** 29 Coins, die größten: FET 16,1 %, ASTER 15,3 %, BIGTIME 14,0 %, NEAR 11,9 %, TIA 10,6 %, MMT 7,7 %, GRASS 6,7 %, ICP 6,1 %

## Was der Maximum-Bot auf Kraken gerade macht

Abgerechnet bis 2027-01-01. Entschieden wird jeden Vormittag, ausgeführt zum nächsten Tagesschluss (00:00 Uhr UTC). Die Prozente sind der Anteil am Konto, PAXG ist Gold und QQQX der Nasdaq-100. Je Order werden 0,05 % Gebühr und 0,10 % Schlupf auf den vollen Einsatz abgezogen.

- **Gekauft:** 15 Coins, die größten: TRX 42,1 %, PAXG 33,3 %, QQQX 33,3 %, ETH 21,1 %, BTC 18,3 %, JASMY 12,8 %, NIGHT 12,7 %, HYPE 12,5 %
- **Wette auf fallende Kurse:** 17 Coins, die größten: FET 24,2 %, ASTER 23,0 %, NEAR 22,3 %, TIA 11,9 %, ETHFI 10,0 %, FIL 8,3 %, WLD 7,7 %, RIVER 6,8 %
- **Plan, kaufen:** 13 Coins, die größten: TRX 42,8 %, PAXG 33,3 %, QQQX 33,3 %, ETH 21,3 %, BTC 18,5 %, NIGHT 16,0 %, HYPE 12,8 %, WLFI 11,2 %
- **Plan, auf fallende Kurse wetten:** 16 Coins, die größten: FET 24,0 %, ASTER 22,8 %, NEAR 17,8 %, TIA 15,7 %, GRASS 9,9 %, ICP 9,0 %, FIL 8,3 %, TAO 7,9 %

## Letzte abgeschlossene Trades

| Ende (UTC) | Agent | Coin | Ergebnis | Grund |
|---|---|---|---:|---|
| 2027-01-02 01:38 | Kerzen-Agent | BNB | -4,5 % | Stopp |
| 2027-01-02 01:38 | Kerzen-Agent | SOL | -5,2 % | Zeit vorbei |
| 2027-01-02 01:38 | Meme-Trend-Agent | PEPE | -6,3 % | Trend 0/4 |
| 2027-01-02 01:38 | Mix-Agent (Krypto + Gold) | SOL | -3,9 % | Trend 0/4 |
| 2027-01-02 01:38 | Mix-Agent (Krypto + Gold) | BNB | -3,7 % | Trend 0/4 |
| 2027-01-02 01:38 | Trend-Agent | BNB | -2,4 % | Trend 0/4 |
| 2027-01-02 01:38 | Trend-Agent | SOL | -2,9 % | Trend 0/4 |
| 2027-01-02 01:38 | Trend-Agent schnell | ADA | -6,6 % | Trend 0/4 |
| 2027-01-02 01:38 | Trend-Agent schnell | AVAX | -6,2 % | Trend 0/4 |
| 2027-01-02 01:38 | Trend-Agent schnell | BNB | -1,1 % | Trend 0/4 |
| 2027-01-02 01:38 | Trend-Agent schnell | BTC | -2,0 % | Trend 0/4 |
| 2027-01-02 01:38 | Trend-Agent schnell | SOL | -2,4 % | Trend 0/4 |

## Wichtig

- Vergangene und Spielgeld-Ergebnisse sagen nichts Sicheres über die Zukunft voraus.
- Die Vergangenheits-Tests aller Agenten stehen in [RESULTS.md](RESULTS.md).
- Alle Orders: [state/trades.csv](state/trades.csv), Werte je Stunde: [state/equity.csv](state/equity.csv).
