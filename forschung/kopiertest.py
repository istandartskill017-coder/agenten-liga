"""Runde 3: Bringt Copy-Trading etwas? Jeden Monat die besten Haendler der Vergangenheit kopieren, was passiert danach?

Daten: oeffentliche Konten der Boerse Hyperliquid (dort kann jeder jedes Konto sehen). Zufalls-Stichprobe aus allen Konten
mit mindestens 1 Mio. $ Umsatz, NICHT nach Erfolg ausgesucht, Pleite-Konten sind also dabei.
Rendite zwischen zwei Messpunkten = Gewinn / (Kontostand vorher + halbe Einzahlung). Kopier-Kosten, Verzoegerung und
Schlupf sind nicht abgezogen, echte Kopierer schneiden also schlechter ab.

Aufruf im Hauptordner:  python -m forschung.kopiertest laden   (rund 30 Minuten, darf unterbrochen werden)
                        python -m forschung.kopiertest
"""
import bisect
import calendar
import json
import os
import random
import statistics as st
import sys
import time
import urllib.request

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache", "copy")
HIST, BOARD = os.path.join(DIR, "hist.jsonl"), os.path.join(DIR, "leaderboard.json")
DAY, SAMPLE, MIN_VOLUME = 86_400_000, 1600, 1e6
MONTHS = [f"{y}-{m:02d}-28" for y in (2025, 2026) for m in range(1, 13) if "2025-06" <= f"{y}-{m:02d}" <= "2026-11"]


def get(url, body=None):
    req = urllib.request.Request(url, data=body and json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "paper-research/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def download():
    os.makedirs(DIR, exist_ok=True)
    if not os.path.exists(BOARD):
        with open(BOARD, "w", encoding="utf-8") as f:
            json.dump(get("https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"), f)
    rows = json.load(open(BOARD, encoding="utf-8"))["leaderboardRows"]
    want = [r["ethAddress"] for r in rows if float(dict(r["windowPerformances"])["allTime"]["vlm"]) >= MIN_VOLUME]
    random.Random(42).shuffle(want)                          # fester Startwert: immer dieselbe Stichprobe
    want = want[:SAMPLE]
    done = {json.loads(x)["a"] for x in open(HIST, encoding="utf-8")} if os.path.exists(HIST) else set()
    with open(HIST, "a", encoding="utf-8") as f:
        for a in want:
            if a in done:
                continue
            t0 = time.time()
            try:
                f.write(json.dumps({"a": a, "all": dict(get("https://api.hyperliquid.xyz/info", {"type": "portfolio", "user": a}))["allTime"]}) + "\n")
                f.flush()
            except OSError as e:
                print("uebersprungen:", e)
                time.sleep(5)
            time.sleep(max(0, 1.05 - (time.time() - t0)))     # erlaubtes Tempo der Boerse einhalten


def accounts():
    """[(Zeiten, Kontostaende, Rendite je Abschnitt)]"""
    out = []
    for line in open(HIST, encoding="utf-8"):
        h = json.loads(line)["all"]
        T, A = [int(t) for t, _ in h["accountValueHistory"]], [float(v) for _, v in h["accountValueHistory"]]
        P, r = [float(v) for _, v in h["pnlHistory"]], [0.0]
        if len(T) < 3 or len(T) != len(P):
            continue
        for k in range(1, len(T)):
            gain = P[k] - P[k - 1]
            base = A[k - 1] + 0.5 * max(A[k] - A[k - 1] - gain, 0.0)
            r.append(0.0 if gain == 0 else max(-1.0, gain / max(base, abs(gain) if gain < 0 else 0.0, 100.0)))
        out.append((T, A, r))
    return out


def chain(acc, t0, t1):
    """Verkettete Rendite zwischen zwei Zeitpunkten, dazu die einzelnen Abschnitte."""
    T, _, r = acc
    i, j = bisect.bisect_right(T, t0) - 1, bisect.bisect_right(T, t1) - 1
    part, g = r[i + 1:j + 1], 1.0
    for x in part:
        g *= 1 + x
    return g - 1, part


def by_return(past, parts):
    return past


def by_steadiness(past, parts):
    """Gleichmaessig gut: mittlerer Gewinn im Verhaeltnis zur Schwankung (wie die Sharpe-Zahl)."""
    return st.mean(parts) / (st.pstdev(parts) + 0.01) if len(parts) >= 5 else -9


def study(accs, look, rank, share=0.10, min_equity=1000.0):
    prev, after, every, curve, worst = [], [], [], 1.0, 0.0
    crowd, months, picked = 1.0, [], 0
    for m in MONTHS:
        t = calendar.timegm(time.strptime(m, "%Y-%m-%d")) * 1000
        c = []
        for a in accs:
            i = bisect.bisect_right(a[0], t) - 1
            if i < 1 or a[1][i] < min_equity or a[0][0] > t - look * DAY or t - a[0][i] > 20 * DAY:
                continue
            past, parts = chain(a, t - look * DAY, t)
            if not any(parts):                       # hat im Zeitraum gar nicht gehandelt
                continue
            c.append((rank(past, parts), past, chain(a, t, t + 30 * DAY)[0]))
        if len(c) < 30:
            continue
        c.sort(key=lambda x: -x[0])
        top = c[:max(5, round(len(c) * share))]
        mean = sum(min(x[2], 3.0) for x in top) / len(top)      # einzelne Ausreisser bei +300 % gekappt
        curve *= 1 + mean
        crowd *= 1 + sum(min(x[2], 3.0) for x in c) / len(c)
        prev += [x[1] for x in top]
        after += [x[2] for x in top]
        every += [x[2] for x in c]
        months.append(mean)
        picked = len(top)
    return {"months": len(months), "picked": picked, "observations": len(after), "before_median": st.median(prev),
            "after_median": st.median(after), "after_plus": sum(x > 0 for x in after) / len(after),
            "after_halved": sum(x < -0.5 for x in after) / len(after), "all_median": st.median(every),
            "all_plus": sum(x > 0 for x in every) / len(every), "all_halved": sum(x < -0.5 for x in every) / len(every),
            "copy_1000": 1000 * curve, "crowd_1000": 1000 * crowd,
            "worst_month": min(months), "plus_months": sum(x > 0 for x in months)}


def main():
    accs, out = accounts(), {}
    print(len(accs), "Konten in der Stichprobe")
    for label, look, rank in (("Beste 10 % der letzten 30 Tage", 30, by_return), ("Beste 10 % der letzten 90 Tage", 90, by_return),
                              ("Gleichmaessigste 10 % der letzten 180 Tage", 180, by_steadiness)):
        for eq in (1000.0, 10_000.0):
            r = study(accs, look, rank, min_equity=eq)
            out[f"{label}|{eq:.0f}"] = r
            print(f"{label}, ab {eq:,.0f} $ Kontostand: {r['months']} Monate, zuletzt {r['picked']} kopiert, {r['observations']} Faelle\n"
                  f"   davor {r['before_median']:+.0%} | Monat danach {r['after_median']:+.1%}, im Plus {r['after_plus']:.0%}, halbiert {r['after_halved']:.0%} "
                  f"(alle Konten {r['all_median']:+.1%}, {r['all_plus']:.0%}, {r['all_halved']:.0%})\n"
                  f"   jeden Monat kopiert: 1.000 -> {r['copy_1000']:,.0f} (alle Konten 1.000 -> {r['crowd_1000']:,.0f}), "
                  f"schlechtester Monat {r['worst_month']:+.0%}, Monate im Plus {r['plus_months']}/{r['months']}")
    with open(os.path.join(DIR, "ergebnis.json"), "w", encoding="utf-8") as f:
        json.dump({"accounts": len(accs), "studies": out}, f)


if __name__ == "__main__":
    download() if sys.argv[1:] == ["laden"] else main()
