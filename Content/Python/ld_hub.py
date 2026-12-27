"""Dress the Level 0 station once per play world, never the editor map."""
import unreal as u

from faction_hub import BAYS, DIVIDER, PIVOT, SOLIDS, board
from ld_anchor_signal import _point
from ld_office_traces import _blocker, _scenery


def _signs(world, team):
    # Shipped maps predate neutral shared signs. Match exact captions only:
    # the M.E.G. archive sign *inside* Service Halls must not change.
    captions = {
        "M.E.G.     /     01   SERVICE HALLS": "01   /   SERVICE HALLS",
        "M.E.G.     /     KIT CONTROL": "KIT CONTROL",
        "SIGNAL LAMP   /   PROJECT": board(team).upper(),
        "STATION NOTICES": board(team).upper(),
    }
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.TextRenderActor):
        text = actor.get_component_by_class(u.TextRenderComponent)
        value = str(text.get_editor_property("text"))
        if value in captions:
            text.set_text(captions[value])


def _strip(world, x, y, bay):
    """One downward emitter between the two tubes on the cantilever."""
    call = u.get_default_object(u.GameplayStatics).call_method
    transform = u.Transform(location=[100*(x-.818), 100*y, 363], rotation=u.Rotator(pitch=-90))
    scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
    actor = call("BeginDeferredActorSpawnFromClass", (
        world, u.RectLight.static_class(), transform,
        u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, scale))
    if not actor:
        raise RuntimeError("Could not spawn field station light")
    lamp = actor.get_component_by_class(u.RectLightComponent)
    lamp.set_mobility(u.ComponentMobility.MOVABLE)
    lamp.set_cast_shadows(True)
    lamp.set_light_color(u.LinearColor(*bay.tube_color, 1.))
    lamp.set_editor_properties(dict(intensity_units=u.LightUnits.CANDELAS, intensity=bay.candelas,
                                    source_width=236., source_height=24., attenuation_radius=415.,
                                    specular_scale=.12, indirect_lighting_intensity=0.))
    call("FinishSpawningActor", (actor, transform, scale))
    return lamp


class HubView:
    def __init__(self, session):
        world, team = session.world, session.run.team
        self.bay = BAYS[team]
        x, y = PIVOT
        pivot = u.Vector(x*100, y*100, 0)
        self.divider = _scenery(world, DIVIDER, pivot)
        self.bench = _scenery(world, self.bay.model, pivot)
        for actor in (self.divider, self.bench):
            actor.set_actor_rotation(u.Rotator(yaw=-90), True)

        part = self.divider.get_component_by_class(u.StaticMeshComponent)
        for slot, path in (("meg", "Models/M_Field_" + team),
                           ("meg_trim", "Models/M_Field_" + team + "_trim"),
                           ("white", "M_Station_glow")):
            index = part.get_material_index(slot)
            material = u.load_asset("/Game/Expedition/" + path)
            if index < 0 or not material:
                raise RuntimeError("Missing station finish: " + slot)
            part.set_material(index, material)

        for dx, dy, width, depth, height in SOLIDS:
            actor = _blocker(world)
            actor.get_component_by_class(u.StaticMeshComponent).set_collision_profile_name("BlockAll")
            actor.set_actor_scale3d(u.Vector(width, depth, height))
            actor.set_actor_location(pivot + u.Vector(dx*100, dy*100, height*50), False, True)
        # The tube centre and the articulated desk lamp follow the Blender pivots.
        self.strip = _strip(world, x, y, self.bay)
        if team == "clippers":
            self.task = _point(world, x-.16, y-.945, 1.58, (1., .56, .25), 156., 7.)
            self.task.set_intensity(28.)
            self.task.set_visibility(True)
        _signs(world, team)
        u.log(f"LD: HUB {team} / {self.bay.model} ready")
