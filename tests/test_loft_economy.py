"""Quarters C work orders must survive extraction, not death or a failed save."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from textwrap import wrap
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from expedition_panel import Terminal
from expedition_run import ExpeditionRun, TICKET
from room_model import Home, LOFT_COST, LOFT_KIT, LOFT_PRICE
from room_panel import RoomPanel


class LoftEconomyTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "meg.json"
        self.run = ExpeditionRun(self.path)

    def fund(self, amount=LOFT_PRICE):
        self.run._inventory.carried.add_item(self.run._registry, TICKET, amount)

    def check_panel(self, panel):
        header, title, labels, details, prompt = panel.display()
        self.assertLessEqual(len(labels), 7)
        self.assertEqual(len(details), 5)
        self.assertLessEqual(max(map(len, (header, title, prompt))), 80)
        self.assertLessEqual(max(map(len, [*labels, *details[:3], details[4]])), 38)
        self.assertLessEqual(len(wrap(details[3], 34)), 3)

    def test_turnstile_to_workbench_and_reload(self):
        run = self.run
        bench = RoomPanel(run)
        original = ("storage", "cooker", "cook", "eat", "refine")
        self.assertEqual(bench.rows(), original)
        self.assertIn("Turnstile", bench.display()[1])
        self.check_panel(bench)
        run.deploy()
        self.fund(LOFT_PRICE + 3)
        trade = Terminal(run, "trade")
        self.assertEqual([r.key for r in trade.rows()[:-1]], [k for k, *_ in run.stock])
        trade.handle({"J"})
        offer = trade.rows()[trade.index]
        self.assertEqual((offer.key, offer.quantity, offer.price), (LOFT_KIT, 1, 40))
        trade.handle({"Right"})
        self.assertEqual(trade.quantity, 1)
        self.assertIn("Extract", trade.display()[3][3])
        self.assertIn("Bought", trade.handle({"E"}))
        self.assertEqual(run._inventory.carried.quantity(TICKET), 3)
        self.assertEqual(trade.rows()[-1].quantity, 0)
        self.assertEqual(len(trade.display()[3]), 5)
        self.assertFalse(run.home.loft_kit)
        self.assertIn("Extract", run.craft("loft"))
        run.extract(False)
        run = ExpeditionRun(self.path)
        self.assertTrue(run.home.loft_kit)
        self.assertFalse(run.home.loft)
        bench = RoomPanel(run)
        self.assertEqual(bench.rows(), (*original, "loft"))
        bench.handle({"Up"})
        self.check_panel(bench)
        run.pouch = {"scrap": 2, "wire": 1}
        before = run.home.to_dict()
        self.assertIn("Need", bench.handle({"E"}))
        self.assertEqual(run.home.to_dict(), before)
        run.bank()
        before = run.home.stock.copy()
        self.assertIn("Built", bench.handle({"E"}))
        self.check_panel(bench)
        self.assertIn("Installed", bench.display()[2][-1])
        self.assertEqual(run.home.stock, {k: n-LOFT_COST.get(k, 0) for k,n in before.items()})
        self.assertFalse(run.home.loft_kit)
        final = run.home.to_dict()
        self.assertIn("already", bench.handle({"E"}))
        self.assertEqual(run.home.to_dict(), final)
        saved = ExpeditionRun(self.path)
        self.assertTrue(saved.home.loft)
        self.assertEqual(saved.home.to_dict(), final)
        saved.deploy()
        self.assertFalse(saved.loft_available)
        saved.die()
        self.assertTrue(ExpeditionRun(self.path).home.loft)

    def test_payment_guards_and_unextracted_loss(self):
        run = self.run
        self.assertIn("expedition", run.buy(LOFT_KIT))
        self.assertIn("Turnstile", run.craft("loft"))
        run.deploy()
        self.fund(LOFT_PRICE-1)
        self.assertIn("Need", run.buy(LOFT_KIT))
        self.fund(LOFT_PRICE+1)
        for qty in (2, True, 0, -1, 1.0):
            self.assertNotIn("Bought", run.buy(LOFT_KIT, qty))
        self.assertIn("Bought", run.buy(LOFT_KIT))
        self.assertNotIn("Bought", run.buy(LOFT_KIT))
        self.assertEqual(run._inventory.carried.quantity(TICKET), LOFT_PRICE)
        self.assertFalse(ExpeditionRun(self.path).home.loft_kit)
        run.die()
        self.assertFalse(run.home.loft_kit)
        run.deploy()
        self.assertTrue(run.loft_available)
        run.extract(False)
        self.assertFalse(run.home.loft_kit)

    def test_atomic_delivery_and_build(self):
        run = self.run
        run.deploy()
        self.fund(LOFT_PRICE+1)
        run.buy(LOFT_KIT)
        with patch.object(run, "_save", side_effect=OSError):
            self.assertIn("cancelled", run.extract(True))
        self.assertTrue(run.active)
        self.assertFalse(run.loft_available)
        self.assertFalse(run.home.loft_kit)
        self.assertIn("Extracted", run.extract(True))
        run.deploy()
        self.fund()
        self.assertNotIn("Bought", run.buy(LOFT_KIT))
        run.die()
        self.assertTrue(run.home.loft_kit)
        run.pouch = LOFT_COST.copy()
        run.bank()
        before = run.home.to_dict()
        with patch.object(run, "_save", side_effect=OSError):
            self.assertIn("cancelled", run.craft("loft"))
        self.assertEqual(run.home.to_dict(), before)
        self.assertEqual(ExpeditionRun(self.path).home.to_dict(), before)

    def test_no_sale_or_advertisement_without_a_compatible_room(self):
        for faction in ("clippers", "bntg"):
            run = ExpeditionRun(self.path.with_name(faction + ".json"))
            self.assertNotIn("Loft kit", RoomPanel(run).display()[1])
            run.deploy()
            run._inventory.carried.add_item(run._registry, TICKET, LOFT_PRICE)
            self.assertNotIn(LOFT_KIT, [r.key for r in Terminal(run, "trade").rows()])
            self.assertIn("M.E.G.", run.buy(LOFT_KIT))
            self.assertEqual(run._inventory.carried.quantity(TICKET), LOFT_PRICE)

    def test_old_save_and_invalid_flags_never_grant_a_loft(self):
        data = json.loads(self.path.read_text(encoding="utf-8"))
        data["home"].pop("loft")
        data["home"].pop("loft_kit")
        data["home"]["stock"]["wire"] = 0
        self.path.write_text(json.dumps(data), encoding="utf-8")
        home = ExpeditionRun(self.path).home
        self.assertEqual(home.stock["wire"], 0)
        self.assertFalse(home.loft or home.loft_kit)
        for value in ("true", 1, [], None):
            home = Home.from_dict({"loft": value, "loft_kit": value})
            self.assertFalse(home.loft or home.loft_kit)
        self.assertFalse(Home.from_dict({"loft": True, "loft_kit": True}).loft_kit)


if __name__ == "__main__":
    unittest.main()
