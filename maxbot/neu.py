"""Gibt es einen neuen Tag fuer den Maximum-Bot? Laeuft ohne Zusatzpakete und sagt der Cloud, ob sich das Rechnen lohnt."""
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KONTEN = [os.path.join(ROOT, "state", n) for n in ("maxbot.json", "maxbot_kraken.json")]
URL = "https://data.binance.vision/data/futures/um/daily/klines/BTCUSDT/1d/BTCUSDT-1d-{}.zip"


def fertig(konten=KONTEN):
    """Bis zu welchem Tag alle Konten abgerechnet sind. None, solange eines davon noch fehlt."""
    tage = [""] * len(konten)
    for k, p in enumerate(konten):
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                tage[k] = json.load(f)["tag"]
    return min(tage) or None


def online(day):
    try:
        req = urllib.request.Request(URL.format(day), method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        return urllib.request.urlopen(req, timeout=20).status == 200
    except urllib.error.HTTPError:
        return False


def newer(done, now=None, check=online):
    """Neuester Tag mit Datei, falls er noch nicht abgerechnet ist, sonst None."""
    now = now or time.time()
    for back in (1, 2, 3):
        day = time.strftime("%Y-%m-%d", time.gmtime(now - back * 86_400))
        if done and day <= done:
            return None
        if check(day):
            return day
    return None


if __name__ == "__main__":
    done = fertig()
    try:
        day = newer(done)
    except OSError as e:                                          # nicht erreichbar: der naechste Lauf versucht es wieder
        print("Datenquelle nicht erreichbar:", e)
        day = None
    print("abgerechnet bis", done, "| neu:", day)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"neu={day or ''}\n")
    sys.exit(0)
