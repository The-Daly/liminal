"""Play-world outpost, loose supplies and inventory drops. Locations in metres."""
import math

import unreal as u

from expedition_run import AMMO, BATTERY, EMPTY_BOTTLE, RIFLE_AMMO, SHELLS, WATER
from expedition_scene import EYE
from expedition_drops import WorldDrop
from ld_anchor_signal import _point
from ld_office_traces import _blocker, _fit, _pivot, _scenery
from outpost_site import DOOR_X, FURNITURE, LOOSE, SITE, WALLS
import threshold

FLOOR = -SITE.layer * threshold.DEPTH
MODELS = {WATER: "Flask", EMPTY_BOTTLE: "Flask", BATTERY: "Battery", AMMO: "Rounds",
          RIFLE_AMMO: "Rounds", SHELLS: "Rounds"}


def _wall(world, x, y, width, depth, base=0., height=2.78):
    def slab(path, w, d, z, h):
        actor = _blocker(world)
        part = actor.get_component_by_class(u.StaticMeshComponent)
        part.set_collision_profile_name("BlockAll")
        part.set_material(0, u.load_asset("/Game/Expedition/" + path))
        actor.set_actor_scale3d(u.Vector(w, d, h))
        actor.set_actor_location(_pivot(SITE)+u.Vector(x*100, y*100, (z+h/2)*100), False, True)
        part.set_visibility(True)
        part.set_cast_shadow(True)
        actor.set_actor_hidden_in_game(False)

    slab("Surfaces/M_Halls_wallpaper", width, depth, base, height)
    if not base:
        slab("M_Station_skirting", width+.03, depth+.03, 0., .108)


def _outpost(world):
    for wall in WALLS:
        _wall(world, *wall)
    _wall(world, DOOR_X, -5., 2., .16, 2.21, .57)
    room = _scenery(world, "Outpost", _pivot(SITE))
    trail = _scenery(world, "OutpostTrail", _pivot(SITE))
    trail.get_component_by_class(u.StaticMeshComponent).set_cast_shadow(False)
    for footprint in FURNITURE:
        _fit(_blocker(world), room, footprint)
    bulb = _point(world, SITE.x-1.242, SITE.y-.425, FLOOR+1.145, (1., .57, .28), 235., 4.)
    bulb.set_intensity(24.)
    bulb.set_visibility(True)
    return room, trail, bulb


class GroundLoot:
    def __init__(self, session):
        self.session = session
        self.room, self.trail, self.bulb = _outpost(session.world)
        self.fixed = tuple(WorldDrop(key, session.run.loose_items[key], 1,
                                     SITE.x+dx, SITE.y+dy, FLOOR, SITE.layer)
                           for key, (dx, dy) in LOOSE.items())
        self.actors = {}
        self.rows = ()
        self.signature = None
        self.sync()

    def sync(self):
        run = self.session.run
        outpost = tuple(row for row in self.fixed if not run.active and not run.loose_claimed(row.id))
        if self.signature == (outpost, run.drops):
            return
        self.signature = outpost, run.drops
        self.rows = outpost + run.drops
        for key in self.actors.keys() - {row.id for row in self.rows}:
            self.actors.pop(key).destroy_actor()
        for row in self.rows:
            if row.id not in self.actors:
                name = "Loose" + MODELS.get(row.item_id, "Parcel")
                at = u.Vector(row.x*100, row.y*100, row.z*100+.6)
                self.actors[row.id] = _scenery(self.session.world, name, at)

    def clear(self, x, y, z):
        s = self.session
        return not u.SystemLibrary.line_trace_single(
            s.world, s.pawn.get_actor_location(), u.Vector(100*x, 100*y, 100*z+12),
            u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [s.pawn], u.DrawDebugTrace.NONE, True)

    def drop(self, row):
        s = self.session
        if s.transit or s.ramp is not None or s.return_at or s.elevation:
            return "Stand on level flooring first."
        pos = s.pawn.get_actor_location()
        z = pos.z/100 - EYE
        # Drop on the same floor. A short pawn-channel sweep also rejects
        # invisible furniture footprints that intentionally ignore Visibility.
        for delta in (0, 24, -24, 48, -48):
            yaw = math.radians(s.pc.get_control_rotation().yaw + delta)
            x, y = pos.x/100 + .98*math.cos(yaw), pos.y/100 + .98*math.sin(yaw)
            if not s.run.active and s.layer < 3 and threshold.fall_target(x-threshold.OFFSETS[s.layer], y):
                continue
            if any(r.layer == s.layer and math.hypot(r.x-x, r.y-y) < .36 for r in self.rows):
                continue
            blocked = u.SystemLibrary.sphere_trace_single_by_profile(
                s.world, pos, u.Vector(x*100, y*100, pos.z), 16., "Pawn", False,
                [s.pawn], u.DrawDebugTrace.NONE, True)
            if not blocked and self.clear(x, y, z):
                result = s.run.drop(row.key, row.quantity, x, y, z, s.layer, gun=s.combat.field)
                self.sync()
                return result
        return "No room to drop here. Face clear floor."

    def focus(self, x, y):
        s = self.session
        if s.terminal or s.inspect.active or s.transit or s.pc.get_control_rotation().pitch > -15:
            return None
        yaw = math.radians(s.pc.get_control_rotation().yaw)
        choices = []
        for row in self.rows:
            if row.layer != s.layer:
                continue
            dx, dy = row.x-x, row.y-y
            distance = math.hypot(dx, dy)
            if distance > 1.95 or not s.facing(dx, dy, True):
                continue
            across = abs(dx*math.sin(yaw)-dy*math.cos(yaw))
            if self.clear(row.x, row.y, row.z):
                choices.append((across+.13*distance, row))
        return min(choices, key=lambda pair: pair[0])[1] if choices else None

    def interact(self, row, pressed):
        s = self.session
        if "F" in pressed:
            result = s.run.claim_loose(row.id) if row.id in LOOSE else s.run.pickup(row.id)
            s.notify(result)
            self.sync()
            if row.id not in self.actors:
                s.hud.context.show()
                return
        name = s.run._registry.item(row.item_id)["display_name"]
        label = name if row.quantity == 1 else f"{name} x{row.quantity}"
        s.hud.context.show("F) Take", label, anchor=u.Vector(row.x*100, row.y*100, row.z*100+7))
