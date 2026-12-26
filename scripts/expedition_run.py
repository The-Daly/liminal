"""Local M.E.G. Service Halls run. Only safe-room state survives a restart."""

import json
import math
from collections import Counter
from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory

from economy_model import CURRENCY_ITEM_ID, buy_item, sell_preview
from expedition_injury import VEST, Injuries
from extraction_model import can_extract, extract_destination
from faction_model import resolve_starting_loadout
from inventory_model import InventoryContainer, InventoryError, build_player_inventory
from item_registry import load_registry
from loot_model import roll_loot
from persistence_model import inventory_records, new_local_profile, profile_from_dict, profile_to_dict
from playable_loop_model import LoopOutcome, move_all_carried_to_personal
from project_board_model import contribute_all_possible, contribution_statuses, is_upgrade_complete
from survival_model import SanityState


RUN = "run_level1_service_halls_v0"
BOARD = "hub_project_board_signal_lamp_v0"
TURNSTILE = "trader_the_turnstile_v0"
TICKET = CURRENCY_ITEM_ID
BATTERY = "item_battery_pack"
SCRAP = "item_scrap_metal"
WATER = "consumable_almond_water"
AMMO = "ammo_9mm_crude"
ARRIVAL = {TICKET: 5, SCRAP: 1, WATER: 1}
# Emergency supplies are separate from the random cache in each optional wing.
RESUPPLY = {
    "Sump Gallery": {WATER: 1, AMMO: 2, SCRAP: 1},
    "Condensate Court": {WATER: 1, AMMO: 3, BATTERY: 1},
    "Relay Choir": {WATER: 2, AMMO: 4, BATTERY: 2},
    "Lost Parcel Bay": {WATER: 2, AMMO: 5, BATTERY: 1, SCRAP: 2},
}
# Layer -> (seed sanity drain multiplier, guaranteed cache contents).
OFFICE_LAYERS = {
    1: (1.5, {TICKET: 2, WATER: 1}),
    2: (2.0, {TICKET: 4, WATER: 1, BATTERY: 1}),
    3: (3.0, {TICKET: 7, WATER: 1, BATTERY: 2, SCRAP: 2}),
}


class ExpeditionRun:
    def __init__(self, save_path: Path):
        self._path = Path(save_path)
        self._registry = load_registry()
        self._run = self._registry.run_states[RUN]
        # Tool-gated crates are not generic caches. Only bind the open containers.
        self._zone_tables = {
            c["zone_id"]: c["loot_table_id"] for c in self._registry.containers.values()
            if not c["required_tool_item_id"] and c["level_id"] == self._run["level_id"]
        }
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
        self._offers = {row["item_id"]: row for row in self._registry.traders[TURNSTILE]["stock"]}
        self._bought: Counter[str] = Counter()
        self._active = False
        self.injuries = Injuries()
        self._sanity = self._new_sanity()
        self._office_opened = set(data.get("office_opened", []))
        self._opened: set[str] = set()
        self._resupplied: set[str] = set()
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
            data["office_opened"] = sorted(self._office_opened)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=self._path.parent) as directory:
            temp = Path(directory) / "profile.json"
            temp.write_text(json.dumps(data), encoding="utf-8")
            temp.replace(self._path)

    @property
    def active(self) -> bool:
        return self._active

    @property
    def vest(self) -> bool:
        return self.active and self._inventory.carried.quantity(VEST) > 0

    def strike(self, bearing: float) -> str:
        if not self.active:
            return ""
        result = self.injuries.strike(bearing, self.vest)
        return self.die() + " " + result if self.injuries.fatal else result

    def encounter_strike(self, kind: str, bearing: float) -> str:
        """Apply the same warned contact and hard loss, naming the actual threat."""
        return self.strike(bearing).replace("Stalker:", f"{kind}:", 1)

    @property
    def sanity(self) -> float:
        return float(self._sanity.current)

    @property
    def lamp(self) -> bool:
        return is_upgrade_complete(self._registry, self._profile.hub_progress, BOARD)

    @property
    def pack(self) -> list[tuple[str, str, int]]:
        return [
            (row["item_id"], self._registry.item(row["item_id"])["display_name"], row["quantity"])
            for row in inventory_records(self._inventory.carried)
        ]

    @property
    def stock(self) -> list[tuple[str, str, int, int]]:
        return [
            (item_id, self._registry.item(item_id)["display_name"], offer["price_tickets"],
             offer["max_quantity"] - self._bought[item_id])
            for item_id, offer in self._offers.items()
        ]

    def _trade_guard(self, qty: int) -> str:
        # The interaction adapter owns proximity to the B.N.T.G. kiosk.
        if not self.active:
            return "Visit the B.N.T.G. Turnstile during an expedition."
        if type(qty) is not int or qty <= 0:
            return "Choose a positive whole quantity."
        return ""

    def buy(self, item_id: str, qty: int = 1) -> str:
        if reason := self._trade_guard(qty):
            return reason
        offer = self._offers.get(item_id) if isinstance(item_id, str) else None
        if not offer:
            return "The Turnstile does not stock that item."
        remaining = offer["max_quantity"] - self._bought[item_id]
        if qty > remaining:
            return f"Not enough stock. Remaining: {remaining}."
        cost = offer["price_tickets"] * qty
        if self._inventory.carried.quantity(TICKET) < cost:
            return f"Need {cost} Movie Tickets in your pack."

        # buy_item debits before checking capacity. Commit both changes or neither.
        pack = deepcopy(self._inventory.carried)
        try:
            buy_item(self._registry, TURNSTILE, item_id, qty, pack)
        except InventoryError:
            return "Backpack full or overweight. No tickets spent."
        self._inventory.carried = pack
        self._bought[item_id] += qty
        return f"Bought {qty}x {self._registry.item(item_id)['display_name']} for {cost} tickets."

    def sell(self, item_id: str, qty: int = 1) -> str:
        if reason := self._trade_guard(qty):
            return reason
        if item_id not in (SCRAP, BATTERY) or item_id in self._kit.item_ids:
            return "The Turnstile only buys scrap and batteries."
        if self._inventory.carried.quantity(item_id) < qty:
            return "Not enough in your pack."
        payment = sell_preview(self._registry, item_id, qty)
        if payment <= 0:
            return "No sell price for that item."
        pack = deepcopy(self._inventory.carried)
        pack.remove_item(item_id, qty)
        try:
            pack.add_item(self._registry, TICKET, payment)
        except InventoryError:
            return "No room for the tickets. Nothing sold."
        self._inventory.carried = pack
        return f"Sold {qty}x {self._registry.item(item_id)['display_name']} for {payment} tickets."

    @property
    def status(self) -> str:
        count = self._inventory.carried.quantity
        stored = sum(s.quantity for s in self._profile.personal.stacks)
        progress = contribution_statuses(self._registry, self._profile.hub_progress, BOARD)
        board = " ".join(
            f"{'T' if s.item_id == TICKET else 'S'} {s.contributed_quantity}/{s.required_quantity}"
            for s in progress
        )
        return (f"Tickets {count(TICKET)}  Scrap {count(SCRAP)}  Water {count(WATER)}  9mm {count(AMMO)}"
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
        # Only retire office claims once the at-risk snapshot is on disk.
        self._active = True
        try:
            self._save()
        except OSError:
            self._active = False
            return "Could not save. Deployment cancelled."
        self._office_opened.clear()
        self._inventory.carried = pack
        self._bought.clear()
        self._opened.clear()
        self._resupplied.clear()
        self._cache_rolls.clear()
        self._looted.clear()
        self._sanity = self._new_sanity()
        self.injuries = Injuries()
        return "Deployed to Service Halls."

    def _commit_office(self, pack: InventoryContainer, sanity: SanityState, opened: set[str]) -> bool:
        previous = self._inventory.carried, self._sanity, self._office_opened
        self._inventory.carried, self._sanity, self._office_opened = pack, sanity, opened
        try:
            self._save()
        except OSError:
            self._inventory.carried, self._sanity, self._office_opened = previous
            return False
        return True

    def office_searched(self, cache_id: str) -> bool:
        return isinstance(cache_id, str) and cache_id.strip() in self._office_opened

    def searched(self, cache_id: str) -> bool:
        return isinstance(cache_id, str) and cache_id.strip() in self._opened

    def resupplied(self, zone: str) -> bool:
        return isinstance(zone, str) and zone in self._resupplied

    def resupply(self, zone: str) -> str:
        if not self.active:
            return "Deploy first."
        if not isinstance(zone, str) or zone not in RESUPPLY:
            return "Unknown resupply site."
        if self.resupplied(zone):
            return "Emergency supplies already collected."
        return self._collect(zone, RESUPPLY[zone], resupply=True)

    def search_office(self, layer: int, cache_id: str) -> str:
        if self.active:
            return "Extract first."
        if type(layer) is not int or layer not in OFFICE_LAYERS:
            return "Unknown office layer."
        if not isinstance(cache_id, str) or not cache_id.strip():
            return "Missing cache ID."
        cache_id = cache_id.strip()
        if cache_id in self._office_opened:
            return "Cache already looted."
        return self._collect(cache_id, OFFICE_LAYERS[layer][1])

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
                table = self._zone_tables.get(cache_id, self._run["loot_table_id"])
                self._cache_rolls[cache_id] = roll_loot(self._registry, table)
            items = {self._cache_rolls[cache_id]: 1}
        return self._collect(cache_id, items)

    def _collect(self, cache_id: str, items: dict[str, int], *, resupply: bool = False) -> str:
        pack = deepcopy(self._inventory.carried)
        try:
            for item_id, count in items.items():
                pack.add_item(self._registry, item_id, count)
        except InventoryError:
            return "Backpack full."
        if self.active:
            self._inventory.carried = pack
            claims = self._resupplied if resupply else self._opened
            claims.add(cache_id)
            self._looted.extend(items)
        elif not self._commit_office(pack, self._sanity, self._office_opened | {cache_id}):
            return "Could not save. Cache untouched."
        return "Looted " + ", ".join(
            f"{n}x {self._registry.item(item)['display_name']}" for item, n in items.items()
        )

    def drink(self) -> str:
        if not self.active:
            return "Deploy first."
        return self._drink_water()

    def office_drink(self) -> str:
        if self.active:
            return "Extract first."
        return self._drink_water()

    def _drink_water(self) -> str:
        if not self._inventory.carried.quantity(WATER):
            return "No Almond Water."
        if self.sanity >= self._sanity.maximum:
            return "Sanity already full."
        if self.active:
            self._inventory.carried.remove_item(WATER)
            self._sanity.consume_almond_water()
        else:
            pack = deepcopy(self._inventory.carried)
            pack.remove_item(WATER)
            sanity = replace(self._sanity)
            sanity.consume_almond_water()
            if not self._commit_office(pack, sanity, self._office_opened):
                return "Could not save. Water not used."
        return f"Drank Almond Water. Sanity {self.sanity:.0f}."

    def office_tick(self, seconds: float, layer: int) -> str:
        if self.active or type(layer) is not int or layer not in OFFICE_LAYERS:
            return ""
        if type(seconds) not in (int, float) or seconds <= 0 or not math.isfinite(seconds):
            return ""
        # A finished field run can leave the HUD at zero until the next outing.
        if self.sanity <= self._sanity.minimum:
            self._sanity = self._new_sanity()
        was_low = self._sanity.is_low
        before = self.sanity
        self._drain(seconds * OFFICE_LAYERS[layer][0])
        if self.sanity <= self._sanity.minimum:
            empty = replace(self._inventory.carried, stacks=[])
            if not self._commit_office(empty, self._new_sanity(), self._office_opened):
                self._sanity.current = before
                return "Could not save. Office death not recorded."
            return "You died. Carried inventory lost."
        if self._sanity.is_low and not was_low:
            return "Low sanity. Drink Almond Water or return upstairs."
        return ""

    def tick(self, seconds: float) -> str:
        if not self.active or seconds <= 0 or not math.isfinite(seconds):
            return ""
        was_low = self._sanity.is_low
        self._drain(seconds)
        if self.sanity <= self._sanity.minimum:
            return self.die()
        if self._sanity.is_low and not was_low:
            return "Low sanity. Drink Almond Water or extract."
        return ""

    def _drain(self, seconds: float) -> None:
        self._sanity.drain_seconds(seconds)
        # Frame-sized drains can leave a tiny positive residue at a threshold.
        for threshold in (self._sanity.minimum, self._sanity.low_threshold):
            if math.isclose(self.sanity, threshold, rel_tol=0, abs_tol=1e-8):
                self._sanity.current = float(threshold)
                break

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
        if history:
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
