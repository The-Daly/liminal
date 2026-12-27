"""Map authoring only: share one actor across 16 fixed, independent lights."""
from collections import defaultdict

import unreal as u

SIZE = 16
PATH = "/Game/Expedition/Lighting/BP_FixedBank16"
PREFIX = "LD_FixedBank_"


def _blueprint():
    assets = u.EditorAssetLibrary
    if assets.does_asset_exist(PATH):
        bp = assets.load_asset(PATH)
    else:
        folder, name = PATH.rsplit("/", 1)
        factory = u.BlueprintFactory()
        factory.set_editor_property("parent_class", u.Actor)
        bp = u.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, u.Blueprint, factory)
        sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
        for _ in range(SIZE):
            root = sub.k2_gather_subobject_data_for_blueprint(bp)[0]
            args = u.AddNewSubobjectParams(parent_handle=root, new_class=u.RectLightComponent,
                                            blueprint_context=bp)
            _, error = sub.add_new_subobject(args)
            if str(error):
                raise RuntimeError(str(error))

    # Safe even during initial registration, before UE applies instance data.
    sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
    lib = u.SubobjectDataBlueprintFunctionLibrary
    for handle in sub.k2_gather_subobject_data_for_blueprint(bp):
        data = lib.get_data(handle)
        if lib.is_inherited_component(data):
            continue
        rect = lib.get_object_for_blueprint(data, bp)
        if isinstance(rect, u.RectLightComponent):
            rect.set_mobility(u.ComponentMobility.MOVABLE)
            rect.set_cast_shadows(False)
            rect.set_relative_rotation(u.Rotator(pitch=-90), False, False)
            rect.set_intensity_units(u.LightUnits.CANDELAS)
            rect.set_intensity(0.)
            rect.set_specular_scale(.08)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    if not assets.save_loaded_asset(bp, False):
        raise RuntimeError(PATH)
    return assets.load_blueprint_class(PATH)


def _configure(rect, state, source):
    # Use native setters. Editor property changes rerun the construction
    # script, invalidating *all* other component handles on a Blueprint.
    _,_,_,_,power,tint,reach,w,d = source
    rect.set_light_color(u.LinearColor(*tint, 1.))
    rect.set_intensity(power)
    rect.set_attenuation_radius(reach)
    rect.set_source_width(d*(45 if state=="Half" else 91))
    rect.set_source_height(w*94)


def _single(actors, state, index, source, shadow):
    x,y,z,pitch = source[:4]
    lamp = actors.spawn_actor_from_class(u.RectLight, u.Vector(x*100,y*100,z*100),
                                          u.Rotator(pitch=pitch))
    lamp.tags = [f"LD_Bank_{state}_{index}"]
    rect = lamp.get_component_by_class(u.RectLightComponent)
    rect.set_mobility(u.ComponentMobility.MOVABLE)
    rect.set_intensity_units(u.LightUnits.CANDELAS)
    rect.set_specular_scale(.08)
    rect.set_cast_shadows(shadow)
    _configure(rect, state, source)


def build(sources, shadows):
    """Group by floor and district. No distance switches or player tracking."""
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    kind = _blueprint()
    pending = defaultdict(list)
    count = 0
    for state, bank in sources.items():
        for index, source in enumerate(bank):
            x,y,z,pitch = source[:4]
            shadow = (state,index) in shadows
            if state == "Flicker" or shadow or pitch != -90.:
                _single(actors, state, index, source, shadow)
                continue
            pending[round(z),int(x//108),int(y//108)].append((state,index,source))

    for rows in pending.values():
        for start in range(0, len(rows), SIZE):
            chunk = rows[start:start+SIZE]
            if len(chunk) < SIZE:
                for state, index, source in chunk:
                    _single(actors, state, index, source, False)
                continue
            ox,oy,oz = chunk[0][2][:3]
            actor = actors.spawn_actor_from_class(kind, u.Vector(ox*100,oy*100,oz*100))
            actor.tags = [PREFIX + str(count)]
            lights = actor.get_components_by_class(u.RectLightComponent)
            if len(lights) != SIZE:
                raise RuntimeError("Invalid fixed bank component count")
            for rect, (state, index, source) in zip(lights, chunk):
                x,y,z = source[:3]
                rect.modify()
                _configure(rect, state, source)
                rect.set_relative_location(u.Vector((x-ox)*100,(y-oy)*100,(z-oz)*100), False, False)
            count += 1
    u.log(f"LD: FIXED BANKS {count} sharing {count*SIZE} light components; {(SIZE-1)*count} fewer actors")
