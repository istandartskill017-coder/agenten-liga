"""Tests fuer den Maximum-Bot (ohne Internet). Brauchen numpy und pandas, sonst werden sie uebersprungen."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from maxbot import neu  # noqa: E402

try:
    import numpy as np
    import pandas  # noqa: F401
    from maxbot import daten, gehirn, kern, kraken, kraken_liga
except ImportError:
    np = None

DAY = 86_400_000


def market(days=420, coins=50, seed=1):
    """Erfundener Markt: Kurse, Umsatz, Kaeufer-Anteil und Zinsen. Ein Coin stirbt, einer kommt spaeter dazu."""
    rnd = np.random.default_rng(seed)
    step = rnd.normal(0, 0.04, (days, coins)) + rnd.normal(0, 0.02, (days, 1))
    C = 10 * np.exp(np.cumsum(step, 0))
    O = np.vstack([C[:1], C[:-1]])
    H, L = np.maximum(O, C) * (1 + rnd.random(C.shape) * 0.02), np.minimum(O, C) * (1 - rnd.random(C.shape) * 0.02)
    Q = np.exp(rnd.normal(17, 0.5, C.shape))
    A = np.stack([O, H, L, C, Q, Q * rnd.uniform(0.4, 0.6, C.shape), rnd.normal(0, 3e-4, C.shape)])
    A[:, 300:, 3] = np.nan
    A[:, :200, 4] = np.nan
    names = ["BTCUSDT"] + [f"C{k}USDT" for k in range(1, coins)]
    T = np.arange(days) * DAY + daten.day_ms("2020-01-01")
    return T, names, A, {n: True for n in names}


class Neu(unittest.TestCase):
    now = 1_798_550_000                                           # 29.12.2026 vormittags

    def test_reports_only_days_that_are_online_and_not_yet_settled(self):
        self.assertEqual(neu.newer("2026-12-27", self.now, lambda d: True), "2026-12-28")
        self.assertIsNone(neu.newer("2026-12-28", self.now, lambda d: True))
        self.assertIsNone(neu.newer("2026-12-27", self.now, lambda d: d <= "2026-12-27"))
        self.assertEqual(neu.newer("2026-12-25", self.now, lambda d: d <= "2026-12-27"), "2026-12-27")
        self.assertEqual(neu.newer(None, self.now, lambda d: True), "2026-12-28")


@unittest.skipUnless(np, "numpy und pandas fehlen")
class Kern(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.alt = kern.MINI, kern.MODELLE
        kern.MINI, kern.MODELLE = 200, ((40, 3, 0), (30, 3, 1))
        cls.T, cls.names, cls.A, cls.coins = market()
        cls.D = kern.bereit(cls.T, cls.names, cls.A, cls.coins)
        cls.coefs = gehirn.lernen(cls.D, "2020-12", say=lambda *a: None)

    @classmethod
    def tearDownClass(cls):
        kern.MINI, kern.MODELLE = cls.alt

    def test_knows_nothing_about_the_future(self):
        """Werden alle spaeteren Tage geloescht, bleibt die Entscheidung gleich."""
        for t in (350, 380):
            D = kern.bereit(self.T[:t + 1], self.names, self.A[:, :t + 1], self.coins)
            a = kern.tagesdepot(self.D, [t], kern.meinung(self.D, [t], self.coefs))[0]
            b = kern.tagesdepot(D, [t], kern.meinung(D, [t], self.coefs))[0]
            self.assertEqual(self.D.syms, D.syms)
            np.testing.assert_allclose(a, b, atol=1e-9)

    def test_learning_uses_only_finished_days(self):
        """Alles ab dem ersten Tag des Monats geaendert: Das gelernte Modell bleibt dasselbe."""
        first = next(t for t in range(len(self.T)) if gehirn.monat(self.D, t) == "2020-12")
        A = self.A.copy()
        A[:4, first + 1:] *= np.exp(np.cumsum(np.random.default_rng(9).normal(0, 0.1, A[0, first + 1:].shape), 0))
        D = kern.bereit(self.T, self.names, A, self.coins)
        np.testing.assert_allclose(self.coefs, gehirn.lernen(D, "2020-12", say=lambda *a: None), atol=1e-6)

    def test_portfolio_is_balanced(self):
        days = list(range(340, 400))
        W = kern.tagesdepot(self.D, days, kern.meinung(self.D, days, self.coefs), 10)
        np.testing.assert_allclose(W.sum(1), 0, atol=1e-9)
        np.testing.assert_allclose(np.abs(W).sum(1), 1, atol=1e-9)
        self.assertTrue(((W > 0).sum(1) == 10).all() and ((W < 0).sum(1) == 10).all())
        dead = self.D.syms.index("C3USDT")
        self.assertTrue((W[:, dead] == 0).all())                  # geloeschter Coin wird nie gehandelt

    def test_a_long_break_makes_a_new_coin(self):
        A = self.A.copy()
        A[:, 100:104, 7] = np.nan                                 # 4 Tage weg: neuer Coin
        A[:, 100:102, 8] = np.nan                                 # 2 Tage weg: derselbe Coin
        syms, B = kern.leben(self.T, self.names, A, self.coins)
        self.assertEqual((syms.count("C7USDT"), syms.count("C8USDT")), (2, 1))
        k = syms.index("C8USDT")
        self.assertEqual(B[3, 100, k], B[3, 99, k])

    def test_stocks_and_unknown_symbols_are_left_out(self):
        known = daten.classify(["NEUUSDT", "AAPLUSDT", "WASUSDT", "1000CATUSDT"], {}, ({"NEU", "CAT"}, {"AAPL", "CAT"}))
        self.assertEqual(known, {"NEUUSDT": True, "AAPLUSDT": False})
        self.assertEqual(daten.wanted(["a/NEUUSDT/", "a/AAPLUSDT/", "a/BTCUSDC/", "a/WASUSDT/"], known), ["NEUUSDT", "WASUSDT"])
        syms, _ = kern.leben(self.T, self.names, self.A, {**self.coins, "C9USDT": False})
        self.assertNotIn("C9USDT", syms)

    def test_rate_estimate(self):
        hours = lambda p: [[0, p, p, p, p]] * 24
        self.assertAlmostEqual(daten.rate_from_premium(hours(0.0)), 0.0003)
        self.assertAlmostEqual(daten.rate_from_premium(hours(0.01)), 3 * 0.0095)
        self.assertAlmostEqual(daten.rate_from_premium(hours(-0.01)), -3 * 0.0095)


@unittest.skipUnless(np, "numpy und pandas fehlen")
class Abrechnung(unittest.TestCase):
    def setUp(self):
        T, self.names, self.A, coins = market(120, 20)
        self.D = kern.bereit(T, self.names, self.A, coins)
        self.t = 100
        self.Z = {"tag": daten.day_text(self.D.T[self.t - 1]), "wert1": 1.0, "wert3": 1.0, "haelt": {}, "ziele": [], "depots": {},
                  "verlauf": [], "drei": 1000.0, "pleite": None, "seit": None}

    def close(self, t):
        return int(self.D.T[t]) + DAY

    def test_only_decisions_made_before_the_close_are_executed(self):
        w = {"BTCUSDT": 0.5, "C1USDT": -0.5}
        late = [{"gemacht": self.close(self.t) + 1, "tag": "x", "w": w}]
        Z = gehirn.abrechnen(json.loads(json.dumps(dict(self.Z, ziele=late))), self.D, self.t)
        self.assertEqual((Z["haelt"], Z["wert1"], len(Z["ziele"])), ({}, 1.0, 1))
        Z = gehirn.abrechnen(Z, self.D, self.t + 1)
        self.assertEqual(Z["haelt"], w)
        self.assertAlmostEqual(Z["wert1"], 1 - kern.KOSTEN)       # Einstieg kostet, verdient wird erst ab dem naechsten Tag

    def test_profit_interest_and_leverage(self):
        w, t, C, F = {"BTCUSDT": 0.5, "C1USDT": -0.5}, self.t, self.A[3], self.A[6]
        Z = gehirn.abrechnen(dict(self.Z, haelt=dict(w)), self.D, t, drei=0.01)
        r = sum(x * (C[t, j] / C[t - 1, j] - 1 - F[t, j]) for x, j in ((0.5, 0), (-0.5, 1)))      # Verkaeufer bekommen den Zins
        self.assertAlmostEqual(Z["wert1"], 1 + r, places=9)
        self.assertAlmostEqual(Z["wert3"], 1 + 3 * r + 0.01, places=9)

    def test_a_dead_coin_does_not_stop_the_bot(self):
        Z = gehirn.abrechnen(dict(self.Z, haelt={"WEGUSDT": 0.5, "C1USDT": -0.5}), self.D, self.t)
        self.assertNotIn("WEGUSDT", Z["haelt"])

    def test_account_can_go_bust(self):
        self.assertEqual(kern.konto_tag(-0.86, 0.0, 3), -1.0)     # nur noch 14 % uebrig: Boerse schliesst alles
        self.assertEqual(kern.konto_tag(-0.10, -0.60, 3), -1.0)   # am Abend halb so schlimm, unterwegs aber zu tief
        self.assertEqual(kern.konto_tag(-0.10, -0.20, 3), -0.10)

    def test_many_small_steps_equal_the_backtest(self):
        """Tag fuer Tag fortgeschrieben kommt dasselbe heraus wie in einem Zug gerechnet."""
        rng, D = np.random.default_rng(3), self.D
        W = np.zeros((len(D.T), len(D.syms)))
        for t in range(40, len(D.T)):
            k = rng.permutation(len(D.syms))[:6]
            k = k[D.live[t, k]]
            W[t, k] = rng.uniform(-0.2, 0.2, len(k))
        Z = dict(self.Z, tag=daten.day_text(D.T[39]))
        for t in range(40, len(D.T) - 1):
            Z["ziele"].append({"gemacht": self.close(t) - 1, "tag": "", "w": {D.syms[j]: W[t, j] for j in np.flatnonzero(W[t])}})
            Z = gehirn.abrechnen(Z, D, t)
        i, j = 40, len(D.T) - 1
        prev = np.vstack([np.zeros((1, W.shape[1])), W[i:j - 1] * (1 + D.nxt[i:j - 1])])
        cost = kern.KOSTEN * np.abs(W[i:j] - prev).sum(1)
        x = (W[i:j - 1] * D.tr[i:j - 1]).sum(1)
        want = np.prod(1 + np.concatenate([[0], x]) - cost)
        self.assertAlmostEqual(Z["wert1"], want, delta=2e-4)      # Gewichte werden auf 6 Stellen gerundet gespeichert

    def test_every_day_belongs_to_exactly_one_period(self):
        """Der 1. Jaenner 2025 fehlte einmal im Rueckblick: Er fiel genau zwischen die zwei Zeitraeume."""
        from forschung.maxbot_test import lauf
        D, day = self.D, lambda t: daten.day_text(self.D.T[t])
        W = np.where(D.live, 0.01, 0)
        (x, t1), (_, t2) = lauf(D, W, day(50), day(70)), lauf(D, W, day(70), day(90))
        self.assertEqual(np.concatenate([t1, t2]).tolist(), D.T[50:90].tolist())
        self.assertAlmostEqual(x[0], (W[49] * D.tr[49]).sum() - kern.KOSTEN * W[49].sum())      # was am Vorabend gehalten wird, zaehlt zum Tag danach

    def test_state_survives_json(self):
        alt = kern.MINI, kern.MODELLE
        kern.MINI, kern.MODELLE = 100, ((20, 3, 0),)
        try:
            c = np.random.default_rng(0).normal(size=(1, 100))
            T, names, A, coins = market(120, 40)
            cut = lambda n: kern.bereit(T[:n], names, A[:, :n], coins)
            Z = gehirn.schritt(None, cut(110), self.close(110), 1000.0, lambda m: c)
            Z = json.loads(json.dumps(Z))
            same = gehirn.schritt(json.loads(json.dumps(Z)), cut(110), self.close(110), 1000.0, lambda m: c)
            self.assertEqual(Z, same)                             # zweiter Lauf am selben Tag aendert nichts
            Z = gehirn.schritt(Z, cut(112), self.close(112), 1010.0, lambda m: c)
            self.assertEqual((Z["tag"], len(Z["verlauf"]), len(Z["depots"])), (daten.day_text(T[111]), 2, 5))
        finally:
            kern.MINI, kern.MODELLE = alt


@unittest.skipIf(np is None, "numpy und pandas fehlen")
class Kraken(unittest.TestCase):
    def test_names(self):
        self.assertEqual([kraken.kontrakt(s) for s in ("BTCUSDT", "ETHUSDT", "1000PEPEUSDT", "1000000MOGUSDT")],
                         ["PF_XBTUSD", "PF_ETHUSD", "PF_PEPEUSD", "PF_MOGUSD"])

    def test_only_coins_that_really_trade_there(self):
        """Gut, in anderer Stueckelung, fremder Coin mit gleichem Kuerzel, kaum gehandelt, zu neu, gar nicht da."""
        kurs = np.full((30, 6), 5.0)
        mark, menge = kurs.copy(), np.ones((30, 6))
        mark[:, 1], mark[:, 2] = 0.005, 7.0
        menge[:, 3] = np.arange(30) % 3 == 0
        menge[:20, 4], mark[:, 5] = 0, np.nan
        self.assertEqual(kraken.handelbar(mark, menge, kurs)[-1].tolist(), [True, True, False, False, False, False])

    def test_choice_stays_inside_the_mask(self):
        D = kern.bereit(*market(120, 60))
        days, E = [100, 110, 119], np.random.default_rng(1).normal(size=(3, len(D.syms)))
        nur = np.random.default_rng(2).random(E.shape) < 0.5
        W = kern.tagesdepot(D, days, E, 8, nur)
        self.assertTrue((W[~nur] == 0).all())
        self.assertEqual(((W > 0).sum(1).tolist(), (W < 0).sum(1).tolist()), ([8] * 3, [8] * 3))
        np.testing.assert_allclose(np.abs(W).sum(1), 1)
        np.testing.assert_array_equal(kern.tagesdepot(D, days, E), kern.tagesdepot(D, days, E, nur=np.ones(E.shape, bool)))

    def test_big_coins_with_brake(self):
        T = np.arange(200) * DAY + daten.day_ms("2024-01-01")     # ein Montag
        lauf = 1 + np.arange(1, 9) / 1000                         # jeder Coin steigt gleichmaessig, der letzte am staerksten
        C, U = 100 * lauf ** np.arange(200)[:, None], np.full((200, 8), 1e8)
        beste = set(kraken.GROSSE[-3:])
        self.assertEqual(set(kraken.grosse_coins(T, C, U, 190)), beste)
        C[185, 0] = 1                                             # ein einziger Tag unter dem Schnitt (Donnerstag) ...
        self.assertEqual([set(kraken.grosse_coins(T, C, U, t)) for t in (184, 185, 188, 189)], [beste, set(), set(), beste])   # ... heisst: raus bis Montag

    def test_both_parts_together(self):
        a = kraken.zusammen({"PF_XBTUSD": 0.1, "PF_XUSD": -0.05}, {"PF_XBTUSD": 1 / 9, kraken.GOLD: 1 / 3})
        self.assertEqual({k: round(x, 4) for k, x in a.items()}, {"PF_XBTUSD": 0.4111, "PF_XUSD": -0.15, kraken.GOLD: 0.3333})


@unittest.skipIf(np is None, "numpy und pandas fehlen")
class KrakenLiga(unittest.TestCase):
    """Das zweite Spielgeld-Konto: dieselbe Wahl, aber mit Kursen und Zinsen von Kraken."""

    def setUp(self):
        self.t = daten.day_ms("2026-12-10")
        self.Z = {"start": "2026-12-09", "tag": "2026-12-09", "wert": 1.0, "haelt": {}, "ziele": [], "depots": {}, "verlauf": [], "pleite": None, "seit": None}

    def test_price_interest_and_new_shares(self):
        """2-fach gekauft, 1-fach dagegen gewettet: Kurs plus 3 % und plus 5 %, der Kaeufer zahlt Zinsen, der andere bekommt sie."""
        markt = {"PF_XBTUSD": {self.t: (0.03, 0.001, -0.01, 0.04)}, "PF_XUSD": {self.t: (0.05, 0.002, 0.0, 0.06)}}
        Z = kraken_liga.abrechnen(dict(self.Z, haelt={"PF_XBTUSD": 2.0, "PF_XUSD": -1.0}), self.t, markt)
        r = 2 * (0.03 - 0.001) - (0.05 - 0.002)
        self.assertAlmostEqual(Z["wert"], 1 + r)
        self.assertEqual(Z["haelt"], {"PF_XBTUSD": round(2 * 1.03 / (1 + r), 6), "PF_XUSD": round(-1.05 / (1 + r), 6)})
        self.assertEqual((Z["tag"], Z["pleite"]), ("2026-12-10", None))

    def test_only_plans_made_before_the_close_are_executed(self):
        plan = lambda ms: {"gemacht": self.t + DAY + ms, "tag": "x", "w": {"PF_XBTUSD": 3.0, "PF_XUSD": -1.0}}
        Z = kraken_liga.abrechnen(dict(self.Z, ziele=[plan(1)]), self.t, {})
        self.assertEqual((Z["haelt"], Z["wert"], len(Z["ziele"])), ({}, 1.0, 1))
        Z = kraken_liga.abrechnen(dict(self.Z, ziele=[plan(-1)]), self.t, {})
        self.assertEqual((Z["haelt"], Z["ziele"], Z["seit"]), ({"PF_XBTUSD": 3.0, "PF_XUSD": -1.0}, [], "2026-12-10"))
        self.assertAlmostEqual(Z["wert"], 1 - 4 * kern.KOSTEN)    # Kosten auf den ganzen Einsatz

    def test_missing_prices_stop_the_day_but_one_deleted_contract_does_not(self):
        haelt = {f"PF_{k}USD": 0.1 for k in "ABCDEFGHIJ"}
        tag = lambda n: {s: {self.t: (0.01, 0.0, 0.0, 0.01)} for s in list(haelt)[:n]}
        Z = kraken_liga.abrechnen(dict(self.Z, haelt=dict(haelt)), self.t, tag(9))
        self.assertEqual(len(Z["haelt"]), 9)
        with self.assertRaises(ValueError):
            kraken_liga.abrechnen(dict(self.Z, haelt=dict(haelt)), self.t, tag(7))

    def test_account_can_go_bust_on_the_way(self):
        Z = kraken_liga.abrechnen(dict(self.Z, haelt={"PF_XBTUSD": 4.0}), self.t, {"PF_XBTUSD": {self.t: (-0.10, 0.0, -0.45, 0.0)}})
        self.assertEqual((Z["wert"], Z["pleite"]), (0.0, "2026-12-10"))

    def test_missed_days_are_caught_up_and_nothing_happens_twice(self):
        T, names, A, coins = market(130, 60)
        for j, s in enumerate(kraken.GROSSE):                     # der ruhige Teil braucht die acht grossen Coins
            names[j] = s
        coins, alt = {n: True for n in names}, (kern.MINI, kern.MODELLE)
        kern.MINI, kern.MODELLE = 100, ((40, 3, 0),)
        c, cut = np.random.default_rng(0).normal(size=(1, 100)), lambda n: kern.bereit(T[:n], names, A[:, :n], coins)
        geladen = []

        def laden(s, seit):
            geladen.append((s, seit))
            return {int(t): (0.01, 0.0, 0.0, 0.01) for t in T if t >= seit}
        try:
            with mock.patch.object(kraken, "kontrakte", dict), mock.patch.object(kraken, "maske", lambda D, d, x: np.ones((len(d), len(D.syms)), bool)):
                weiter = lambda Z, n: kraken_liga.schritt(json.loads(json.dumps(Z)), cut(n), T[:n], names, A[:, :n], c, int(T[n - 1]) + DAY + 1000, laden)
                Z = weiter(None, 120)
                self.assertEqual((Z["wert"], len(Z["depots"]), len(Z["ziele"]), Z["haelt"]), (1.0, 5, 1, {}))
                self.assertAlmostEqual(sum(map(abs, Z["ziele"][0]["w"].values())), 3 + 2 / 3 + sum(kraken.grosse_coins(T[:120], A[3][:120, :8], A[4][:120, :8], 119).values()) / 3, delta=0.7)
                self.assertEqual(weiter(Z, 120), Z)               # zweiter Lauf am selben Tag aendert nichts
                Y = weiter(Z, 123)                                # zwei Laeufe verpasst: drei Tage auf einmal
            self.assertEqual((Y["tag"], len(Y["verlauf"]), len(Y["depots"])), (daten.day_text(T[122]), 3, 5))
            self.assertEqual({t for _, t in geladen}, {int(T[120])})
            netto = sum(Z["ziele"][0]["w"].values())              # jeder Kurs steigt um 1 %: es zaehlt nur Kaeufe minus Wetten
            self.assertAlmostEqual(Y["verlauf"][1][2], 0.01 * netto, places=4)
        finally:
            kern.MINI, kern.MODELLE = alt

    def test_the_cloud_waits_for_both_accounts(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = os.path.join(d, "a.json"), os.path.join(d, "b.json")
            gehirn.speichern(a, {"tag": "2026-12-28"})
            self.assertIsNone(neu.fertig([a, b]))
            gehirn.speichern(b, {"tag": "2026-12-27"})
            self.assertEqual(neu.fertig([a, b]), "2026-12-27")


if __name__ == "__main__":
    unittest.main()
