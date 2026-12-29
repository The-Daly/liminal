"""Local Service Halls run. Only safe-room state survives a restart."""

import json
import math
from collections import Counter
from copy import deepcopy
from dataclasses import asdict, replace
from hashlib import blake2s
from pathlib import Path
from tempfile import TemporaryDirectory

from convergence import Dispatch, ORDERS, utc_day
from economy_model import CURRENCY_ITEM_ID, buy_item, sell_preview
from expedition_drops import DropMixin, load_drops, outpost_part, outpost_weapon
from expedition_injury import VEST, Injuries
from extraction_model import can_extract, extract_destination
from faction_model import resolve_starting_loadout
from field_attachments import FittingMixin
from inventory_model import InventoryError, build_player_inventory
from item_registry import load_registry
from loot_model import roll_loot
from operator_appearance import Look
from operator_roster import by_key
from persistence_model import inventory_records, new_local_profile, profile_from_dict, profile_to_dict
from playable_loop_model import LoopOutcome, move_all_carried_to_personal
from project_board_model import contribute_all_possible, contribution_statuses, is_upgrade_complete
from room_catalog import CATALOG, find
from room_model import Home, LOFT_KIT, LOFT_PRICE
from survival_model import SanityState
from starter_packs import CATALOG as PACKS, find_pack


RUN = "run_level1_service_halls_v0"
BOARD = "hub_project_board_signal_lamp_v0"
TURNSTILE = "trader_the_turnstile_v0"
TICKET = CURRENCY_ITEM_ID
BATTERY = "item_battery_pack"
SCRAP = "item_scrap_metal"
WATER = "consumable_almond_water"
EMPTY_BOTTLE = "item_empty_bottle"
AMMO = "ammo_9mm_crude"
RIFLE_AMMO = "ammo_rifle_crude"
SHELLS = "ammo_shell_crude"
AMMO_BOXES = {"ammo_box_9mm_small": 12, "ammo_box_9mm_large": 24}
POUCH_CAP = 9
FIND_CAP = 8
MATERIALS = ("scrap", "wire", "cloth", "food", "paint")
PRINTS = {
    depth: sorted(k for k, item in CATALOG.items() if item.kind == "print" and item.depth == depth)
    for depth in (2, 3)
}
ARRIVAL = {TICKET: 5, SCRAP: 1, WATER: 1}
# One lost survey team's case per lower Level 0 annex. These are existing
# physical fixtures, not an extra claim or an automatic spawn grant.
SURVEY_CASES = {1: "annex-1-3-0", 2: "annex-2-2-1", 3: "annex-3-1-2"}
ARMED_CASES = {
    **{(depth, key): {"weapon_survey_rifle": 1, RIFLE_AMMO: 6}
       for depth, key in SURVEY_CASES.items()},
    (2, "annex-2-3-1"): {"weapon_pipe_shotgun": 1, SHELLS: 3},
    (3, "annex-3-2-2"): {"weapon_sawed_off": 1, SHELLS: 4},
}
# Existing case actors are candidate sites, not a stocked shelf in every bay.
# Keep the close landing case for each descent and put specialist finds farther in.
PART_CASES = {
    (2, "annex-2-1-2"): "attachment_light",
    (3, "annex-3-0-1"): "attachment_reflex",
    (3, "annex-3-1-3"): "attachment_scope",
}
OFFICE_CASES = frozenset({
    *ARMED_CASES, *PART_CASES,
    (1, "zero-1-0"), (2, "zero-2-0"), (3, "zero-3-0"),
    (3, "zero-3-2"), (3, "annex-3-3-3"),
})

# Emergency supplies are separate from the random cache in each optional wing.
RESUPPLY = {
    "Sump Gallery": {WATER: 1, AMMO: 2, SCRAP: 1, RIFLE_AMMO: 6},
    "Condensate Court": {WATER: 1, AMMO: 3, BATTERY: 1},
    "Relay Choir": {WATER: 2, AMMO: 4, BATTERY: 2, SHELLS: 3},
    "Lost Parcel Bay": {WATER: 2, AMMO: 5, BATTERY: 1, SCRAP: 2},
}
# Layer -> (seed sanity drain multiplier, guaranteed cache contents).
OFFICE_LAYERS = {
    1: (1.5, {TICKET: 2, WATER: 1}),
    2: (2.0, {TICKET: 4, WATER: 1, BATTERY: 1}),
    3: (3.0, {TICKET: 7, WATER: 1, BATTERY: 2, SCRAP: 2}),
}


class ExpeditionRun(FittingMixin, DropMixin):
    @property
    def loose_items(self):
        items = {"water": WATER, "battery": BATTERY, "outpost_rifle": outpost_weapon(self.cycle)[0]}
        if part := outpost_part(self.cycle):
            items["outpost_part"] = part
        return items

    def __init__(self, save_path: Path):
        self._path = Path(save_path)
        self._registry = load_registry()
        self._run = self._registry.run_states[RUN]
        # Tool-gated crates are not generic caches. Only bind the open containers.
        self._zone_tables = {
            c["zone_id"]: c["loot_table_id"] for c in self._registry.containers.values()
            if not c["required_tool_item_id"] and c["level_id"] == self._run["level_id"]
        }
        exists = self._path.exists()
        data = json.loads(self._path.read_text(encoding="utf-8")) if exists else {}
        self.home = Home.from_dict(data.get("home", {}))
        selected = by_key(data.get("persona"))
        self.persona: str | None = selected.key if selected else None
        self.look = selected.look if selected else Look.load(data.get("appearance"))
        slot = self._path.stem
        team = slot if slot in ORDERS else "meg"
        self._profile = (profile_from_dict(self._registry, data, extra_slots=self.home.bonus_slots)
                         if exists else new_local_profile(self._registry, "player_state_v0_" + team))
        if slot in ORDERS and slot != self.team:
            raise ValueError("Save slot and faction do not match")
        self.convergence = Dispatch.load(self.team, data.get("convergence"))
        cycle = data.get("cycle", 0)
        self.cycle = max(0, cycle) if type(cycle) is int else 0
        self._active = False
        # Updated from the pawn position, never restored as a raid flag.
        self.in_office = False
        self.pouch: dict[str, int] = {}
        self.finds: list[str] = []
        pouch = data.get("pouch")
        finds = data.get("finds")
        if not data.get("active"):
            if isinstance(pouch, dict):
                self.pouch = {k: min(POUCH_CAP, n) for k, n in pouch.items()
                              if k in self.home.stock and type(n) is int and n > 0}
            if isinstance(finds, list):
                for key in finds:
                    if (isinstance(key, str) and key in CATALOG
                            and key not in self.home.owned and key not in self.finds):
                        self.finds.append(key)
                        if len(self.finds) == FIND_CAP:
                            break

        self._inventory = build_player_inventory(self._registry, self._profile.player_state_id)
        self._inventory.personal = self._profile.personal
        bag = find_pack(self.team, data.get("backpack"))
        if bag and not data.get("active"):
            self._inventory.fit_pack(bag)
        self.pack_positions = data.get("pack_positions")
        self._wear_vest = data.get("wear_vest") is not False
        # Pre-grid saves may contain more long guns than fit. Preserve excess stacks
        # in a recovery queue, never silently grant them as loose currency or loot.
        self.recovery = []
        for stack in data.get("returned_loot", []) + data.get("recovery", []):
            try:
                self._inventory.carried.add_item(self._registry, stack["item_id"], stack["quantity"])
            except InventoryError:
                self.recovery.append(stack)
        self.fittings = self.valid_fittings(data.get("fittings", {}))
        self._kit = resolve_starting_loadout(self._registry, self._profile.faction_id)
        self._offers = {row["item_id"]: row for row in self._registry.traders[TURNSTILE]["stock"]}
        self._bought: Counter[str] = Counter()
        self.injuries = Injuries()
        self._sanity = self._new_sanity()
        self._office_opened = set(data.get("office_opened", []))
        self.drops = load_drops(self._registry, data.get("drops")) if not data.get("active") else ()
        claims = data.get("loose_claims")
        self._loose_claims = {k for k in self.loose_items if k in claims} if (
            not data.get("active") and isinstance(claims, list)) else set()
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
        data["home"] = self.home.to_dict()
        data["appearance"] = asdict(self.look)
        data["persona"] = self.persona
        if self.recovery:
            data["recovery"] = self.recovery
        data["cycle"] = self.cycle
        data["convergence"] = self.convergence.record()
        # Preserve individual stacks: two non-stackable relics cannot load as a pair.
        data["personal_storage"] = [asdict(s) for s in self._profile.personal.stacks]
        if not self.active:
            data["fittings"] = self.valid_fittings(self.fittings)
            data["backpack"] = self._inventory.backpack.key
            data["pack_positions"] = self.pack_positions
            data["wear_vest"] = self._wear_vest
            data["pouch"] = self.pouch
            data["finds"] = self.finds
            data["returned_loot"] = [asdict(s) for s in self._inventory.carried.stacks]
            data["office_opened"] = sorted(self._office_opened)
            data["drops"] = [asdict(d) for d in self.drops]
            data["loose_claims"] = sorted(self._loose_claims)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=self._path.parent) as directory:
            temp = Path(directory) / "profile.json"
            temp.write_text(json.dumps(data), encoding="utf-8")
            temp.replace(self._path)
        # Storing or losing the last matching item releases its reservation.
        # Wait for the atomic save so a failed transfer cannot detach a part.
        if not self.active:
            self.fittings = data["fittings"]

    def commit_office_pack(self, pack) -> bool:
        """Office shots spend from the saved pack, not the temporary raid kit."""
        return self.in_office and not self.active and self._commit(
            _inventory=replace(self._inventory, carried=pack))

    def _commit(self, **changes) -> bool:
        """Publish staged replacements together; callers leave the originals untouched."""
        previous = {name: getattr(self, name) for name in changes}
        for name, value in changes.items():
            setattr(self, name, value)
        try:
            self._save()
        except OSError:
            for name, value in previous.items():
                setattr(self, name, value)
            return False
        return True

    @property
    def team(self) -> str:
        return self._profile.faction_id

    @property
    def active(self) -> bool:
        return self._active

    @property
    def vest(self) -> bool:
        return self.active and self.vest_equipped

    @property
    def vest_equipped(self) -> bool:
        return self._wear_vest and self._inventory.carried.quantity(VEST) > 0

    def set_vest_equipped(self, enabled: bool) -> str:
        if type(enabled) is not bool or not self._inventory.carried.quantity(VEST):
            return "No padded vest in your pack."
        if self.active:
            self._wear_vest = enabled
        elif not self._commit(_wear_vest=enabled):
            return "Could not save. Equipment unchanged."
        return "Vest equipped." if enabled else "Vest stowed."

    def unpack_ammo(self, item_id: str) -> str:
        rounds = AMMO_BOXES.get(item_id)
        pack = deepcopy(self._inventory.carried)
        if not rounds or not pack.quantity(item_id):
            return "No sealed ammunition."
        pack.remove_item(item_id)
        try:
            pack.add_item(self._registry, AMMO, rounds)
        except InventoryError:
            return "Make room for loose rounds. Box retained."
        if self.active:
            self._inventory.carried = pack
        elif not self._commit(_inventory=replace(self._inventory, carried=pack)):
            return "Could not save. Box retained."
        return f"Unpacked {rounds} rounds."

    def discard(self, item_id: str, copy_index=None) -> str:
        """Only disposable items may leave the pack. Extraction retires the issue kit."""
        pack = deepcopy(self._inventory.carried)
        reserved = self._kit.item_ids.count(item_id) if self.active else 0
        if self.fitted_count(item_id) and pack.quantity(item_id) <= self.fitted_count(item_id):
            return "Remove the attachment before discarding it."
        if pack.quantity(item_id) <= reserved:
            return "Issued equipment cannot be discarded." if reserved else "Item unavailable."
        if copy_index is None:
            copy_index = pack.quantity(item_id)-1
        if type(copy_index) is not int or not 0 <= copy_index < pack.quantity(item_id):
            return "Item unavailable."
        pack.remove_item(item_id)
        fittings = self.without_copy(item_id, copy_index)
        if self.active:
            self._inventory.carried = pack
            self.fittings = self.valid_fittings(fittings)
        elif not self._commit(_inventory=replace(self._inventory, carried=pack), fittings=fittings):
            return "Could not save. Item retained."
        return "Discarded " + self._registry.item(item_id)["display_name"] + "."

    def save_pack_positions(self, positions) -> bool:
        # Cosmetic placement never authorizes loot, including on recovery from an old save.
        if self.active or positions == self.pack_positions:
            self.pack_positions = positions
            return True
        return self._commit(pack_positions=positions)

    def leave_field(self, *, sheltered: bool) -> bool:
        """A local session cannot simulate an unattended survivor after PIE ends."""
        if self.active:
            return self._finish(None)
        if sheltered:
            return self._commit()
        return self._commit(_inventory=self._lost_kit(),
                            convergence=self.convergence.failed(), pack_positions=None,
                            _sanity=self._new_sanity(), pouch={}, finds=[])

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
        return self.team == "meg" and is_upgrade_complete(self._registry, self._profile.hub_progress, BOARD)

    def refresh_dispatch(self):
        self.convergence = self.convergence.refresh(utc_day())

    def anchor_action(self):
        self.refresh_dispatch()
        contract = self.convergence
        after = contract.interact()
        if self.active or after == contract:
            return ""
        if not self._commit(convergence=after):
            return "Save unavailable. Anchor unchanged."
        if after.stage == "calibrate":
            return "Anchor installed. Press E again to calibrate."
        return f"{after.order.title}: return to the field station. [M] Route"

    def extract_dispatch(self):
        self.refresh_dispatch()
        contract = self.convergence
        if self.active or contract.stage != "return":
            return ""
        locker = deepcopy(self._inventory.personal)
        result = locker.store_with_overflow(self._registry, TICKET, contract.reward)
        if result.moved_quantity != contract.reward:
            return "Locker full. Make space and return to claim today's reward."
        if not self._commit(convergence=replace(contract, stage="paid"),
                            _profile=replace(self._profile, personal=locker),
                            _inventory=replace(self._inventory, personal=locker)):
            return "Save unavailable. Return to claim payment."
        return f"Extracted: {contract.order.title}. +{contract.reward} Movie Tickets in personal storage."

    @property
    def pack(self) -> list[tuple[str, str, int]]:
        return [
            (row["item_id"], self._registry.item(row["item_id"])["display_name"], row["quantity"])
            for row in inventory_records(self._inventory.carried)
        ]

    @property
    def speed_factor(self):
        inventory = self._inventory
        return inventory.backpack.speed_factor(inventory.carried.total_weight(self._registry))

    def _lost_kit(self):
        inventory = replace(self._inventory, carried=replace(self._inventory.carried, stacks=[]))
        inventory.apply_death()
        return inventory

    @property
    def pack_offers(self):
        return PACKS[self.team]

    def buy_pack(self, key):
        if reason := self._trade_guard(1):
            return reason
        bag = find_pack(self.team, key)
        if not bag or bag.rows <= self._inventory.backpack.rows:
            return "Choose a larger pack from your faction."
        if self._inventory.carried.quantity(TICKET) < bag.price:
            return f"Need {bag.price} Movie Tickets in your pack."
        self._inventory.carried.remove_item(TICKET, bag.price)
        self._inventory.fit_pack(bag)
        return f"Fitted {bag.label}. Extract to keep it."

    @property
    def stock(self) -> list[tuple[str, str, int, int]]:
        return [
            (item_id, self._registry.item(item_id)["display_name"], offer["price_tickets"],
             offer["max_quantity"] - self._bought[item_id])
            for item_id, offer in self._offers.items()
        ]

    @property
    def loft_available(self) -> bool:
        return self.team == "meg" and not (self.home.loft or self.home.loft_kit or
                    (self.active and self._bought[LOFT_KIT]))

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
        if item_id == LOFT_KIT:
            if self.team != "meg":
                return "This kit fits M.E.G. quarters only."
            if qty != 1 or not self.loft_available:
                return "Only one loft kit per room."
            pack = self._inventory.carried
            if pack.quantity(TICKET) < LOFT_PRICE:
                return f"Need {LOFT_PRICE} Movie Tickets in your pack."
            # A work order, not a registry stack. Only extraction delivers it.
            pack.remove_item(TICKET, LOFT_PRICE)
            self._bought[LOFT_KIT] = 1
            return f"Bought loft kit for {LOFT_PRICE} tickets. Extract to keep it."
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
            # Individual fittings need separate grid cells, even in one order.
            if self._registry.item(item_id).get("stackable"):
                buy_item(self._registry, TURNSTILE, item_id, qty, pack)
            else:
                for _ in range(qty):
                    buy_item(self._registry, TURNSTILE, item_id, 1, pack)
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
        progress = contribution_statuses(self._registry, self._profile.hub_progress, BOARD) if self.team == "meg" else ()
        board = " ".join(
            f"{'T' if s.item_id == TICKET else 'S'} {s.contributed_quantity}/{s.required_quantity}"
            for s in progress
        )
        return (f"Tickets {count(TICKET)}  Scrap {count(SCRAP)}  Water {count(WATER)}  9mm {count(AMMO)}"
                f" | Storage {stored}" + (f" | Lamp {board}" if progress else ""))

    def select_operator(self, key: str) -> bool:
        selected = by_key(key)
        if self.active or selected is None:
            return False
        return self._commit(look=selected.look, persona=selected.key)

    def fit(self, key, delta):
        if self.active:
            return False
        look = self.look.changed(key, delta)
        return look == self.look or self._commit(look=look, persona=None)

    def craft(self, key: str) -> str:
        if self.active:
            return "Extract first."
        home = deepcopy(self.home)
        result = home.craft(key)
        if home == self.home:
            return result
        delta = home.bonus_slots - self.home.bonus_slots
        personal = self._profile.personal
        if delta:
            personal = replace(personal, max_slots=personal.max_slots + delta)
        sanity = self._sanity
        if home.meals < self.home.meals:
            sanity = replace(sanity, current=float(sanity.maximum))
        if not self._commit(home=home, _sanity=sanity,
                            _profile=replace(self._profile, personal=personal),
                            _inventory=replace(self._inventory, personal=personal)):
            return "Could not save. Craft cancelled."
        return result

    def spend_paint(self) -> bool:
        pouch = self.pouch.copy()
        home = self.home
        if pouch.get("paint", 0):
            pouch["paint"] -= 1
            if not pouch["paint"]:
                del pouch["paint"]
        elif not self.active and home.stock["paint"]:
            home = deepcopy(home)
            home.stock["paint"] -= 1
        else:
            return False
        if self.active:
            self.pouch = pouch
            return True
        return self._commit(home=home, pouch=pouch)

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
        home, pouch = self.home, self.pouch
        if home.stock["paint"] and not pouch.get("paint"):
            home, pouch = deepcopy(home), pouch.copy()
            home.stock["paint"] -= 1
            pouch["paint"] = 1
        # Retire safe claims and any loaded paint in the same save as the cycle.
        if not self._commit(_active=True, cycle=self.cycle+1, home=home, pouch=pouch,
                            drops=(), _loose_claims=set()):
            return "Could not save. Deployment cancelled."
        self._office_opened.clear()
        self.in_office = False
        self._inventory.carried = pack
        self._bought.clear()
        self._opened.clear()
        self._resupplied.clear()
        self._cache_rolls.clear()
        self._looted.clear()
        self._sanity = self._new_sanity()
        self.injuries = Injuries()
        return "Deployed to Service Halls."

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
        if cache_id.startswith(("annex-", "zero-")) and (layer, cache_id) not in OFFICE_CASES:
            return "No supplies here."
        items = {**OFFICE_LAYERS[layer][1], **ARMED_CASES.get((layer, cache_id), {})}
        if part := PART_CASES.get((layer, cache_id)):
            items[part] = 1
        return self._collect(cache_id, items, depth=layer)

    def search_party(self, i: int, member) -> str:
        if not self.active:
            return "Deploy first."
        if member.alive:
            return "Surveyor still alive."
        marker = f"party:{i}"
        if member.looted or marker in self._opened:
            return "Surveyor already looted."
        result = self._collect(marker, member.loot)
        if marker in self._opened:
            member.looted = True
        return result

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

    def _salvage(self, token: str, depth: int) -> tuple[dict[str, int], list[str]]:
        pouch, finds = self.pouch.copy(), self.finds.copy()
        seed = f"{depth}:{self.cycle}:{token}".encode("utf-8")
        roll = blake2s(seed, digest_size=8).digest()
        for i in range(depth):
            material = MATERIALS[roll[i] % len(MATERIALS)]
            pouch[material] = min(POUCH_CAP, pouch.get(material, 0) + 1)
        key = find(depth, token, self.cycle)
        # Deeper offices also offer a print from that layer, even on a non-print roll.
        candidates = [key]
        if depth in PRINTS and CATALOG[key].kind != "print":
            prints = PRINTS[depth]
            candidates.insert(0, prints[roll[-1] % len(prints)])
        for key in candidates:
            if len(finds) < FIND_CAP and key not in self.home.owned and key not in finds:
                finds.append(key)
        return pouch, finds

    def _collect(self, cache_id: str, items: dict[str, int], *, resupply: bool = False,
                 depth: int = 1) -> str:
        pack = deepcopy(self._inventory.carried)
        try:
            for item_id, count in items.items():
                pack.add_item(self._registry, item_id, count)
        except InventoryError:
            return "Backpack full."
        token = f"resupply:{cache_id}" if resupply else cache_id
        pouch, finds = self._salvage(token, depth)
        if self.active:
            self._inventory.carried = pack
            self.pouch, self.finds = pouch, finds
            claims = self._resupplied if resupply else self._opened
            claims.add(cache_id)
            self._looted.extend(items)
        elif not self._commit(_inventory=replace(self._inventory, carried=pack),
                              _office_opened=self._office_opened | {cache_id},
                              pouch=pouch, finds=finds):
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
        if error := self._swap_bottle(WATER, EMPTY_BOTTLE):
            return error
        return f"Drank Almond Water. Sanity {self.sanity:.0f}. Empty bottle retained."

    def refill(self, source: str) -> str:
        """The scene verifies dispenser reach or actual water contact before use."""
        if source not in ("hub", "poolrooms") or self.active or self.in_office:
            return "Visit a faction dispenser or the Poolrooms."
        if not self._inventory.carried.quantity(EMPTY_BOTTLE):
            return "Carry an empty bottle to refill."
        return self._swap_bottle(EMPTY_BOTTLE, WATER) or "Refilled one bottle of Almond Water."

    def _swap_bottle(self, old, new):
        # Splitting a stack needs another 1x2 footprint; refilling adds weight.
        pack = deepcopy(self._inventory.carried)
        pack.remove_item(old)
        try:
            pack.add_item(self._registry, new)
        except InventoryError:
            return "Check pack space and weight. Bottle unchanged."
        sanity = replace(self._sanity)
        if old == WATER:
            sanity.consume_almond_water()
        if self.active:
            self._inventory.carried, self._sanity = pack, sanity
        elif not self._commit(_inventory=replace(self._inventory, carried=pack), _sanity=sanity):
            return "Could not save. Bottle unchanged."
        return ""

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
            if not self._commit(_inventory=self._lost_kit(), pack_positions=None,
                                convergence=self.convergence.failed(),
                                _sanity=self._new_sanity(), pouch={}, finds=[]):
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

    def _finish(self, exit_id: str | None) -> bool:
        profile = replace(self._profile, run_history=self._profile.run_history.copy())
        inventory = replace(self._inventory, carried=deepcopy(self._inventory.carried))
        home = self.home
        if exit_id is None:
            inventory.apply_death()
        else:
            if self._bought[LOFT_KIT]:
                home = replace(home, loft_kit=True)
            for item_id in self._kit.item_ids:
                inventory.carried.remove_item(item_id)
        profile.append_run(LoopOutcome(
            faction_id=self._profile.faction_id, run_state_id=RUN,
            extracted=exit_id is not None, died=exit_id is None,
            extraction_id=exit_id, destination_map=extract_destination(exit_id) if exit_id else None,
            looted_item_ids=tuple(self._looted), deposited_item_ids=(),
            completed_upgrades=tuple(sorted(self._profile.hub_progress.completed_upgrades)),
            remaining_sanity=self.sanity,
        ))
        return self._commit(_active=False, _profile=profile, _inventory=inventory, home=home, drops=(),
                            pack_positions=self.pack_positions if exit_id else None,
                            _wear_vest=self._wear_vest if exit_id else True,
                            convergence=self.convergence if exit_id else self.convergence.failed(),
                            pouch=self.pouch if exit_id else {}, finds=self.finds if exit_id else [])

    def extract(self, hidden: bool) -> str:
        if not self.active:
            return "No active expedition."
        availability = "Conditional" if hidden else "Stable"
        exit_id = next(key for key in self._run["extraction_ids"]
                       if self._registry.extractions[key]["availability"] == availability)
        # The seed specifies possession, not payment.
        if not can_extract(self._registry, exit_id, self._inventory.carried):
            return "Hidden booth requires a Movie Ticket."
        if not self._finish(exit_id):
            return "Could not save. Extraction cancelled."
        return "Extracted. Deposit loot in your room."

    def die(self) -> str:
        if not self.active:
            return "No active expedition."
        if not self._finish(None):
            return "Could not save. Death not recorded."
        return "You died. Carried inventory lost."

    def deposit(self) -> str:
        return self._bank(deposit=True)

    def bank(self) -> str:
        """Claim room rewards without moving the regular pack when opening the bench."""
        return self._bank(deposit=False)

    def _bank(self, *, deposit: bool) -> str:
        if self.active:
            return "Extract first."
        home = deepcopy(self.home)
        pouch, remaining = home.claim(self.pouch, self.finds)
        # Claim returns duplicates as leftovers. Already owned designs need no slot.
        finds = [key for key in remaining if key not in home.owned]
        inventory = self._inventory
        history = self._profile.run_history.copy()
        moved = []
        if deposit and inventory.carried.stacks:
            inventory = deepcopy(inventory)
            moved = move_all_carried_to_personal(self._registry, inventory)
        if moved and history:
            last = history[-1]
            history[-1] = replace(last, deposited_item_ids=last.deposited_item_ids + tuple(moved))
        changed = pouch != self.pouch or finds != self.finds
        if moved or changed:
            profile = replace(self._profile, personal=inventory.personal, run_history=history)
            if not self._commit(home=home, pouch=pouch, finds=finds,
                                _profile=profile, _inventory=inventory):
                return "Could not save. Deposit cancelled."
        if deposit:
            if inventory.carried.stacks:
                return ("Partial deposit. Overflow still carried." if moved
                        else "Storage full. Loot still carried.")
            if moved or changed:
                return "Loot deposited."
            return "Nothing to deposit."
        if pouch or finds:
            return "Room stock full. Overflow still carried."
        return "Room supplies banked." if changed else "Nothing to bank."

    def contribute(self) -> str:
        if self.team != "meg":
            return "Signal Lamp is an M.E.G. project."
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
