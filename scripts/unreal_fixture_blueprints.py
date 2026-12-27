"""Author reusable ceiling-pivot troffers, without placing actors or changing maps.

Run build() in the UE editor after unreal_threshold_troffers.prepare(). Place
at the ceiling face (the old box centre plus half its height), not the lens.
Enumerate BP_Troffer_Flicker by class, not the session's single-actor LD_ index.
The standalone actor tag and RectLight component tag are intentionally distinct.
"""

import unreal as u

from threshold import HEIGHT
from threshold_fluorescence import BANKS, emitter
from unreal_threshold_troffers import FOLDER


_ASSETS = u.EditorAssetLibrary
_DATA = u.SubobjectDataBlueprintFunctionLibrary
_SLOTS = ("bank_a", "bank_b")
_W, _D = 1.188, .588
FLICKER_TAG = "Standalone_Troffer_Flicker"


def _mesh(state):
    path = f"{FOLDER}/SM_LD_Troffer_{state}"
    mesh = _ASSETS.load_asset(path)
    if not isinstance(mesh, u.StaticMesh):
        raise RuntimeError(f"Missing {path}; run unreal_threshold_troffers.prepare() first")
    materials = {str(slot.get_editor_property("material_slot_name")):
                 slot.get_editor_property("material_interface")
                 for slot in mesh.get_editor_property("static_materials")}
    for slot, bank in zip(_SLOTS, BANKS[state]):
        mat = materials.get(slot)
        if not mat or mat.get_name() != "M_Troffer_" + bank:
            raise RuntimeError(f"{path}: expected M_Troffer_{bank} on {slot}")
    return mesh


def _blueprint(name):
    path = FOLDER + "/" + name
    if _ASSETS.does_asset_exist(path):
        bp = _ASSETS.load_asset(path)
    else:
        factory = u.BlueprintFactory()
        factory.set_editor_property("parent_class", u.Actor)
        bp = u.AssetToolsHelpers.get_asset_tools().create_asset(name, FOLDER, u.Blueprint, factory)
    if not isinstance(bp, u.Blueprint):
        raise RuntimeError(f"Cannot author actor Blueprint at {path}")
    return bp


def _components(sub, bp):
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    if not handles:
        raise RuntimeError(f"{bp.get_name()}: no Blueprint root")
    found = {}
    for handle in handles:
        data = _DATA.get_data(handle)
        if not _DATA.is_scene_component(data) or _DATA.is_inherited_component(data):
            continue
        template = _DATA.get_object_for_blueprint(data, bp)
        for cls in (u.StaticMeshComponent, u.RectLightComponent):
            if isinstance(template, cls):
                if cls in found:
                    # UE 5.7 can return multiple handles to the same SCS template.
                    previous = found[cls][1].get_path_name()
                    if previous == template.get_path_name():
                        continue
                    raise RuntimeError(f"{bp.get_name()}: distinct templates {previous} and "
                                       f"{template.get_path_name()}")
                found[cls] = (handle, template)
    return handles[0], found


def _templates(sub, bp):
    root, found = _components(sub, bp)
    for cls in (u.StaticMeshComponent, u.RectLightComponent):
        if cls in found:
            continue
        parent = root if cls is u.StaticMeshComponent else found[u.StaticMeshComponent][0]
        params = u.AddNewSubobjectParams(parent_handle=parent, new_class=cls, blueprint_context=bp)
        handle, error = sub.add_new_subobject(params)
        if not _DATA.is_handle_valid(handle) or str(error):
            raise RuntimeError(f"{bp.get_name()}: cannot add {cls.__name__}: {error}")
        # Structural edits can invalidate previous handles and template objects.
        root, found = _components(sub, bp)
        if cls not in found:
            raise RuntimeError(f"{bp.get_name()}: missing new {cls.__name__} template")
    return found[u.StaticMeshComponent][1], found[u.RectLightComponent][1]


def _configure(body, light, mesh, state):
    body.set_static_mesh(mesh)
    body.set_collision_profile_name("NoCollision")
    body.set_cast_shadow(False)
    body.set_relative_location(u.Vector(0, 0, 0), False, False)
    body.set_relative_rotation(u.Rotator(), False, False)
    body.set_relative_scale3d(u.Vector(1, 1, 1))

    # Sample one ordinary Level 0 bay for all variants. The map omits Dead
    # emitters; the reusable BP keeps a matching light template at zero cd.
    profile = "Bright" if state == "Dead" else state
    x, y, z, _, intensity, tint, reach = emitter(0, 0, HEIGHT, _W, _D, 0, profile)
    if state == "Dead":
        intensity = 0.
    light.set_mobility(u.ComponentMobility.MOVABLE)
    offset = u.Vector(100*x, 100*y, 100*(z-HEIGHT))
    light.set_relative_location(offset, False, False)
    light.set_relative_rotation(u.Rotator(pitch=-90), False, False)
    light.set_cast_shadows(False)
    light.set_light_color(u.LinearColor(*tint, 1.))
    light.set_intensity_units(u.LightUnits.CANDELAS)
    # At -90 pitch local Y spans the short side, local Z the long side.
    light.set_editor_properties(dict(
        source_width=_D * (45 if state == "Half" else 91), source_height=_W * 94,
        intensity=intensity, attenuation_radius=float(reach), specular_scale=.08,
        component_tags=["LD_Troffer", "LD_Troffer_" + state],
    ))
    return intensity, offset


def _flicker_defaults(bp):
    cls = u.BlueprintEditorLibrary.generated_class(bp)
    if not cls:
        raise RuntimeError(f"{bp.get_name()}: no generated actor class")
    return u.get_default_object(cls)


def build():
    """Create or refresh all four fixtures. Return state -> saved asset path."""
    meshes = {state: _mesh(state) for state in BANKS}
    sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    paths = {}
    for state, mesh in meshes.items():
        name = "BP_Troffer_" + state
        bp = _blueprint(name)
        body, light = _templates(sub, bp)
        intensity, offset = _configure(body, light, mesh, state)
        if state == "Flicker":
            # LD_Troffer_Flicker on an actor is reserved for the map's ISM owner.
            actor = _flicker_defaults(bp)
            if not actor.actor_has_tag(FLICKER_TAG):
                actor.set_editor_property("tags", [*actor.get_editor_property("tags"), FLICKER_TAG])
        u.BlueprintEditorLibrary.compile_blueprint(bp)
        if state == "Flicker" and not _flicker_defaults(bp).actor_has_tag(FLICKER_TAG):
            raise RuntimeError(f"{name}: missing standalone actor tag after compilation")
        _, found = _components(sub, bp)
        body = found[u.StaticMeshComponent][1]
        light = found[u.RectLightComponent][1]
        actual = light.get_editor_property("intensity")
        location = light.get_editor_property("relative_location")
        if (body.get_editor_property("static_mesh") != mesh or
                light.get_editor_property("mobility") != u.ComponentMobility.MOVABLE or
                "LD_Troffer_" + state not in map(str, light.get_editor_property("component_tags")) or
                light.get_editor_property("intensity_units") != u.LightUnits.CANDELAS or
                abs(actual - intensity) > .001 or
                (location - offset).length() > .001 or
                abs(light.get_editor_property("relative_rotation").pitch + 90) > .01):
            raise RuntimeError(f"{name}: fixture defaults did not survive compilation")
        if not _ASSETS.save_loaded_asset(bp, only_if_is_dirty=False):
            raise RuntimeError(f"Cannot save {name}")
        paths[state] = FOLDER + "/" + name
        u.log(f"LD: {paths[state]} / {mesh.get_name()} / {light.get_class().get_name()} "
              f"{actual:.4f} cd (expected {intensity:.4f})")
    return paths


if __name__ == "__main__":
    build()
