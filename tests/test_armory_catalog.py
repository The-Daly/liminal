"""Exercise every portable study through the same field transactions as a player."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from armory_catalog import MAG_CONTACTS, PORTABLE, STUDIES, mesh_name, selected_studies
from armory_models import MESHES, cradle_pose
from expedition_drops import load_drops
from expedition_firearm import Firearm, PISTOL, RELOAD_SECONDS, SHELL_REPEAT
from armory_catalog import FIXED_FEED, RACK_FAMILIES, RACK_MODELS, browse_rack
from expedition_panel import FIELD_WEAPONS, Terminal
from expedition_run import AMMO, ExpeditionRun, RIFLE_AMMO, TICKET, TURNSTILE
from expedition_viewmodel import HANDLING, pattern
from field_attachments import DRIFT, HUSH, LIGHT, REFLEX, SCOPE, compatible_parts
from item_registry import RegistryError, load_registry
from long_gun_view import OPTIC_CENTER, PROFILES, mounted, optic_offset, pose, scope_projection
from pack_layout import FOOTPRINTS, LONG_GUNS
from weapon_model import ammo_for_weapon


MOUNTED = {"nsv", "m2hb", "kpvt", "m240", "m242", "pkmt", "m60d"}
FIXED_ENDS = {"val", "vss", "vsk94", "dvl10", "tkpd", "ak50"}
SOCKETS = {"R": REFLEX, "S": SCOPE, "L": LIGHT}
SIGHTS = {REFLEX: "Reflex", SCOPE: "Scope"}


class ArmoryCatalogTests(unittest.TestCase):
    def test_fittings_do_not_recenter_rifle_on_hooks(self):
        bare = (0., 0., -6.)
        pose = cradle_pose(bare, bare, (43., 3., 13.))
        self.assertEqual(pose, cradle_pose(bare, (-9.,-2.,-4.), (52.,5.,15.)))
        self.assertEqual(cradle_pose(bare, (-12.,0.,-3.), (64.,4.,16.)),
                         (1., (3.,0.,4.)))
        scale, shift = cradle_pose(bare, (-12.,0.,0.), (80.,4.,16.))
        self.assertAlmostEqual(scale,73/80)
        self.assertAlmostEqual(shift[0],12*scale)

    def test_rack_contacts_cover_portable_models_and_home_cradle(self):
        from armory_models import RACK
        from rack_seats import SEATS
        self.assertEqual(set(SEATS), set(PORTABLE) | {RACK[0][0]})
        for item, (rear, front) in SEATS.items():
            with self.subTest(item=item):
                self.assertLess(rear[0], 0)
                self.assertGreater(front[0], 0)
                for x, z in (rear, front):
                    self.assertTrue(.2 <= abs(x) <= .38)
                    self.assertLessEqual(abs(z), .52)

    def test_each_portable_has_one_explicit_grip(self):
        from armory_catalog import COMPACT_GRIPS, GRIP_X, LONG_GRIPS, MARKS_GRIPS, SHADOW_GRIPS
        from long_gun_view import _SUPPORT_GRIPS
        families = (COMPACT_GRIPS, GRIP_X, LONG_GRIPS, MARKS_GRIPS, SHADOW_GRIPS, _SUPPORT_GRIPS)
        self.assertCountEqual(("weapon_ld_"+key for family in families for key in family), PORTABLE.keys())
        for family in (LONG_GRIPS, MARKS_GRIPS, SHADOW_GRIPS):
            for key, (x,z) in family.items():
                self.assertEqual(PROFILES["weapon_ld_"+key].grip, (x-.95, 0., z))

    def test_rack_arrows_reach_every_portable_without_mounted_loans(self):
        first = current = browse_rack(None, "Right")
        visited = []
        for family in RACK_FAMILIES:
            for _ in RACK_MODELS[family]:
                self.assertEqual(PORTABLE[current].family, family)
                visited.append(current)
                following = browse_rack(current, "Right")
                self.assertEqual(browse_rack(following, "Left"), current)
                current = following
            following = browse_rack(current, "Down")
            self.assertEqual(browse_rack(following, "Up"), current)
            current = following
        self.assertEqual(current, first)
        self.assertCountEqual(visited, list(PORTABLE))

    @classmethod
    def setUpClass(cls):
        cls.registry = load_registry()
        cls.offers = cls.registry.traders[TURNSTILE]["stock"]
        cls.prices = {row["item_id"]: row["price_tickets"] for row in cls.offers}

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def deploy(self, key):
        run = ExpeditionRun(self.root / (key + ".json"))
        run.deploy()
        self.assertTrue(run.active)
        return run, Firearm(run)

    def buy(self, run, key, quantity=1):
        # Only fund the transaction. Guns, parts and ammo must enter via stock.
        cost = self.prices[key] * quantity
        self.assertGreater(cost, 0)
        run._inventory.carried.add_item(run._registry, TICKET, cost)
        self.assertIn("Bought", run.buy(key, quantity))
        self.assertEqual(run._inventory.carried.quantity(TICKET), 0)

    def choose(self, panel, key, action):
        panel.display()
        index, = [i for i, row in enumerate(panel.layout.cells) if row and row.key == key]
        panel.layout.select(index)
        panel.handle({"RightMouseButton"})
        self.assertIn(action, panel.context_actions)
        panel.context_index = panel.context_actions.index(action)
        return panel.handle({"Enter"})

    def test_review_selection_requires_unique_registered_ids(self):
        self.assertEqual(selected_studies(None), list(STUDIES))
        self.assertEqual(selected_studies("tx15,727"), ["tx15", "727"])
        for invalid in ("", "727,", "727,727", "m4a1,unknown", "../adar"):
            with self.subTest(selection=invalid), self.assertRaises(ValueError):
                selected_studies(invalid)

    def test_portable_registry_models_and_inventory(self):
        self.assertEqual({k for k, v in STUDIES.items() if v.family == "Mounted"}, MOUNTED)
        expected = {"weapon_ld_" + k: v for k, v in STUDIES.items() if k not in MOUNTED}
        self.assertEqual(len(expected), 60)
        self.assertEqual(PORTABLE, expected)
        reg = self.registry
        for source in (reg.items, PROFILES, MESHES, HANDLING, LONG_GUNS, FIELD_WEAPONS):
            self.assertEqual({k for k in source if k.startswith("weapon_ld_")}, set(expected))
        self.assertCountEqual([r["item_id"] for r in self.offers
                               if r["item_id"].startswith("weapon_ld_")], list(expected))
        ids = {k + "_v0" for k in expected}
        self.assertEqual({k for k in reg.weapons if k.startswith("weapon_ld_")}, ids)
        self.assertCountEqual([k for a in reg.ammo.values() for k in a["compatible_weapon_ids"]
                               if k.startswith("weapon_ld_")], list(ids))
        for key, entry in expected.items():
            with self.subTest(item=key):
                item = reg.item(key)
                self.assertEqual(item["display_name"], f"{entry.label} / {entry.family}")
                self.assertEqual((item["category"], item["max_stack"], item["stackable"]),
                                 ("Weapon", 1, False))
                self.assertTrue(item["can_be_lost_on_death"])
                weapon = reg.weapons[key + "_v0"]
                self.assertEqual((weapon["item_id"], weapon["weapon_id"]), (key, key + "_v0"))
                self.assertIn("TraderStock", weapon["acquisition_routes"])
                self.assertGreater(weapon["magazine_size"], 0)
                ammo = ammo_for_weapon(reg, weapon["weapon_id"])
                self.assertEqual((ammo["item_id"], ammo["rounds_per_item"]), (RIFLE_AMMO, 1))
                self.assertIn(weapon["weapon_id"], ammo["compatible_weapon_ids"])
                model = "Study_" + key.removeprefix("weapon_ld_")
                self.assertEqual(mesh_name(key), model)
                profile = PROFILES[key]
                self.assertEqual(profile.mesh, model)
                self.assertGreater(min(entry.half_span, entry.crown, entry.depth), 0)
                self.assertEqual((profile.muzzle_x, profile.crest), (entry.half_span, entry.crown))
                self.assertTrue(-entry.half_span < profile.grip[0] < profile.support[0] < entry.half_span)
                split = key.removeprefix("weapon_ld_") in MAG_CONTACTS
                expected = (model, model+"_Mag") if split else (model,)
                self.assertEqual(MESHES[key], expected)
                self.assertGreater(HANDLING[key].cycle, 0)
                self.assertEqual(FOOTPRINTS[key], (6 if entry.family == "Compact" else 8, 2))

    def test_paid_stock_pack_drop_and_single_pickup(self):
        for key, entry in PORTABLE.items():
            with self.subTest(item=key):
                run, gun = self.deploy(key)
                trade = Terminal(run, "trade")
                trade.index = next(i for i, row in enumerate(trade.rows()) if row.key == key)
                row = trade.rows()[trade.index]
                self.assertEqual((row.price, row.quantity), (self.prices[key], 1))
                self.assertIn("Need", trade.handle({"E"}))
                self.assertEqual(run._inventory.carried.quantity(key), 0)
                run._inventory.carried.add_item(run._registry, TICKET, row.price+1)
                self.assertIn("Bought", trade.handle({"E"}))
                self.assertEqual(run._inventory.carried.quantity(TICKET), 1)
                self.assertEqual(trade.rows()[trade.index].quantity, 0)
                self.assertIn("stock", trade.handle({"E"}))
                self.assertEqual(run._inventory.carried.quantity(key), 1)
                panel = Terminal(run, "pack", field_gun=gun, drop_stack=lambda row:
                                 run.drop(row.key, row.quantity, 2., 3., 0., gun=gun))
                self.assertIn(entry.label, self.choose(panel, key, "Inspect"))
                self.assertEqual(panel.inspect_weapon, key)
                self.assertEqual(panel.layout.size(panel.layout.cursor), FOOTPRINTS[key])
                self.assertEqual(run._inventory.personal.cap_key_for_item(run._registry, key), "Weapons")
                before = run.pack
                self.assertIn("Dropped", self.choose(panel, key, "Drop stack"))
                drop, = run.drops
                self.assertEqual((drop.item_id, drop.quantity), (key, 1))
                self.assertEqual(run._inventory.carried.quantity(key), 0)
                self.assertNotIn("Equipped", gun.equip(key))
                self.assertIn("Picked up", run.pickup(drop.id))
                self.assertFalse(run.drops)
                self.assertNotIn("Picked up", run.pickup(drop.id))
                self.assertCountEqual(run.pack, before)
                self.choose(panel, key, "Equip")
                self.assertEqual(panel.equipped_id, key)
                self.assertFalse(run.can_drop(key, 1, gun=gun))
                self.choose(panel, key, "Move to Back")
                self.assertEqual(panel.layout.cells[panel.layout.mounts["Back"]].key, key)
                self.assertCountEqual(run.pack, before)

    def test_interrupt_and_resume_fixed_feed(self):
        for key in FIXED_FEED:
            with self.subTest(item=key):
                run, gun = self.deploy(key)
                self.buy(run, key)
                self.buy(run, RIFLE_AMMO, 4)
                gun.equip(key)
                gun.reload()
                gun.tick(1.6)
                self.assertEqual((gun.loaded, gun.reserve), (2, 2))
                self.assertAlmostEqual(gun.pose_progress, .5)
                gun.cancel_reload()
                gun.tick(10)
                self.assertEqual((gun.loaded, gun.reserve, gun.hand_progress), (2, 2, 0))
                gun.reload()
                gun.tick(.42+SHELL_REPEAT)
                self.assertAlmostEqual(gun.hand_progress, .42)
                self.assertEqual((gun.loaded, gun.reserve), (3, 1))
                gun.tick(1)
                self.assertEqual((gun.loaded, gun.reserve, gun.reloading), (4, 0, False))

    def test_timed_reload_fire_and_pistol_round_trip(self):
        for key in PORTABLE:
            with self.subTest(item=key):
                run, gun = self.deploy(key)
                capacity = self.registry.weapons[key + "_v0"]["magazine_size"]
                self.buy(run, key)
                self.buy(run, PISTOL)
                self.buy(run, AMMO, 2)
                gun.equip(key)
                self.assertEqual(gun.item_id, key)
                self.assertEqual(gun.name, self.registry.item(key)["display_name"])
                self.assertEqual(gun.capacity, capacity)
                self.assertTrue(gun.reload())
                self.assertFalse(gun.reloading)
                self.assertEqual((gun.loaded, gun.reserve), (0, 0))
                self.buy(run, RIFLE_AMMO, capacity+1)
                panel = Terminal(run, "pack", field_gun=gun)
                self.assertTrue(gun.fire())
                self.choose(panel, key, "Load magazine")
                duration = RELOAD_SECONDS * (1 + (capacity-1)*SHELL_REPEAT if key in FIXED_FEED else 1)
                gun.tick(duration-RELOAD_SECONDS*.01)
                self.assertTrue(gun.fire())
                seated = capacity if key in FIXED_FEED else 0
                self.assertEqual(panel.magazine(), (seated, capacity, capacity+1-seated, True))
                gun.tick(RELOAD_SECONDS*.01)
                self.assertEqual(panel.magazine(), (capacity, capacity, 1, False))
                bag = run._inventory.carried
                self.assertEqual(bag.quantity(RIFLE_AMMO), capacity+1)
                self.assertEqual(list(pattern(gun, 1.)), [(0., 0.)])
                self.assertEqual(gun.fire(), "")
                self.assertTrue(gun.noise)
                self.assertEqual((gun.loaded, gun.reserve, bag.quantity(RIFLE_AMMO)),
                                 (capacity-1, 1, capacity))
                self.choose(panel, PISTOL, "Equip")
                self.assertEqual((gun.item_id, gun.loaded, gun.reserve), (PISTOL, 0, 2))
                gun.reload()
                gun.tick(RELOAD_SECONDS)
                self.assertEqual(gun.fire(), "")
                self.assertEqual((bag.quantity(AMMO), bag.quantity(RIFLE_AMMO)), (1, capacity))
                self.choose(panel, key, "Equip")
                self.assertEqual(panel.magazine(), (0, capacity, capacity, False))
                gun.reload()
                gun.tick(duration)
                for remaining in reversed(range(capacity)):
                    self.assertEqual(gun.fire(), "")
                    self.assertEqual(gun.loaded+gun.reserve, remaining)
                    self.assertEqual(bag.quantity(RIFLE_AMMO), remaining)
                self.assertTrue(gun.fire())
                self.assertEqual((bag.quantity(AMMO), bag.quantity(RIFLE_AMMO)), (1, 0))

    def test_fitting_matrix_optic_replacement_and_reservations(self):
        for key, entry in PORTABLE.items():
            with self.subTest(item=key):
                run, gun = self.deploy(key)
                self.buy(run, key)
                self.buy(run, PISTOL)
                gun.equip(key)
                muzzles = () if key.removeprefix("weapon_ld_") in FIXED_ENDS else (HUSH, DRIFT)
                allowed = tuple(SOCKETS[c] for c in entry.sockets) + muzzles
                self.assertEqual(compatible_parts(key), allowed)
                optics = [part for part in allowed if part in SIGHTS]
                self.assertEqual(gun.optics, ("None", *(SIGHTS[p] for p in optics)))
                gun.cycle_optic()
                gun.toggle_light()
                self.assertEqual((gun.optic, gun.light, run.fittings), ("None", False, {}))
                for part in (*SOCKETS.values(), HUSH, DRIFT):
                    self.buy(run, part)
                    self.assertEqual(run.can_fit(key, part), part in allowed)
                    if part not in allowed:
                        self.assertIn("not compatible", gun.toggle_attachment(part))
                before = run.pack
                panel = Terminal(run, "pack", field_gun=gun)
                light = LIGHT in allowed
                if light:
                    self.choose(panel, LIGHT, "Mount")
                for part in optics:
                    self.choose(panel, key, "Cycle optic")
                    self.assertEqual((gun.optic, gun.light), (SIGHTS[part], light))
                    profile = PROFILES[key]
                    (_, y, z), angles = pose(profile, gun.optic, 1., 0., 0.)
                    self.assertEqual((y, angles), (0., (0., 0., 0.)))
                    seat = (scope_projection(profile, 1., 0.)[0] if gun.optic == "Scope"
                            else optic_offset(profile))
                    self.assertAlmostEqual(y + seat[1], 0., msg=key)
                    self.assertAlmostEqual(z + OPTIC_CENTER + seat[2], 0., msg=key)
                    self.assertLess(z + profile.crest, 0.)
                    for other in SIGHTS:
                        self.assertEqual(run.fitted_count(other), int(other == part))
                expected = {*MESHES[key], "Glove", "Support"}
                if optics:
                    expected.add(SIGHTS[optics[-1]])
                if light:
                    expected.add("FieldLight")
                self.assertEqual(mounted(PROFILES[key], gun.optic, gun.light), expected)
                fitted = gun.optic, gun.light
                for part in muzzles:
                    self.assertIn("mounted", gun.toggle_attachment(part))
                    self.assertEqual((gun.optic, gun.light), fitted)
                    self.assertEqual([p for p in run.fittings[key] if p in muzzles], [part])
                self.choose(panel, PISTOL, "Equip")
                self.assertEqual((gun.optic, gun.light), ("None", False))
                self.choose(panel, key, "Equip")
                self.assertEqual((gun.optic, gun.light), fitted)
                if muzzles:
                    self.assertIn("removed", gun.toggle_attachment(DRIFT))
                if optics:
                    self.choose(panel, key, "Cycle optic")
                if light:
                    self.choose(panel, LIGHT, "Remove")
                self.assertEqual((gun.optic, gun.light, run.fittings), ("None", False, {}))
                self.assertEqual(run.pack, before)

    def test_mounted_art_never_grants_inventory_or_field_access(self):
        run, gun = self.deploy("mounted")
        bag = run._inventory.carried
        bag.add_item(run._registry, TICKET, 800)
        before = run.pack, run.stock, gun.item_id
        for suffix in MOUNTED:
            with self.subTest(study=suffix):
                key = "weapon_ld_" + suffix
                self.assertNotIn(key, PORTABLE)
                self.assertNotIn(key, FOOTPRINTS)
                self.assertFalse(compatible_parts(key))
                self.assertNotIn("Bought", run.buy(key))
                self.assertNotIn("Equipped", gun.equip(key))
                with self.assertRaises(RegistryError):
                    bag.add_item(run._registry, key)
                fake = dict(id="1"*32, item_id=key, quantity=1, x=1., y=1., z=0., layer=0)
                self.assertEqual(load_drops(run._registry, [fake]), ())
                self.assertEqual(run.valid_fittings({key: [REFLEX, SCOPE]}), {})
                self.assertEqual((run.pack, run.stock, gun.item_id), before)


if __name__ == "__main__":
    unittest.main()
