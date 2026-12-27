"""Spatial view of carried stacks. Neither section owns items or grants capacity."""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from typing import TYPE_CHECKING, Sequence

if TYPE_CHECKING:
    from expedition_panel import Row


# Small supplies and unknown legacy items occupy a single square.
FOOTPRINTS = {
    "item_flashlight": (1, 2),
    "tool_meg_entity_scanner": (1, 2),
    "consumable_almond_water": (1, 2),
    "tool_bntg_crowbar": (1, 2),
    "tool_bntg_salvage_kit": (2, 1),
    "tool_clippers_camcorder": (2, 1),
    "ammo_9mm_crude": (1, 1),
    "ammo_shell_crude": (1, 1),
    "ammo_box_9mm_small": (2, 2),
    "ammo_box_9mm_large": (3, 2),
    "weapon_service_pistol": (3, 2),
    "weapon_sawed_off": (4, 1),
    "weapon_pipe_shotgun": (6, 1),
    "weapon_survey_rifle": (8, 2),
    "armor_scrap_padded_vest": (2, 2),
}


@dataclass(frozen=True)
class _Placement:
    uid: int
    key: str
    quantity: int  # Matching hint only; inventory rows always win.
    anchor: int
    rotated: bool = False

    def size(self, preview=False):
        w, h = FOOTPRINTS.get(self.key, (1, 1))
        return (h, w) if self.rotated != preview else (w, h)


class PackLayout:
    COLUMNS = 8
    PACK_ROWS = 6
    ROWS = PACK_ROWS + 1
    SLOTS = COLUMNS * ROWS
    MAX_STACKS = 12

    def __init__(self):
        self.cells: list[Row | None] = [None] * self.SLOTS
        self.occupancy: list[list[int | None]] = [[None] * self.COLUMNS for _ in range(self.ROWS)]
        self.cursor = 0
        self.held: int | None = None
        self._turn = False
        self._placed: dict[int, _Placement] = {}
        self._saved: list[_Placement] | None = None
        self._next_id = 1

    @classmethod
    def _area(cls, index, size):
        """Return an empty tuple for invalid rectangles, including row wraps."""
        if type(index) is not int or not 0 <= index < cls.SLOTS:
            return ()
        y, x = divmod(index, cls.COLUMNS)
        w, h = size
        if y == cls.PACK_ROWS:
            return (index,) if size == (1, 1) else ()
        if x + w > cls.COLUMNS or y + h > cls.PACK_ROWS:
            return ()
        return tuple(index + dy*cls.COLUMNS + dx for dy in range(h) for dx in range(w))

    def _at(self, index):
        if type(index) is int and 0 <= index < self.SLOTS:
            y, x = divmod(index, self.COLUMNS)
            return self._placed.get(self.occupancy[y][x])
        return None

    def origin(self, index: int) -> int | None:
        stack = self._at(index)
        return stack.anchor if stack else None

    def size(self, index: int) -> tuple[int, int]:
        """Includes the pending rotation; occupancy stays committed until E."""
        stack = self._at(index)
        return stack.size(stack.anchor == self.held and self._turn) if stack else (1, 1)

    def rotated(self, index: int) -> bool:
        stack = self._at(index)
        return bool(stack and stack.rotated != (stack.anchor == self.held and self._turn))

    def can_place(self, index: int) -> bool:
        source = self._at(self.held)
        if not source:
            return False
        size = self.size(self.held)
        area = self._area(index, size)
        if not area:
            return False
        if size == (1, 1):
            return self.size(index) == (1, 1)  # Empty or a legal E swap.
        return all(self.origin(i) in (None, self.held) for i in area)

    def _commit(self, pairs):
        cells = [None] * self.SLOTS
        occupancy = [[None] * self.COLUMNS for _ in range(self.ROWS)]
        for place, row in pairs:
            cells[place.anchor] = row
            for i in self._area(place.anchor, place.size()):
                y, x = divmod(i, self.COLUMNS)
                occupancy[y][x] = place.uid
        self._placed = {place.uid: place for place, _ in pairs}
        self.cells[:] = cells
        self.occupancy[:] = occupancy

    @classmethod
    @lru_cache(maxsize=4096)
    def _tile(cls, free, shapes):
        """Cover the first free pack square, or leave it for a single item."""
        if not shapes:
            return ()
        needed = sum(w*h for w, h in shapes)
        if needed > free.bit_count():
            return None
        first = free & -free
        index = first.bit_length() - 1
        for i, shape in enumerate(shapes):
            if i and shapes[i-1] == shape:
                continue
            w, h = shape
            for size in (shape, shape[::-1]) if w != h else (shape,):
                area = cls._area(index, size)
                if not area:
                    continue
                mask = sum(1 << j for j in area)
                if free & mask != mask:
                    continue
                tail = cls._tile(free ^ mask, shapes[:i] + shapes[i+1:])
                if tail is not None:
                    return ((index, size),) + tail
            # A full-width strip can always be moved to the top intact.
            if w == cls.COLUMNS:
                return None
        if needed < free.bit_count():
            return cls._tile(free ^ first, shapes)
        return None

    @classmethod
    def _compact(cls, pairs):
        limit = cls.PACK_ROWS * cls.COLUMNS
        shapes = []
        reserved = set()
        for place, _ in pairs:
            w, h = place.size()
            if (w, h) != (1, 1):
                shapes.append((max(w, h), min(w, h)))
            elif place.anchor >= limit:
                reserved.add(place.anchor)
        shapes.sort(key=lambda size: size[0]*size[1], reverse=True)
        plan = cls._tile((1 << limit)-1, tuple(shapes))
        if plan is None:
            raise ValueError("These stacks do not fit in the pack.")

        # Only the geometry is cached. Assign live rows and their stable IDs
        # afterwards, leaving manually stowed singles in their pouch slots.
        spots = {}
        for index, size in plan:
            reserved.update(cls._area(index, size))
            spots.setdefault((max(size), min(size)), []).append((index, size))
        singles = iter(i for i in range(cls.SLOTS) if i not in reserved)
        result = []
        for place, row in pairs:
            size = place.size()
            if size == (1, 1):
                if place.anchor < limit:
                    index = next(singles, None)
                    if index is None:
                        raise ValueError("Pack and pouch are full.")
                    place = replace(place, anchor=index)
            else:
                index, chosen = spots[max(size), min(size)].pop(0)
                place = replace(place, anchor=index, rotated=place.rotated ^ (chosen != size))
            result.append((place, row))
        return result

    def sync(self, rows: Sequence[Row]) -> None:
        """Keep existing positions, consuming each incoming stack exactly once."""
        pending = [row for row in rows if row.quantity > 0]
        if len(pending) > self.MAX_STACKS:
            raise ValueError(f"Pack has {len(pending)} stacks for {self.MAX_STACKS} stack slots")

        held = self._at(self.held)
        old = self._saved if self._saved is not None else list(self._placed.values())
        pairs = []
        matched = set()
        # Row has no stack ID. Reserve unchanged stacks before matching partial
        # ones so spending from one stack doesn't displace another of its kind.
        for exact in (True, False):
            for place in old:
                if place.uid in matched:
                    continue
                for pos, row in enumerate(pending):
                    if row.key == place.key and (not exact or row.quantity == place.quantity):
                        pairs.append((replace(place, quantity=row.quantity), pending.pop(pos)))
                        matched.add(place.uid)
                        break

        used = {i for p, _ in pairs for i in self._area(p.anchor, p.size())}
        for uid, row in enumerate(pending, self._next_id):
            place = _Placement(uid, row.key, row.quantity, -1)
            for i in range(self.SLOTS):
                area = self._area(i, place.size())
                if area and used.isdisjoint(area):
                    place = replace(place, anchor=i)
                    used.update(area)
                    break
            pairs.append((place, row))
        if any(p.anchor < 0 for p, _ in pairs):
            pairs = self._compact(pairs)
        self._commit(pairs)
        self._next_id += len(pending)
        self._saved = None
        self.held = self._placed[held.uid].anchor if held and held.uid in matched else None

    def snapshot(self) -> dict:
        """JSON-ready committed placements. No inventory or in-progress drag."""
        entries = self._saved if self._saved is not None else self._placed.values()
        return {"version": 1, "cursor": self.cursor, "stacks": [asdict(p) for p in entries]}

    def restore(self, data) -> bool:
        """Apply to current rows or defer to the first sync. Ignore bad saves atomically."""
        if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
            return False
        cursor, entries = data.get("cursor"), data.get("stacks")
        if (not self._area(cursor, (1, 1)) or not isinstance(entries, list)
                or len(entries) > self.MAX_STACKS):
            return False
        saved, used, ids = [], set(), set()
        for entry in entries:
            try:
                p = _Placement(**entry)
            except TypeError:
                return False
            if (type(p.uid) is not int or p.uid < 1 or p.uid in ids
                    or not isinstance(p.key, str) or not p.key
                    or type(p.quantity) is not int or p.quantity <= 0
                    or type(p.rotated) is not bool):
                return False
            area = self._area(p.anchor, p.size())
            if not area or not used.isdisjoint(area):
                return False
            used.update(area)
            ids.add(p.uid)
            saved.append(p)
        self._saved = saved
        self._next_id = max(self._next_id, max(ids, default=0)+1)
        self.cursor, self.held, self._turn = cursor, None, False
        if self._placed:
            self.sync([row for row in self.cells if row is not None])
        return True

    def select(self, index: int) -> None:
        """Mouse focus only. Ignore misses outside the grid."""
        if type(index) is int and 0 <= index < self.SLOTS:
            self.cursor = index

    def handle(self, pressed: set[str]) -> str:
        if "Q" in pressed:
            if self.held is None:
                return ""
            self.held = None
            return "Move cancelled."

        row, column = divmod(self.cursor, self.COLUMNS)
        column += ("Right" in pressed) - ("Left" in pressed)
        row += ("Down" in pressed) - ("Up" in pressed)
        self.cursor = (max(0, min(row, self.ROWS - 1)) * self.COLUMNS
                       + max(0, min(column, self.COLUMNS - 1)))
        if "R" in pressed and self.held is not None:
            self._turn = not self._turn
            return "Rotated. E place / Q cancel."
        if "E" not in pressed:
            return ""

        target = self.origin(self.cursor)
        if self.held is None:
            if target is None:
                return "Empty slot."
            self.held = self.cursor = target
            self._turn = False
            return f"Moving {self.cells[target].name}. R rotate / E place / Q cancel."

        source = self.held
        if not self.can_place(self.cursor):
            return "Does not fit. R rotate / Q cancel."
        if source == self.cursor and not self._turn:
            self.held = None
            return "Move cancelled."
        swap = target is not None and target != source
        pairs = []
        for place in self._placed.values():
            item = self.cells[place.anchor]
            if place.anchor == source:
                place = replace(place, anchor=self.cursor, rotated=self.rotated(source))
            elif swap and place.anchor == target:
                place = replace(place, anchor=source)
            pairs.append((place, item))
        self._commit(pairs)
        self.held = None
        return "Stacks swapped." if swap else "Stack moved."


def can_pack(keys: list[str]) -> bool:
    """Check carried geometry only. Pass one item ID per stack, not per unit."""
    if len(keys) > PackLayout.MAX_STACKS:
        return False
    pairs = [(_Placement(uid, key, 1, -1), None) for uid, key in enumerate(keys, 1)]
    try:
        PackLayout._compact(pairs)
    except ValueError:
        return False
    return True
