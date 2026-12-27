"""Dress existing survey cases and place sparse landmarks in the play world."""
from math import dist

import unreal as u

from expedition_scene import EYE
from ingress_sites import FINDS, LOCKERS, SCENES
from locker_phases import phase
from loot_arrangements import FIND_CUES, arrangement
from office_traces import IMPRINT, TRACES
from threshold import DEPTH


CULL_CM = 5500


def _model(actor, name, pivot):
    asset = u.load_asset("/Game/Expedition/Models/SM_LD_" + name)
    if not asset:
        raise RuntimeError("Missing Level 0 model: " + name)
    part = actor.get_component_by_class(u.StaticMeshComponent)
    part.set_mobility(u.ComponentMobility.MOVABLE)
    part.set_collision_profile_name("NoCollision")
    part.set_static_mesh(asset)
    part.set_cast_shadow(name != "Imprint")
    part.set_cull_distance(CULL_CM)
    actor.set_actor_location(pivot, False, True)
    actor.set_actor_enable_collision(False)
    return actor


def _spawn(world, pivot):
    call = u.get_default_object(u.GameplayStatics).call_method
    transform = u.Transform(location=pivot)
    scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
    actor = call("BeginDeferredActorSpawnFromClass", (
        world, u.StaticMeshActor.static_class(), transform,
        u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, scale))
    if not actor:
        raise RuntimeError("Could not spawn office scenery")
    call("FinishSpawningActor", (actor, transform, scale))
    return actor


def _scenery(world, name, pivot):
    return _model(_spawn(world, pivot), name, pivot)


def _pivot(site):
    return u.Vector(site.x*100, site.y*100, -site.layer*DEPTH*100)


def _blocker(world):
    actor = _spawn(world, u.Vector())
    part = actor.get_component_by_class(u.StaticMeshComponent)
    part.set_mobility(u.ComponentMobility.MOVABLE)
    part.set_static_mesh(u.load_asset("/Engine/BasicShapes/Cube"))
    part.set_collision_profile_name("BlockAll")
    part.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
    part.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN, u.CollisionResponseType.ECR_BLOCK)
    part.set_visibility(False)
    part.set_cast_shadow(False)
    actor.set_actor_hidden_in_game(True)
    return actor


# Ground footprint only. The projecting lamp arm and low rails are passable.
POSTS = {
    "IngressLamp": (.54, -.21, .53, .43),
    "IngressStop": (.05, -.19, .71, .38),
    "IngressCrossing": (.525, -.18, .74, .36),
}


def _fit(block, actor, footprint=None):
    if footprint:
        x, y, width, depth = footprint
    else:
        bounds = actor.get_component_by_class(u.StaticMeshComponent).get_editor_property("static_mesh").get_bounds()
        x, y = bounds.origin.x/100, bounds.origin.y/100
        width, depth = bounds.box_extent.x/50, bounds.box_extent.y/50
    center = actor.get_actor_location() + u.Vector(x*100, y*100, EYE*100)
    block.set_actor_location(center, False, True)
    block.set_actor_scale3d(u.Vector(width, depth, .22))
    block.set_actor_enable_collision(True)


class _FloorProps(dict):
    """Only keep the current annex's scenery and pawn blockers in the play world.

    A direct lookup can also request a particular pair before travelling there.
    """
    def __init__(self, world, sites):
        super().__init__()
        self.world = world
        self.sites = sites
        self.cycle = None

    def __missing__(self, key):
        site = self.sites[key]
        name = site.name if self.cycle is None else phase(key, self.cycle)
        actor = _scenery(self.world, name, _pivot(site))
        block = _blocker(self.world)
        _fit(block, actor, POSTS.get(name))
        self[key] = actor, block
        return self[key]

    def set_layer(self, layer):
        for key, site in self.sites.items():
            if site.layer == layer:
                if key not in self:
                    self.__missing__(key)
            elif key in self:
                for actor in self.pop(key):
                    actor.destroy_actor()


class OfficeTraces:
    def __init__(self, session):
        self.imprint = _scenery(session.world, "Imprint", u.Vector(IMPRINT[0]*100, IMPRINT[1]*100, 0))
        self.remnants = {}
        self.landmarks = _FloorProps(session.world, {s.name: s for s in SCENES})
        self.lockers = _FloorProps(session.world, dict(enumerate(LOCKERS)))
        self.lockers.cycle = session.run.cycle
        self.labels = {}
        self._pins = {}
        self.cycle = None
        for key, site in TRACES.items():
            tag = "LD_Supply_" + key
            floor = -site.layer * DEPTH
            pivot = u.Vector(site.x*100, site.wall_y*100, floor*100)
            _model(session.actors[tag], site.stocked, pivot)
            self.remnants[key] = _scenery(session.world, site.remnant, pivot)

            # As with the other cases, collision meets the eye-height flying pawn.
            # Preserve it after a search: the solid bag or cabinet is still there.
            block = session.actors[tag + "_Footprint"]
            center = u.Vector(site.x*100, (site.wall_y - site.depth/2)*100, (floor + EYE)*100)
            block.set_actor_location(center, False, True)
            block.set_actor_scale3d(u.Vector(site.width, site.depth, .22))

    def set_layer(self, layer):
        self.landmarks.set_layer(layer)
        self.lockers.set_layer(layer)

    def arrange(self, session, cycle):
        if self.cycle == cycle:
            return
        self.lockers.cycle = cycle
        for slot, (actor, block) in self.lockers.items():
            _model(actor, phase(slot, cycle), _pivot(LOCKERS[slot]))
            _fit(block, actor)
        for slot, (key, site) in enumerate(FINDS.items()):
            name, self.labels[key] = arrangement(slot, cycle)
            tag = "LD_Supply_" + key
            actor = _model(session.actors[tag], name, _pivot(site))
            offset = u.Vector(*(v * 100 for v in FIND_CUES[name]))
            self._pins[key] = actor.get_actor_location() + offset
            _fit(session.actors[tag+"_Footprint"], actor)
        self.cycle = cycle

    def find_anchor(self, session, key):
        """Require a clear camera ray in addition to the caller's pawn reach/side checks."""
        site = FINDS[key]
        if session.layer != site.layer or session.run.office_searched(key):
            return None
        eye = session.combat.camera.get_camera_location()
        # The nearest claim can be several bays away. Allow room for lean
        # beyond the 2.1 m pawn reach, but never cast across the whole floor.
        if dist((eye.x / 100, eye.y / 100), site.target) > 3.:
            return None
        # The eye can lean beyond a thin wall even with the pawn on the safe side.
        if eye.y >= site.y * 100 or (eye.x - site.x * 100) * site.side >= 74:
            return None
        pin = self._pins[key]
        if u.SystemLibrary.line_trace_single(
                session.world, eye, pin, u.TraceTypeQuery.TRACE_TYPE_QUERY1,
                False, [session.pawn], u.DrawDebugTrace.NONE, True):
            return None
        return pin

    def refresh(self, key, used):
        # The bags stay put. The locker and wreck swap to their open pose.
        if key in self.remnants:
            self.remnants[key].set_actor_hidden_in_game(TRACES[key].remnant != "Spill" and not used)
