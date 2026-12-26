"""Generate the standalone Level 1 expedition map from checked-in geometry."""
import math

import unreal as u

MAP = "/Game/Maps/LD_ServiceHalls_Expedition"
ROOT = "/Game/Expedition"
assets = u.EditorAssetLibrary
actors = u.get_editor_subsystem(u.EditorActorSubsystem)


def batch_class():
    name = "BP_HallBatch"
    path = ROOT + "/" + name
    if not assets.does_asset_exist(path):
        factory = u.BlueprintFactory()
        factory.set_editor_property("parent_class", u.Actor)
        bp = u.AssetToolsHelpers.get_asset_tools().create_asset(name, ROOT, u.Blueprint, factory)
        sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
        root = sub.k2_gather_subobject_data_for_blueprint(bp)[0]
        params = u.AddNewSubobjectParams(parent_handle=root, new_class=u.InstancedStaticMeshComponent,
                                         blueprint_context=bp)
        handle, error = sub.add_new_subobject(params)
        if str(error):
            raise RuntimeError(str(error))
        u.BlueprintEditorLibrary.compile_blueprint(bp)
        if not assets.save_loaded_asset(bp):
            raise RuntimeError(path)
    return assets.load_blueprint_class(path)


def spawn(kind, label, x=0, y=0, z=0, yaw=0):
    obj = actors.spawn_actor_from_class(kind, u.Vector(x*100, y*100, z*100), u.Rotator(yaw=yaw))
    obj.set_actor_label(label)
    return obj


def batch(kind, mesh, mat, key, instances):
    actor = spawn(kind, "Hall_" + key)
    component = actor.get_component_by_class(u.InstancedStaticMeshComponent)
    component.set_static_mesh(mesh)
    if mat:
        component.set_material(0, mat)
    component.add_instances(instances, False, True, False)
    if component.get_instance_count() != len(instances):
        raise RuntimeError("Batch instance mismatch: " + key)
    return component


PALETTE = {
    "ink": (.012,.016,.018), "metal": (.078,.1,.11), "rust": (.34,.096,.03),
    "concrete": (.21,.225,.20), "cement": (.39,.41,.35), "roof": (.19,.22,.20),
    "bone": (.58,.51,.32), "olive": (.135,.16,.094), "ochre": (.75,.39,.04),
    "skin": (.52,.28,.17), "blue": (.055,.16,.26), "white": (.82,.84,.74),
    "red": (.44,.03,.016), "teal": (.035,.29,.29),
    "glow": (.73,1,.88), "amber": (1,.39,.035), "alarm": (1,.03,.014), "mint": (.05,1,.52),
}


def material(key):
    name = "M_Station_" + key
    path = ROOT + "/" + name
    lib = u.MaterialEditingLibrary
    usage = u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES
    if assets.does_asset_exist(path):
        mat = assets.load_asset(path)
        if not lib.has_material_usage(mat, usage):
            lib.set_material_usage(mat, usage)
            if not assets.save_loaded_asset(mat, False):
                raise RuntimeError(name)
        return mat
    mat = u.AssetToolsHelpers.get_asset_tools().create_asset(name, ROOT, u.Material, u.MaterialFactoryNew())
    lib.set_material_usage(mat, usage)
    energy = 5.0 if key in ("glow","amber","alarm","mint") else .045
    for prop, factor, y in ((u.MaterialProperty.MP_BASE_COLOR, 1, 0),
                            (u.MaterialProperty.MP_EMISSIVE_COLOR, energy, 250)):
        rgb = lib.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -350, y)
        rgb.set_editor_property("constant", u.LinearColor(*(v * factor for v in PALETTE[key]), 1))
        if not lib.connect_material_property(rgb, "", prop):
            raise RuntimeError(name)
    lib.recompile_material(mat)
    if not assets.save_loaded_asset(mat):
        raise RuntimeError(name)
    return mat


def sign(text, x, y, z, yaw=-90, size=36):
    actor = spawn(u.TextRenderActor, text, x, y, z, yaw)
    comp = actor.get_component_by_class(u.TextRenderComponent)
    comp.set_editor_property("text", text)
    comp.set_editor_property("world_size", size)
    comp.set_editor_property("horizontal_alignment", u.HorizTextAligment.EHTA_CENTER)
    comp.set_cull_distance(4800)


def light(x, y, name="Strip", color=(.79,1,.91), intensity=1400):
    obj = spawn(u.PointLight, name, x, y, 3.62)
    comp = obj.get_component_by_class(u.PointLightComponent)
    comp.set_mobility(u.ComponentMobility.MOVABLE)
    comp.set_cast_shadows(False)
    comp.set_editor_property("intensity", intensity)
    comp.set_editor_property("attenuation_radius", 1320)
    comp.set_editor_property("max_draw_distance", 6000)
    comp.set_light_color(u.LinearColor(*color,1))
    if name != "Strip":
        obj.tags = [name]
    return obj


def atmosphere():
    volume = spawn(u.PostProcessVolume, "Service Halls / fluorescent spill")
    volume.tags = ["LD_Grade"]
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    for name, value in {
        "bloom_intensity": 1.48, "bloom_threshold": .58, "vignette_intensity": .41,
        "auto_exposure_bias": -.7, "color_saturation": u.Vector4(1,1,1,.82),
    }.items():
        settings.set_editor_property("override_" + name, True)
        settings.set_editor_property(name, value)
    volume.set_editor_property("settings", settings)
    haze = spawn(u.ExponentialHeightFog, "Service Halls / suspended dust")
    fog = haze.get_component_by_class(u.ExponentialHeightFogComponent)
    fog.set_fog_density(.046)
    fog.set_start_distance(500)
    fog.set_fog_max_opacity(.48)
    fog.set_fog_inscattering_color(u.LinearColor(.25,.30,.28,1))


def model_actor(label, name, x, y, z, yaw=0, mobile=False):
    model = assets.load_asset(ROOT+"/Models/SM_LD_"+name)
    if not model:
        raise RuntimeError("Missing expedition mesh " + name)
    actor = spawn(u.StaticMeshActor,label,x,y,z,yaw)
    actor.tags = [label]
    comp = actor.get_component_by_class(u.StaticMeshComponent)
    comp.set_mobility(u.ComponentMobility.MOVABLE if mobile else u.ComponentMobility.STATIC)
    comp.set_static_mesh(model)
    comp.set_collision_profile_name("NoCollision")
    actor.set_actor_enable_collision(False)
    if mobile:
        comp.set_cast_shadow(False)
    else:
        comp.set_cull_distance(5500)
    return actor


def crew(row,x,y):
    actor = model_actor("LD_Crew_"+row["id"],row["model"],x,y,0,row["yaw"])
    comp = actor.get_component_by_class(u.StaticMeshComponent)
    actor.set_actor_scale3d(u.Vector(row["width"],row["width"],row["height"]))
    for slot, finish in (("fabric",row["team"]),("trim",row["team"]+"_trim"),("patch",row["patch"])):
        mat = assets.load_asset(ROOT+"/Models/M_Field_"+finish)
        index = comp.get_material_index(slot)
        if not mat or index < 0:
            raise RuntimeError(f"{row['name']} missing {slot}/{finish}")
        comp.set_material(index, mat)
    # A simple collision proxy keeps bodies solid without tracing every pocket.
    blocker = spawn(u.StaticMeshActor,"Crew collision / "+row["name"],x,y,.83)
    proxy = blocker.get_component_by_class(u.StaticMeshComponent)
    proxy.set_static_mesh(u.load_asset("/Engine/BasicShapes/Cylinder"))
    blocker.set_actor_scale3d(u.Vector(.49,.49,1.66))
    proxy.set_collision_profile_name("BlockAll")
    proxy.set_cast_shadow(False)
    proxy.set_visibility(False)
    blocker.set_actor_hidden_in_game(True)


def build():
    from collections import defaultdict
    import expedition_scene as scene
    import expedition_range as annex
    from unreal_expedition_media import FINISH
    from expedition_threat import PARTS
    from expedition_wayfinding import signs

    world = u.EditorLoadingAndSavingUtils.new_blank_map(False)
    world.get_world_settings().set_editor_property("default_game_mode", u.GameModeBase)
    kind = batch_class()
    mesh = u.load_asset("/Engine/BasicShapes/Cube")
    mats = {key: material(key) for key in PALETTE}
    atmosphere()
    groups = defaultdict(list)
    panels = signs()
    for x,y,z,w,d,h,key in scene.furnished(panels):
        groups[key].append(u.Transform(location=[x*100,y*100,z*100], scale=[w,d,h]))
    for key, items in groups.items():
        mat = assets.load_asset(ROOT + "/Surfaces/M_Halls_" + key) if key in FINISH else mats[key]
        if not mat:
            raise RuntimeError("Missing surface: " + key)
        batch(kind, mesh, mat, key, items)

    def movable(tag, x, y, z, w, d, h, color, solid=False):
        actor = spawn(u.StaticMeshActor, tag, x,y,z)
        comp = actor.get_component_by_class(u.StaticMeshComponent)
        comp.set_mobility(u.ComponentMobility.MOVABLE)
        comp.set_static_mesh(mesh)
        comp.set_material(0, mats[color])
        actor.set_actor_scale3d(u.Vector(w,d,h))
        actor.tags = [tag]
        if not solid:
            comp.set_collision_profile_name("NoCollision")
            actor.set_actor_enable_collision(False)
        return actor

    for i, (x,y,z) in enumerate(annex.TARGETS):
        for j,(dx,dy,dz,w,d,h,key) in enumerate(annex.PLATE):
            movable(f"LD_Plate_{i}_{j}",x+dx,y+dy,z+dz,w,d,h,key)
    for key in ("ServicePistol","FieldGlove"):
        part = model_actor("LD_"+key,key,0,0,-5,mobile=True)
        part.set_actor_hidden_in_game(True)
    burst = movable("LD_Burst",0,0,-5,.085,.032,.032,"amber")
    burst.set_actor_hidden_in_game(True)
    flash = light(0,0,"LD_Flash",(1,.52,.14),0)
    flash.get_component_by_class(u.PointLightComponent).set_editor_property("attenuation_radius",300)
    light(*annex.BENCH)
    light(*annex.FIRING_LINE)
    light(51,32,color=(1,.82,.62),intensity=680)
    sign("RANGE    /    LOANS   [ E ]",24,41.30,2.64,-90,25)
    sign("TRAINING    /    RANGE",24,20,3.25,-90,32)
    sign("L    LOAD     /     LMB    FIRE",37.025,32,3.36,180,17)
    sign("RANGE    /    LOANS    >",24,12,3.18,-90,25)
    movable("LD_Bulkhead", 0,scene.DOOR_Y,1.55,3.2,.35,3.1,"blue",True)
    movable("LD_Signal", 2.65,scene.DOOR_Y-.35,2.75,.66,.2,.45,"mint").set_actor_hidden_in_game(True)
    fx,fy = scene.ZONES[scene.FLICKER]
    model_actor("LD_FlickerModel","Flicker",fx,fy,0,mobile=True)
    for index, (x,y,z,w,d,h,key) in enumerate(PARTS):
        hit = movable(f"LD_Stalker_{index}", fx+x,fy+y,z,w,d,h,key)
        hit.get_component_by_class(u.StaticMeshComponent).set_visibility(False)
        hit.set_actor_hidden_in_game(True)
    light(fx,fy,"LD_Flicker",(.9,1,.94),5800)
    for i,j in sorted(scene.floor()):
        if (i+j)%3 == 0 or (-10 <= j <= -7 and -1 <= i <= 1):
            if (i,j) == (3,4):
                continue
            light(i*scene.CELL,j*scene.CELL)
    for zone,(x,y) in scene.ZONES.items():
        if zone not in ("hub",scene.FLICKER):
            tint = {
                scene.BOOTH: (1,.65,.33),
                "abandoned_theater_corner": (1,.65,.33),
                "Sump Gallery": (.18,.84,.75),
                "Lost Parcel Bay": (1,.56,.18),
                "Relay Choir": (.36,.65,1),
                "Condensate Court": (.46,.84,1),
            }.get(zone, (.68,.84,1))
            light(x,y,color=tint)
            if zone == "Condensate Court":
                for dx,dy in ((6,3),(-3,6),(-6,-3),(3,-6)):
                    light(x+dx,y+dy,color=(.72,.91,1),intensity=720)
        if zone not in ("hub", "crawlspace_route"):
            sign(scene.LABELS[zone], x,y+.10,3.12,90,34)
            sign(scene.LABELS[zone], x,y-.10,3.12,-90,34)
    sign("M.E.G.     /     01   SERVICE HALLS",0,-60.4,3.44)
    sign("DEPLOY    [ E ]",0,-60.42,3.12,-90,26)
    sign("STORAGE    [ E ]",-8,-75,2.22,90,29)
    sign("SIGNAL LAMP   /   PROJECT",-5,-65.29,2.54,-90,24)
    sign("PERSONAL   /   01",-4,-71.1,2.56,0,28)
    for exit_id in (scene.STABLE, scene.BOOTH):
        x,y = scene.ZONES[exit_id]
        sign("RETURN   [ E ]",x+scene.EXIT_OFFSET,y+4.76,3.76)
    for row,x,y in scene.residents():
        crew(row,x,y)
        sign(row["name"],x,y,2.04,180,16)
        if row["id"] == scene.TRADER:
            sign("[I]   TRADE",x,y,2.32,180,17)
    for x,y,z,yaw,text,_ in panels:
        angle = math.radians(yaw)
        sign(text, x+.05*math.cos(angle),y+.05*math.sin(angle),z,yaw,24)
    spawn(u.PlayerStart,"Field Station",*scene.START,scene.EYE,90)
    u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(
        u.Vector(0,-7400,165),u.Rotator(yaw=90))
    actors.set_selected_level_actors([])
    if not u.EditorLoadingAndSavingUtils.save_map(world, MAP):
        raise RuntimeError("Map not saved")
    u.log(f"LD: BUILT {MAP}, {sum(map(len,groups.values()))} instances")


if __name__ == "__main__":
    build()
