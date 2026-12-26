"""Local M.E.G. Service Halls run. Only safe-room state survives a restart."""

import json
import math
from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory

from extraction_model import can_extract, extract_destination
from faction_model import resolve_starting_loadout
from inventory_model import InventoryError, build_player_inventory
from item_registry import load_registry
from loot_model import roll_loot
from persistence_model import new_local_profile, profile_from_dict, profile_to_dict
from playable_loop_model import LoopOutcome, move_all_carried_to_personal
from project_board_model import contribute_all_possible, contribution_statuses, is_upgrade_complete
from survival_model import SanityState


RUN = "run_level1_service_halls_v0"
BOARD = "hub_project_board_signal_lamp_v0"
TICKET = "currency_old_movie_ticket"
SCRAP = "item_scrap_metal"
WATER = "consumable_almond_water"
ARRIVAL = {TICKET: 5, SCRAP: 1, WATER: 1}


class ExpeditionRun:
    def __init__(self, save_path: Path):
        self._path = Path(save_path)
        self._registry = load_registry()
        self._run = self._registry.run_states[RUN]
        if self._path.exists():
            data = json.loads(self._path.read_text(encoding="utf-8"))
            self._profile = profile_from_dict(self._registry, data)
        else:
            data = {}
            self._profile = new_local_profile(self._registry)

        self._inventory = build_player_inventory(self._registry, self._profile.player_state_id)
        self._inventory.personal = self._profile.personal
        for stack in data.get("returned_loot", []):
            self._inventory.carried.add_item(self._registry, stack["item_id"], stack["quantity"])
        self._kit = resolve_starting_loadout(self._registry, self._profile.faction_id)
        self._active = False
        self._sanity = self._new_sanity()
        self._opened: set[str] = set()
        self._cache_rolls: dict[str, str] = {}
        self._looted: list[str] = []
        if not data:
            self._save()

    def _new_sanity(self) -> SanityState:
        player = self._registry.player_states[self._profile.player_state_id]
        rule = self._registry.sanity_rules[self._run["sanity_rule_id"]]
        return SanityState.from_rule(rule, player["starting_sanity"])

    def _save(self) -> None:
        data = profile_to_dict(self._profile)
        # Preserve individual stacks: two non-stackable relics cannot load as a pair.
        data["personal_storage"] = [asdict(s) for s in self._profile.personal.stacks]
        if not self.active:
            data["returned_loot"] = [asdict(s) for s in self._inventory.carried.stacks]
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=self._path.parent) as directory:
            temp = Path(directory) / "profile.json"
            temp.write_text(json.dumps(data), encoding="utf-8")
            temp.replace(self._path)

    @property
    def active(self) -> bool:
        return self._active

    @property
    def sanity(self) -> float:
        return float(self._sanity.current)

    @property
    def lamp(self) -> bool:
        return is_upgrade_complete(self._registry, self._profile.hub_progress, BOARD)

    @property
    def status(self) -> str:
        count = self._inventory.carried.quantity
        stored = sum(s.quantity for s in self._profile.personal.stacks)
        progress = contribution_statuses(self._registry, self._profile.hub_progress, BOARD)
        board = " ".join(
            f"{'T' if s.item_id == TICKET else 'S'} {s.contributed_quantity}/{s.required_quantity}"
            for s in progress
        )
        return (f"Tickets {count(TICKET)}  Scrap {count(SCRAP)}  Water {count(WATER)}"
                f" | Storage {stored} | Lamp {board}")

    def deploy(self) -> str:
        if self.active:
            return "Already deployed."
        # Reserve space for the field kit without ever banking or duplicating it.
        pack = deepcopy(self._inventory.carried)
        try:
            for item_id in self._kit.item_ids:
                pack.add_item(self._registry, item_id)
        except InventoryError:
            return "Deposit loot to make room for your kit."
        self._inventory.carried = pack
        self._opened.clear()
        self._cache_rolls.clear()
        self._looted.clear()
        self._sanity = self._new_sanity()
        self._active = True
        self._save()  # Previously unbanked loot is now at risk.
        return "Deployed to Service Halls."

    def loot(self, cache_id: str) -> str:
        if not self.active:
            return "Deploy first."
        cache_id = cache_id.strip()
        if not cache_id:
            return "Missing cache ID."
        if cache_id in self._opened:
            return "Cache already looted."
        items = ARRIVAL
        if cache_id != "arrival":
            if cache_id not in self._cache_rolls:
                self._cache_rolls[cache_id] = roll_loot(self._registry, self._run["loot_table_id"])
            items = {self._cache_rolls[cache_id]: 1}
        pack = deepcopy(self._inventory.carried)
        try:
            for item_id, count in items.items():
                pack.add_item(self._registry, item_id, count)
        except InventoryError:
            return "Backpack full."
        self._inventory.carried = pack
        self._opened.add(cache_id)
        self._looted.extend(items)
        return "Looted " + ", ".join(
            f"{n}x {self._registry.item(item)['display_name']}" for item, n in items.items()
        )

    def drink(self) -> str:
        if not self.active:
            return "Deploy first."
        if not self._inventory.carried.quantity(WATER):
            return "No Almond Water."
        if self.sanity >= self._sanity.maximum:
            return "Sanity already full."
        self._inventory.carried.remove_item(WATER)
        self._sanity.consume_almond_water()
        return f"Drank Almond Water. Sanity {self.sanity:.0f}."

    def tick(self, seconds: float) -> str:
        if not self.active or seconds <= 0 or not math.isfinite(seconds):
            return ""
        was_low = self._sanity.is_low
        self._sanity.drain_seconds(seconds)
        # Frame-sized drains can leave a tiny positive residue at a threshold.
        for threshold in (self._sanity.minimum, self._sanity.low_threshold):
            if math.isclose(self.sanity, threshold, rel_tol=0, abs_tol=1e-8):
                self._sanity.current = float(threshold)
                break
        if self.sanity <= self._sanity.minimum:
            return self.die()
        if self._sanity.is_low and not was_low:
            return "Low sanity. Drink Almond Water or extract."
        return ""

    def _finish(self, exit_id: str | None) -> None:
        self._active = False
        self._profile.append_run(LoopOutcome(
            faction_id=self._profile.faction_id, run_state_id=RUN,
            extracted=exit_id is not None, died=exit_id is None,
            extraction_id=exit_id, destination_map=extract_destination(exit_id) if exit_id else None,
            looted_item_ids=tuple(self._looted), deposited_item_ids=(),
            completed_upgrades=tuple(sorted(self._profile.hub_progress.completed_upgrades)),
            remaining_sanity=self.sanity,
        ))
        self._save()

    def extract(self, hidden: bool) -> str:
        if not self.active:
            return "No active expedition."
        availability = "Conditional" if hidden else "Stable"
        exit_id = next(key for key in self._run["extraction_ids"]
                       if self._registry.extractions[key]["availability"] == availability)
        # The seed specifies possession, not payment.
        if not can_extract(self._registry, exit_id, self._inventory.carried):
            return "Hidden booth requires a Movie Ticket."
        for item_id in self._kit.item_ids:
            self._inventory.carried.remove_item(item_id)
        self._finish(exit_id)
        return "Extracted. Deposit loot in your room."

    def die(self) -> str:
        if not self.active:
            return "No active expedition."
        self._inventory.apply_death()
        self._finish(None)
        return "You died. Carried inventory lost."

    def deposit(self) -> str:
        if self.active:
            return "Extract first."
        if not self._inventory.carried.stacks:
            return "Nothing to deposit."
        moved = move_all_carried_to_personal(self._registry, self._inventory)
        if not moved:
            return "Storage full. Loot still carried."
        history = self._profile.run_history
        last = history[-1]
        history[-1] = replace(last, deposited_item_ids=last.deposited_item_ids + tuple(moved))
        self._save()
        if self._inventory.carried.stacks:
            return "Partial deposit. Overflow still carried."
        return "Loot deposited."

    def contribute(self) -> str:
        if self.active:
            return "Extract first."
        if self.lamp:
            return "Signal Lamp already complete."
        progress = self._profile.hub_progress
        results = contribute_all_possible(self._registry, progress, BOARD, self._profile.personal)
        moved = sum(r.moved_quantity for r in results)
        if not moved:
            return "Deposit tickets or scrap first."
        if self.lamp and self._profile.run_history:
            last = self._profile.run_history[-1]
            self._profile.run_history[-1] = replace(
                last, completed_upgrades=tuple(sorted(progress.completed_upgrades))
            )
        self._save()
        return "Signal Lamp complete." if self.lamp else f"Contributed {moved} to Signal Lamp."
