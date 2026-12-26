"""One optional survey patrol per expedition. Metres, seconds, UE -X-facing meshes."""

from dataclasses import dataclass
from math import atan2, degrees, hypot, isfinite, sin
from random import Random

if __package__:
    from .service_halls_plan import CELL
else:
    from service_halls_plan import CELL


TEAMS = ("meg", "bntg", "clippers")
# Cell centres in the optional Sump, Parcel, Relay and Condensate loops only.
ROUTES = (
    ((-42, -7), (-37, -7)),
    ((67, -46), (67, -40)),
    ((84, 23), (84, 29)),
    ((46, 2), (52, 2)),
    ((40, -5), (46, -5)),
)
_SIGHT = 20.0
_HEARING = 14.0
_WINDUP = 1.35
_GROUP_GAP = 1.8
_FALL_TIME = .72


@dataclass
class Member:
    x: float
    y: float
    yaw: float
    weapon: str
    loot: dict[str, int]
    alive: bool = True
    fall: float = 0.
    looted: bool = False
    _sight: float = 0.
    _cooldown: float = 0.


def _pack(rng: Random, weapon: str) -> dict[str, int]:
    loot = {"consumable_almond_water": 1}
    if rng.random() < .24:
        loot["item_flashlight"] = 1
    if weapon == "pistol" or rng.random() < .18:
        loot["ammo_9mm_crude"] = rng.randint(1, 4)
    if rng.random() < .45:
        loot[rng.choice(("item_battery_pack", "item_scrap_metal", "item_chalk_bundle"))] = 1
    if rng.random() < .005:
        loot["relic_golden_admit_one_ticket"] = 1
    elif weapon == "pistol" and rng.random() < .08:
        loot["weapon_service_pistol"] = 1
    return loot


def _yaw(dx, dy):
    return degrees(atan2(-dy, -dx))


class Party:
    """A missing patrol has empty team and members. Never remove fallen members."""

    def __init__(self, seed: int, force: tuple[str, int] | None = None):
        self.team = ""
        self.members: list[Member] = []
        rng = Random(seed)
        if force is None:
            if rng.random() >= .25:
                return
            team = rng.choice(TEAMS)
            count = rng.choices((1, 2, 3, 4, 5), weights=(44, 31, 16, 7, 2))[0]
        else:
            team, count = force
            if team not in TEAMS or type(count) is not int or not 1 <= count <= 5:
                raise ValueError("Expected (meg, bntg or clippers, count from 1 to 5)")
        self.team = team
        (i, j), (u, v) = rng.choice(ROUTES)
        length = hypot(u-i, v-j) * CELL
        self._origin = i*CELL, j*CELL
        self._axis = (u-i)*CELL/length, (v-j)*CELL/length
        self._inset = 1 + (count-1)*1.1
        self._span = length - 2*self._inset
        self._travel = rng.uniform(0, 2*self._span)
        self._speed = rng.uniform(.65, .95)
        self._time = 0.
        self._discovered = False
        self._silent = rng.random() < .2
        self._alert = 0.
        self._warned = False
        self._gap = 0.
        for _ in range(count):
            weapon = "pistol" if rng.random() < .38 else "melee"
            self.members.append(Member(0., 0., 0., weapon, _pack(rng, weapon)))
        facing = self._place()
        for member in self.members:
            member.yaw = facing

    def _place(self):
        # Reflect the group centre at the inset, not each walker individually:
        # the staggered file keeps its spacing through a change of direction.
        dx, dy = self._axis
        outward = self._travel < self._span
        lead = self._inset + (self._travel if outward else 2*self._span-self._travel)
        for i, member in enumerate(self.members):
            if not member.alive:
                continue
            along = lead + (i - (len(self.members)-1)/2)*2.2
            across = (.64 if i % 2 else -.64) + .12*sin(.71*lead+i)
            member.x = self._origin[0] + along*dx - across*dy
            member.y = self._origin[1] + along*dy + across*dx
        return _yaw(dx, dy) if outward else _yaw(-dx, -dy)

    def _enemy(self, player_team):
        return player_team in TEAMS and player_team != self.team

    def hit(self, i: int, player_team: str) -> str:
        """Resolve one confirmed impact. The caller owns tracing and looting."""
        if not 0 <= i < len(self.members) or not self.members[i].alive:
            return ""
        if not self._enemy(player_team):
            return "Friendly patrol protected"
        self.members[i].alive = False
        return "Surveyor down"

    def tick(self, dt: float, x: float, y: float, player_team: str, noisy: bool,
             visible: set[int]) -> list[tuple[int, str]]:
        """Visibility is caller-supplied line of sight, never inferred from sound."""
        if not self.members or dt <= 0 or not all(map(isfinite, (dt, x, y))):
            return []
        self._time += dt
        self._gap = max(0., self._gap-dt)
        events = []
        enemy = self._enemy(player_team)
        distances = {}
        for i, member in enumerate(self.members):
            if not member.alive:
                member.fall = min(1., member.fall + dt/_FALL_TIME)
                continue
            distances[i] = hypot(x-member.x, y-member.y)
        seen = {i for i, d in distances.items() if i in visible and d <= _SIGHT}
        heard = {i for i, d in distances.items() if noisy and d <= _HEARING}
        if seen or heard:
            speaker = min(seen or heard, key=lambda i: (distances[i], i))
            if self._silent:
                pass
            elif seen and not self._discovered:
                events.append((speaker, "discover"))
                self._discovered = True
            elif not seen and not self._alert:
                events.append((speaker, "heard"))
            elif seen and enemy and not self._warned:
                events.append((speaker, "warn"))
                self._warned = True
            self._alert = 5.
        else:
            self._alert = max(0., self._alert-dt)
            if not self._alert:
                self._warned = False
                self._travel = (self._travel + dt*self._speed) % (2*self._span)

        facing = self._place()
        ready = []
        for i, distance in distances.items():
            member = self.members[i]
            member._cooldown = max(0., member._cooldown-dt)
            target = facing + 13*sin(self._time*.86 + i*2.1)
            if (i in seen or i in heard) and distance > .001:
                target = _yaw(x-member.x, y-member.y)
            delta = (target-member.yaw+180) % 360 - 180
            member.yaw += max(-145*dt, min(145*dt, delta))
            member.yaw = (member.yaw+180) % 360 - 180
            reach = 14. if member.weapon == "pistol" else 1.85
            if not enemy or i not in seen or distance > reach:
                member._sight = 0.
                continue
            # Even a long first frame cannot turn discovery into an instant strike.
            member._sight += min(dt, .25) if not member._sight else dt
            if member._sight >= _WINDUP and not member._cooldown:
                ready.append(i)
        if ready and not self._gap:
            i = min(ready, key=lambda idx: (-self.members[idx]._sight, distances[idx]))
            attacker = self.members[i]
            events.append((i, "fire" if attacker.weapon == "pistol" else "swing"))
            attacker._cooldown = 3.6
            attacker._sight = 0.
            self._gap = _GROUP_GAP
        return events
