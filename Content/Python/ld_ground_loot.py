"""Play-world outpost, loose supplies and inventory drops. Locations in metres."""
import math
from functools import lru_cache
from time import monotonic

import unreal as u

from expedition_run import AMMO, BATTERY, EMPTY_BOTTLE, RIFLE_AMMO, SHELLS, WATER
from expedition_scene import EYE
from expedition_drops import WorldDrop
from field_attachments import slot_for
from armory_catalog import ANIMATED_ACTION
from armory_models import MESHES, PARTS, PROFILES, fitting_offset
from drop_contact import PAD, tile
from ld_anchor_signal import _point
from ld_focus import Sight
from ld_office_traces import CULL_CM, _blocker, _fit, _pivot, _scenery
from outpost_site import DOOR_X, FURNITURE, LOOSE, RIFLE_SPOT, SITE, WALLS
import threshold

FLOOR = -SITE.layer * threshold.DEPTH
REFRESH_M = 12.
LOAD_M = CULL_CM / 100 + REFRESH_M + 5.
MODELS = {WATER: "Flask", EMPTY_BOTTLE: "Flask", BATTERY: "Battery", AMMO: "PistolRounds",
          RIFLE_AMMO: "RifleRounds", SHELLS: "Shells",
          "ammo_box_9mm_small": "AmmoCarton", "ammo_box_9mm_large": "AmmoCase"}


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
        return actor

    yield slab("Surfaces/M_Halls_wallpaper", width, depth, base, height)
    if not base:
        yield slab("M_Station_skirting", width+.03, depth+.03, 0., .108)


def _outpost(world):
    actors = [actor for wall in WALLS for actor in _wall(world, *wall)]
    actors.extend(_wall(world, DOOR_X, -5., 2., .16, 2.21, .57))
    room = _scenery(world, "Outpost", _pivot(SITE))
    trail = _scenery(world, "OutpostTrail", _pivot(SITE))
    trail.get_component_by_class(u.StaticMeshComponent).set_cast_shadow(False)
    for footprint in FURNITURE:
        block = _blocker(world)
        _fit(block, room, footprint)
        actors.append(block)
    bulb = _point(world, SITE.x-1.242, SITE.y-.425, FLOOR+1.145, (1., .57, .28), 235., 4.)
    bulb.set_intensity(24.)
    bulb.set_visibility(True)
    return room, trail, bulb, (*actors, room, trail, bulb.get_owner())


@lru_cache(maxsize=256)
def _floor_extent(item, fittings=()):
    """Measure the complete side-on silhouette in metres, not the model pivot."""
    if item not in MESHES and item not in PARTS:
        return .18, .18
    names = MESHES.get(item) or (PARTS[item],)
    limits = []
    for name in (*names, *(PARTS[p] for p in fittings)):
        bounds = u.load_asset("/Game/Expedition/Models/SM_LD_"+name).get_bounds()
        center = bounds.origin
        if name not in names:
            center += u.Vector(*fitting_offset(PROFILES[item],name))
        limits.append((center-bounds.box_extent, center+bounds.box_extent))
    # _equipment rolls the assembly 90 degrees and centres the resulting bounds.
    return tuple((max(getattr(hi,a) for _,hi in limits) -
                  min(getattr(lo,a) for lo,_ in limits))/200 + .03 for a in ("x","z"))


def equipment_model(world, item, at, fittings=()):
    """One actor for the whole assembly, with all pieces on the same pivot."""
    name, *extras = MESHES[item] if item in MESHES else (PARTS[item],)
    actor = _scenery(world, name, at)
    extras.extend(PARTS[part] for part in fittings)
    for extra in extras:
        offset = fitting_offset(PROFILES.get(item), extra)
        piece = actor.call_method("AddComponentByClass", (
            u.StaticMeshComponent.static_class(), False, u.Transform(location=u.Vector(*offset)), False))
        piece.set_mobility(u.ComponentMobility.MOVABLE)
        piece.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        piece.set_static_mesh(u.load_asset("/Game/Expedition/Models/SM_LD_"+extra))
        piece.set_cull_distance(CULL_CM)
    return actor


def _equipment(world, item, at, fittings=()):
    """Rest the field model on its side, correcting for off-centre mounting pivots."""
    actor = equipment_model(world, item, at, fittings)
    # Rest the flat side on the carpet, not the protruding bolt handle.
    bolt_up = item.removeprefix("weapon_ld_") in ANIMATED_ACTION
    rotation = u.Rotator(roll=-90, yaw=180) if bolt_up else u.Rotator(roll=90)
    actor.set_actor_rotation(rotation, False)
    center, half = actor.get_actor_bounds(False)
    actor.set_actor_location(at + (at-center) + u.Vector(0,0,half.z),False,True)
    return actor


def exhibit_contact(world, actor, key, *, rack=False):
    """Project a single display mesh onto the rack slats or the floor."""
    center, half = actor.get_actor_bounds(False)
    material = u.load_asset("/Game/Expedition/M_LD_DropContact")
    return _project_contact(world, material, key, center.x, center.z if rack else center.y,
                            half.x*(1+2*PAD), (half.z if rack else half.y)*(1+2*PAD),
                            None if rack else center.z-half.z)


def _project_contact(world, material, key, x, across, w, h, floor_z, *, reverse=False):
    if floor_z is None:
        # The upper and lower rack slats share a plane in meg_west.
        point = u.Vector(x, -530.5, across)
        rotation = u.Rotator(yaw=-90, roll=-90)
        size = u.Vector(2., h, w)
    else:
        point = u.Vector(x, across, floor_z)
        # Reverse the projection through the thin carpet plane so the atlas
        # silhouette reflects along the barrel without flipping the sights.
        rotation = u.Rotator(pitch=90 if reverse else -90)
        size = u.Vector(.65, h, w)
    decal = u.GameplayStatics.spawn_decal_at_location(world,material,size,point,rotation,0.)
    decal.set_fade_screen_size(.006)
    decal.create_dynamic_material_instance().set_vector_parameter_value(
        "Tile",u.LinearColor(*tile(key)))
    return decal


def assembly_contacts(world, actor, weapon, fittings=(), *, floor_z=None):
    """Project the body and fitted parts onto either the carpet or the range slats."""
    material = u.load_asset("/Game/Expedition/M_LD_DropContact")
    pivot = actor.get_actor_location()
    reverse = floor_z is not None and abs(actor.get_actor_rotation().yaw) > 90
    scale = actor.get_actor_scale3d().x
    for item in (weapon, *fittings):
        names = MESHES.get(item) or (PARTS[item],)
        offset = u.Vector()
        if item != weapon:
            offset = u.Vector(*fitting_offset(PROFILES[weapon],names[0]))
        bounds = [u.load_asset("/Game/Expedition/Models/SM_LD_"+name).get_bounds()
                  for name in names]
        def span(axis):
            low = min(getattr(b.origin,axis)-getattr(b.box_extent,axis) for b in bounds)
            high = max(getattr(b.origin,axis)+getattr(b.box_extent,axis) for b in bounds)
            return ((low+high)*.5 + getattr(offset,axis))*scale, (high-low)*(.5+PAD)*scale

        x,w = span("x")
        z,h = span("z")
        if floor_z is None:
            # Wall cradle yaw reverses local X, including off-centre mounts.
            yield _project_contact(world, material, item, pivot.x-x, pivot.z+z, w, h, None)
        else:
            along = pivot.x-x if reverse else pivot.x+x
            yield _project_contact(world, material, item, along, pivot.y+z, w, h,
                                   floor_z, reverse=reverse)


class GroundLoot:
    def __init__(self, session):
        self.session = session
        self.room = self.trail = self.bulb = None
        self._outpost = ()
        self.fixed = ()
        self._cycle = None
        self.actors = {}
        self.contacts = {}
        self._detail_key = None
        self._detail_until = 0.
        self.rows = ()
        self._fixed = self._local = ()
        self._layer = self._drops = self._origin = None
        self.sync()

    def _detail(self, key):
        """Only the targeted assembly needs inspection-quality textures."""
        if key == self._detail_key:
            return
        for target, enabled in ((self._detail_key, False), (key, True)):
            if target is not None:
                for mesh in self.actors[target].get_components_by_class(u.StaticMeshComponent):
                    # PIE editor notifications reconstruct the root actor and
                    # strip runtime magazine and attachment components.
                    mesh.set_editor_property("force_mip_streaming", enabled,
                                             notify_mode=u.PropertyAccessChangeNotifyMode.NEVER)
        self._detail_key = key

    def _remove(self,key):
        if key == self._detail_key:
            self._detail(None)
        for decal in self.contacts.pop(key,()):
            decal.destroy_component(decal)
        self.actors.pop(key).destroy_actor()

    def sync(self, pos=None):
        """Accept an optional pawn location in UE cm. Only actors are transient."""
        s = self.session
        run = s.run
        # Modal screens skip focus(). Expire requests even when the pawn stands still.
        if self._detail_key is not None and monotonic() >= self._detail_until:
            self._detail(None)
        changed = self._layer != s.layer
        if changed:
            s.traces.set_layer(s.layer)
            for actor in self._outpost:
                actor.destroy_actor()
            self._outpost = ()
            self.room = self.trail = self.bulb = None
            if s.layer == SITE.layer:
                self.room, self.trail, self.bulb, self._outpost = _outpost(s.world)
            self._layer = s.layer

        # DropMixin replaces its immutable tuple on a successful transaction.
        # Empty layers need neither a pawn location nor a scan of saved drops.
        if changed or self._drops is not run.drops:
            self._drops = run.drops
            self._local = tuple(row for row in run.drops if row.layer == s.layer)
            self._origin = None
            changed = True
        fixed = ()
        if self._outpost and not run.active:
            if self._cycle != run.cycle:
                # A new visit can keep the same claim key but change the mesh.
                rotating = {"outpost_rifle": RIFLE_SPOT, "outpost_part": RIFLE_SPOT}
                for key in rotating:
                    if key in self.actors:
                        self._remove(key)
                items = run.loose_items
                self.fixed = tuple(WorldDrop(key, items[key], 1,
                                             SITE.x+dx, SITE.y+dy, FLOOR, SITE.layer, parts)
                                   for key, (dx,dy) in {**LOOSE, **rotating}.items()
                                   if key in items and (parts := run.loose_fittings(key)) is not None)
                self._cycle = run.cycle
            fixed = tuple(row for row in self.fixed if not run.loose_claimed(row.id))
        if not changed and self._fixed == fixed and not self._local:
            return

        rows = fixed
        if self._local:
            if pos is None:
                pos = s.pawn.get_actor_location()
            xy = pos.x/100, pos.y/100
            if self._fixed == fixed and self._origin and math.dist(xy, self._origin) < REFRESH_M:
                return
            self._origin = xy
            # Preload outside mesh draw range and retain an extra band on exit.
            rows += tuple(row for row in self._local
                          if math.hypot(row.x-xy[0], row.y-xy[1]) <=
                          LOAD_M + (REFRESH_M if row.id in self.actors else 0))
        self._fixed = fixed
        self.rows = rows
        for key in self.actors.keys() - {row.id for row in self.rows}:
            self._remove(key)
        for row in self.rows:
            if row.id not in self.actors:
                at = u.Vector(row.x*100, row.y*100, row.z*100+.25)
                if row.item_id in MESHES or row.item_id in PARTS:
                    self.actors[row.id] = _equipment(s.world, row.item_id, at, row.fittings)
                    self.contacts[row.id] = tuple(assembly_contacts(
                        s.world, self.actors[row.id], row.item_id, row.fittings, floor_z=row.z*100))
                else:
                    name = "Loose" + MODELS.get(row.item_id, "Parcel")
                    self.actors[row.id] = _scenery(s.world, name, at)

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
        fitted = s.run.fittings.get(row.fit_key, ())
        half, depth = _floor_extent(row.key, fitted)
        # Drop on the same floor. A short pawn-channel sweep also rejects
        # invisible furniture footprints that intentionally ignore Visibility.
        for delta in (0, 24, -24, 48, -48):
            yaw = math.radians(s.pc.get_control_rotation().yaw + delta)
            x, y = pos.x/100 + .98*math.cos(yaw), pos.y/100 + .98*math.sin(yaw)
            if not s.run.active and s.layer < 3 and any(
                    threshold.fall_target(x+dx-threshold.OFFSETS[s.layer], y+dy)
                    for dx in (-half,0,half) for dy in (-depth,0,depth)):
                continue
            if any(r.layer == s.layer and abs(r.y-y)<depth+_floor_extent(r.item_id,r.fittings)[1]
                   and abs(r.x-x)<half+_floor_extent(r.item_id,r.fittings)[0] for r in self.rows):
                continue
            blocked = u.SystemLibrary.sphere_trace_single_by_profile(
                s.world, pos, u.Vector(x*100, y*100, pos.z), 16., "Pawn", False,
                [s.pawn], u.DrawDebugTrace.NONE, True)
            if not blocked and row.key in MESHES:
                blocked = u.SystemLibrary.box_trace_single_by_profile(
                    s.world, u.Vector(x*100,y*100,z*100+10),
                    u.Vector(x*100,y*100,z*100+6), u.Vector(half*100,depth*100,4),
                    u.Rotator(), "Pawn", False,
                    [s.pawn], u.DrawDebugTrace.NONE, True)
            if not blocked and self.clear(x, y, z):
                result = s.run.drop(row.key, row.quantity, x, y, z, s.layer, gun=s.combat.field,
                                    copy_index=row.copy_index)
                self.sync()
                return result
        return "No room to drop here. Face clear floor."

    def focus(self, x, y):
        s = self.session
        if not self.rows or s.terminal or s.inspect.active or s.transit:
            self._detail(None)
            return None
        sight = None
        best, score = None, math.inf
        for row in self.rows:
            if row.layer != s.layer:
                continue
            dx, dy = row.x-x, row.y-y
            distance = math.hypot(dx, dy)
            if distance > 1.95:
                continue
            if sight is None:
                sight = Sight(s)
            if distance >= score or not sight.prop(self.actors[row.id], .065):
                continue
            if self.clear(row.x, row.y, row.z):
                best, score = row, distance
        if best and best.id in self.contacts:
            self._detail(best.id)
            self._detail_until = monotonic() + .5
        else:
            self._detail(None)
        return best

    def interact(self, row, pressed):
        s = self.session
        if "F" in pressed:
            result = s.run.claim_loose(row.id) if row.id in s.run.loose_items else s.run.pickup(row.id)
            s.notify(result)
            self.sync()
            if row.id not in self.actors:
                s.hud.context.show()
                return
        name = s.run._registry.item(row.item_id)["display_name"]
        label = name if row.quantity == 1 else f"{name} x{row.quantity}"
        fitted = tuple((slot_for(part), s.run._registry.item(part)["display_name"])
                       for part in row.fittings)
        s.hud.context.show("F) Take", label, raised=row.item_id in MESHES, fitted=fitted)
