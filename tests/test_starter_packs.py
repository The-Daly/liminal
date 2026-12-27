"""Issued packs belong to the faction, not to the loot inside them."""
import sys
import unittest
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from faction_model import build_new_realm_inventory, reset_realm_for_faction, resolve_starting_loadout
from inventory_model import build_player_inventory
from item_registry import load_registry
from persistent_world_model import create_character_profile
from starter_packs import ISSUE, StarterPack


class StarterPackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = load_registry()

    def test_faction_issue_matches_operator_roles(self):
        self.assertEqual(ISSUE, {
            "meg": StarterPack("M.E.G.", "Military rucksack", "Patrol"),
            "bntg": StarterPack("B.N.T.G.", "Standard backpack", "Worker"),
            "clippers": StarterPack("Clippers", "Small sack pack", "Scout"),
        })

    def test_character_appearance_does_not_override_faction_pack(self):
        for appearance_id, appearance in self.registry.character_appearance.items():
            faction = appearance["faction_id"]
            with self.subTest(appearance=appearance_id):
                profile = create_character_profile(
                    self.registry, realm_id="official_north_america_01", faction_id=faction,
                    callsign="Survey", appearance_id=appearance_id, slot_index=1,
                    timestamp_utc="2026-05-11T12:00:00Z",
                )
                self.assertEqual(profile.backpack, ISSUE[faction])

    def test_player_state_issues_empty_container_before_loadout(self):
        for state_id, state in self.registry.player_states.items():
            with self.subTest(state=state_id):
                empty = build_player_inventory(self.registry, state_id)
                self.assertEqual(empty.backpack, ISSUE[state["faction_id"]])
                self.assertFalse(empty.carried.stacks)
                equipped = build_new_realm_inventory(self.registry, state_id)
                self.assertEqual(equipped.backpack, empty.backpack)
                self.assertTrue(equipped.carried.stacks)

    def test_loadout_sets_pack_without_spending_capacity_or_losing_it_on_death(self):
        for faction, issue in ISSUE.items():
            with self.subTest(faction=faction):
                inventory = build_player_inventory(self.registry)
                loadout = resolve_starting_loadout(self.registry, faction)
                loadout.apply_to(self.registry, inventory)
                self.assertEqual(inventory.backpack, issue)
                bag = inventory.carried
                self.assertEqual((bag.pack_rows, bag.max_slots, bag.max_weight), (6, 58, 40))
                expected = Counter(self.registry.faction(faction)["starting_items"])
                self.assertEqual({s.item_id: bag.quantity(s.item_id) for s in bag.stacks}, expected)
                self.assertFalse(inventory.personal.stacks)
                inventory.apply_death()
                self.assertFalse(inventory.carried.stacks)
                self.assertEqual(inventory.backpack, issue)

    def test_realm_reset_uses_selected_faction_over_default_player_state(self):
        for faction in ("bntg", "clippers"):
            with self.subTest(faction=faction):
                inventory = reset_realm_for_faction(self.registry, faction)
                self.assertEqual(inventory.backpack, ISSUE[faction])
                self.assertFalse(inventory.personal.stacks)
                self.assertEqual(inventory.carried.quantity("tool_meg_entity_scanner"), 0)


if __name__ == "__main__":
    unittest.main()
