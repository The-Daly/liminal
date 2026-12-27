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
    "hotel_plaster":(.64,.61,.57), "hotel_seam":(.19,.18,.17),
    "hotel_black":(.012,.011,.01), "hotel_curtain":(.085,.099,.089),
    "hotel_silver":(.36,.37,.35), "hotel_lit":(1.,.70,.20),
    "hotel_cove":(.47,.45,.42), "hotel_ceiling":(.75,.73,.70),
    "hotel_wood":(.28,.165,.09), "hotel_wood_dark":(.175,.098,.047),
    "hotel_wood_light":(.38,.26,.15), "hotel_green":(.14,.18,.038),
    "hotel_tile":(.54,.49,.43), "hotel_joint":(.26,.22,.17),
    "trim_zero":(.42,.357,.195),"skirting":(.135,.102,.031),
    "ink": (.012,.016,.018), "metal": (.078,.1,.11), "rust": (.34,.096,.03),
    "void": (0.,0.,0.),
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
    if key=="void":
        mat.set_editor_property("shading_model",u.MaterialShadingModel.MSM_UNLIT)
    lib.set_material_usage(mat, usage)
    energy = 5.0 if key in ("glow","amber","alarm","mint") else .045
    if key.startswith("hotel_"):
        energy = 1.35 if key == "hotel_lit" else .012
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


def shaft_material(layer=0):
    from unreal_threshold_weave import build_return
    return build_return(layer)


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
    if name not in ("Strip","Office"):
        obj.tags = [name]
    return obj


def atmosphere():
    volume = spawn(u.PostProcessVolume, "Service Halls / fluorescent spill")
    volume.tags = ["LD_Grade"]
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    for name, value in {
        "bloom_intensity": 1.62, "bloom_threshold": .50, "vignette_intensity": .41,
        "ambient_occlusion_intensity": 1.25, "ambient_occlusion_radius": 62.,
        "auto_exposure_bias": -.7, "color_saturation": u.Vector4(1,1,1,.82),
    }.items():
        settings.set_editor_property("override_" + name, True)
        settings.set_editor_property(name, value)
    volume.set_editor_property("settings", settings)
    # The black aperture should not cause automatic gain to wash out the room.
    pits = spawn(u.PostProcessVolume, "Threshold / shaft exposure")
    pits.tags = ["LD_PitGrade"]
    pits.set_editor_properties(dict(unbound=True,priority=4.,blend_weight=0.))
    settings = pits.get_editor_property("settings")
    for name,value in {
        "auto_exposure_min_brightness": 4.25, "auto_exposure_max_brightness": 4.25,
        "color_gain": u.Vector4(.91,1.,.84,1.), "bloom_intensity": .93,
        "color_contrast": u.Vector4(1.,1.,1.,.94),
    }.items():
        settings.set_editor_property("override_"+name,True)
        settings.set_editor_property(name,value)
    pits.set_editor_property("settings",settings)
    haze = spawn(u.ExponentialHeightFog, "Service Halls / suspended dust")
    fog = haze.get_component_by_class(u.ExponentialHeightFogComponent)
    fog.set_fog_density(.046)
    fog.set_start_distance(500)
    fog.set_fog_max_opacity(.48)
    fog.set_fog_inscattering_color(u.LinearColor(.25,.30,.28,1))


def model_actor(label, name, x, y, z, yaw=0, mobile=False):
    from field_sites import DENS
    folder = "/Entities/" if name in DENS or name == "Flicker" else "/Models/"
    model = assets.load_asset(ROOT+folder+"SM_LD_"+name)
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


def crew(row,x,y,ordinal,preview=False,tag=None):
    label = tag or ("LD_Operator_"+row["model"] if preview else "LD_Crew_"+row["id"])
    role = row["model"]
    mesh = assets.load_asset(ROOT+"/Crew/SK_LD_"+role)
    clip = assets.load_asset(ROOT+"/Crew/A_LD_"+role+"_Idle")
    if not mesh or not clip or clip.get_skeleton() != mesh.get_editor_property("skeleton"):
        raise RuntimeError("Missing crew rig or idle for "+role)
    actor = spawn(u.SkeletalMeshActor,label,x,y,0,row["yaw"])
    actor.tags = [label]
    comp = actor.get_component_by_class(u.SkeletalMeshComponent)
    if tag or preview:
        comp.set_mobility(u.ComponentMobility.MOVABLE)
    comp.set_skeletal_mesh_asset(mesh)
    comp.set_collision_profile_name("NoCollision")
    actor.set_actor_enable_collision(False)
    comp.set_cull_distance(5500)
    comp.set_editor_property("animation_mode",u.AnimationMode.ANIMATION_SINGLE_NODE)
    start = (ordinal*.61803399 % 1)*clip.get_play_length()
    comp.set_editor_property("animation_data", u.SingleAnimationPlayData(
        anim_to_play=clip,saved_looping=True,saved_playing=True,
        saved_position=start,saved_play_rate=.96+.02*(ordinal%5)))
    actor.set_actor_scale3d(u.Vector(row["width"],row["width"],row["height"]))
    for slot, finish in (("fabric",row["team"]),("trim",row["team"]+"_trim"),("patch",row["patch"])):
        folder = "/Models/M_Field_" if slot == "patch" else "/Crew/M_LD_Weave_"
        mat = assets.load_asset(ROOT+folder+finish)
        index = comp.get_material_index(slot)
        if not mat or index < 0:
            raise RuntimeError(f"{row['name']} missing {slot}/{finish}")
        comp.set_material(index, mat)
    if preview or tag:
        actor.set_actor_hidden_in_game(True)
        return actor
    blocker = spawn(u.StaticMeshActor,"Crew collision / "+row["name"],x,y,.83)
    proxy = blocker.get_component_by_class(u.StaticMeshComponent)
    proxy.set_static_mesh(u.load_asset("/Engine/BasicShapes/Cylinder"))
    blocker.set_actor_scale3d(u.Vector(.49,.49,1.66))
    proxy.set_collision_profile_name("BlockAll")
    proxy.set_cast_shadow(False)
    proxy.set_visibility(False)
    blocker.set_actor_hidden_in_game(True)


def service_prop(label,model,x,y,yaw):
    model_actor("LD_Prop_"+label,model,x,y,0,yaw)
    # The detailed meshes are visual only. One simple box blocks sight and movement.
    w,d,h = {"Locker":(.78,.58,1.88),"Crate":(.81,.82,.78),"SupplyBox":(.60,.43,.40)}[model]
    block = spawn(u.StaticMeshActor,"Prop collision / "+label,x,y,h/2)
    comp = block.get_component_by_class(u.StaticMeshComponent)
    comp.set_static_mesh(u.load_asset("/Engine/BasicShapes/Cube"))
    block.set_actor_scale3d(u.Vector(w,d,h))
    comp.set_collision_profile_name("BlockAll")
    comp.set_cast_shadow(False)
    comp.set_visibility(False)
    block.set_actor_hidden_in_game(True)


def furniture_footprints(scene):
    """Supplement the eye-height spectator sphere. Only the pawn hits these boxes."""
    from threshold import DEPTH, LAYERS
    from threshold_furniture import offices, BLOCKS
    from field_sites import ration_sites
    import radiator_sites
    yield from radiator_sites.footprints(scene.EYE)
    yield *scene.COOLER, scene.EYE, .46, .42, 0
    for layer in LAYERS:
        z = scene.EYE-layer*DEPTH
        for model,x,y,yaw in offices(layer):
            c,s = math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
            for dx,dy,w,d,_ in BLOCKS[model]:
                yield x+c*dx-s*dy,y+s*dx+c*dy,z,w,d,yaw
    for key,model,x,y,yaw in scene.service_props():
        if model!="Locker":
            w,d = (.60,.43) if model=="SupplyBox" else (.81,.82)
            yield x,y,scene.EYE,w,d,0
    for p in ration_sites():
        yield p.x,p.y,scene.EYE,1.31,.88,0
    # Dressings are assembled from many shapes. Ignore floor markings and trim.
    for x,y,z,w,d,h,key in scene.structure(collision_only=True):
        if key=="SetCollision" and .36 <= z+h/2 < 1.30 and z-h/2<1.08 and min(w,d)>.08:
            yield x,y,scene.EYE,w,d,0


def office_sites(scene):
    import radiator_sites
    from threshold_fluorescence import atrium_lamps
    from expedition_sets import SETS, placements
    from service_halls_plan import RANGE, CELL
    from threshold import DEPTH, LAYERS
    import threshold_atrium as atrium
    from threshold_furniture import BLOCKS, offices, waymarks

    model_actor("LD_Dispenser", "RefillCooler", *scene.COOLER, 0)
    for index, (model, x, y, yaw) in enumerate(radiator_sites.radiators()):
        model_actor(f"LD_Radiator_{index}", model, x, y, 0, yaw)
    for zone in SETS:
        x,y = (RANGE[0]*CELL, RANGE[1]*CELL) if zone == "range" else scene.ZONES[zone]
        for i,(name,dx,dy,yaw) in enumerate(placements(zone)):
            model_actor(f"LD_Set_{SETS[zone]}_{i}", name, x+dx, y+dy, 0, yaw)
    cube = u.load_asset("/Engine/BasicShapes/Cube")
    for layer in LAYERS:
        z = -layer * DEPTH
        for i, (name, x, y, yaw) in enumerate(offices(layer)):
            label = f"LD_Office_{layer}_{i}_{name}"
            model_actor(label, name, x, y, z, yaw)
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            for dx, dy, w, d, h in BLOCKS[name]:
                actor = spawn(u.StaticMeshActor, label + "_Collision",
                              x + c*dx - s*dy, y + s*dx + c*dy, z + h/2, yaw)
                comp = actor.get_component_by_class(u.StaticMeshComponent)
                comp.set_static_mesh(cube)
                actor.set_actor_scale3d(u.Vector(w, d, h))
                comp.set_collision_profile_name("BlockAll")
                comp.set_cast_shadow(False)
                comp.set_visibility(False)
                actor.set_actor_hidden_in_game(True)
    for i, (name, x, y, z, yaw) in enumerate(waymarks(scene.ZONES)):
        model_actor(f"LD_Waymark_{i}", name, x, y, z, yaw)
    for name in ("Atrium","AtriumFloor"):
        model_actor("LD_"+name,name,atrium.HALL,atrium.MID,0)
    for x,y,z,power,color,radius in atrium_lamps(atrium.lamps()):
        lamp = light(x,y,"Office",color,power)
        lamp.set_actor_location(u.Vector(x*100,y*100,z*100),False,True)
        lamp.get_component_by_class(u.PointLightComponent).set_editor_properties(
            dict(attenuation_radius=radius,source_radius=65,max_draw_distance=4700,specular_scale=.1))
    for name in ("ZoneReader","DisplayCarbine","Reflex","Scope","FieldLight"):
        obj = model_actor("LD_Inspect_"+name,name,0,0,-48,mobile=True)
        obj.set_actor_hidden_in_game(True)
    for i,size in enumerate((3.35,1.09, .87)):
        obj = spawn(u.TextRenderActor,"Reader display",0,0,-48)
        obj.tags = [f"LD_Readout_{i}"]
        text = obj.get_component_by_class(u.TextRenderComponent)
        text.set_mobility(u.ComponentMobility.MOVABLE)
        text.set_editor_property("horizontal_alignment",u.HorizTextAligment.EHTA_CENTER)
        text.set_editor_property("text_render_color",u.Color(170,255,202,255))
        text.set_editor_property("world_size",size)
        obj.set_actor_hidden_in_game(True)


def field_sites(scene, movable):
    from field_sites import DENS, marker, ration_sites, tag_model
    from hall_encounters import Encounter

    torch = spawn(u.SpotLight, "LD_FieldTorch")
    torch.tags = ["LD_FieldTorch"]
    lens = torch.get_component_by_class(u.SpotLightComponent)
    lens.set_mobility(u.ComponentMobility.MOVABLE)
    lens.set_cast_shadows(False)
    lens.set_editor_properties(dict(intensity=0., attenuation_radius=1750.,
                                    inner_cone_angle=12., outer_cone_angle=26.))
    for kind, den in DENS.items():
        x,y = den.xy
        model_actor(marker("Den",kind),kind,x,y,Encounter(kind).z,mobile=True)
        z,w,d,h = den.core
        proxy = movable(marker("Core",kind),x,y,z,w,d,h,"ink")
        comp = proxy.get_component_by_class(u.StaticMeshComponent)
        comp.set_visibility(False)
        comp.set_cast_shadow(False)
        proxy.set_actor_hidden_in_game(True)
        if kind == "Weaver":
            movable("LD_WebAnchor",x,y,4.035,2.9,2.9,.27,"metal")
        # Cool rim behind each den, but keep the Smiler recess nearly black.
        light(*den.along(-2.6), color=(.52,.78,.98), intensity=9 if kind=="Smiler" else 1750)
        if kind in ("Hound","Mimic"):
            light(*den.along(2.2), color=(1.,.88,.64), intensity=450)

    for site in ration_sites():
        x,y = site.x,site.y
        model_actor(marker("Stand",site.key),"RationStand",x,y,0,90)
        proxy = movable(marker("Desk",site.key),x,y,.36,1.31,.88,.72,"ink",True)
        proxy.get_component_by_class(u.StaticMeshComponent).set_visibility(False)
        proxy.set_actor_hidden_in_game(True)
        model_actor(marker("Ration",site.key),"RationCase",x,y,.72,90)
        sign("9MM    /    WATER",x,y+.42,.59,90,5)
        light(x,y+1,color=(1.,.85,.57),intensity=950)
    for p in scene.stations():
        if p.action == "loot":
            depth,z = (.31,1.63) if scene.cabinet(p.key) else (.425,.48)
            model_actor(marker("Tag",p.key),tag_model(p.key),p.x,p.y+depth,z,90)
        elif p.key == scene.TRADER:
            model_actor("LD_TradePlate","TagTrade",p.x,p.y-.76,2.37,180)
            sign("LIVE 9MM    /    RESERVE A BOOTH TICKET",p.x,p.y,2.63,180,11)


def build():
    from collections import defaultdict
    import expedition_scene as scene
    import threshold
    import threshold_stack as stack
    import threshold_returns
    from threshold_fluorescence import fixture_state, house_lighting, emitter
    from unreal_threshold_troffers import FOLDER as lighting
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
    sources = defaultdict(list)
    panels = signs()

    def instance(x,y,z,w,d,h,key,pitch=0.):
        if key in ("ballast","ballast_dim"):
            key = "SM_LD_Troffer_" + fixture_state(x,y,z,key)
            z += h/2
            state = key.split("_")[-1]
            output = emitter(x,y,z,w,d,pitch,state)
            if output:
                sources[state].append((*output,w,d))
            w,d,h = w/1.188,d/.588,1.
        groups[key].append(u.Transform(location=[x*100,y*100,z*100],scale=[w,d,h],
                                       rotation=u.Rotator(pitch=pitch)))

    for piece in scene.furnished(panels):
        instance(*piece)
    for piece in stack.ramp_parts():
        instance(*piece)
    for layer in (1,2,3):
        for cap in threshold.soffits(layer):
            instance(*cap,"void")
    contacts = list(furniture_footprints(scene))
    for layer in threshold.LAYERS:
        floor = -layer * threshold.DEPTH
        for piece in threshold_returns.pieces(layer):
            instance(*piece)
            x,y,z,w,d,h,key = piece
            # The eye-height pawn would otherwise float through waist-high screens.
            if .72 < z+h/2-floor < 1.35 and h > .5:
                contacts.append((x,y,floor+scene.EYE,w+.07,d+.07,0))
    groups["PawnFootprints"] = [u.Transform(location=[x*100,y*100,z*100],scale=[w,d,.22],
                                            rotation=u.Rotator(yaw=yaw)) for x,y,z,w,d,yaw in contacts]
    groups["ServiceDoor"] = [u.Transform(location=[x*100,y*100,0],rotation=u.Rotator(yaw=yaw))
                             for x,y,yaw in scene.service_doors()]
    for key, items in groups.items():
        if key=="PawnFootprints":
            body = batch(kind,mesh,mats["ink"],key,items)
            body.set_collision_profile_name("BlockAll")
            body.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
            body.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
            body.set_visibility(False)
            body.set_cast_shadow(False)
            body.get_owner().set_actor_hidden_in_game(True)
            body.get_owner().tags = ["LD_PawnFootprints"]
            continue
        if key == "ServiceDoor":
            door = assets.load_asset(ROOT+"/Models/SM_LD_ServiceDoor")
            if not door:
                raise RuntimeError("Missing ServiceDoor")
            doors = batch(kind,door,None,key,items)
            doors.set_collision_profile_name("NoCollision")
            doors.set_cull_distances(3400, 5200)
            continue
        if key == "SetCollision":
            proxy = batch(kind,mesh,mats["ink"],key,items)
            proxy.set_collision_profile_name("BlockAll")
            proxy.set_visibility(False)
            proxy.set_cast_shadow(False)
            proxy.get_owner().set_actor_hidden_in_game(True)
            continue
        if key=="void":
            shadow = batch(kind,mesh,mats[key],key,items)
            shadow.set_collision_profile_name("NoCollision")
            shadow.set_cast_shadow(False)
            shadow.get_owner().tags = ["LD_CeilingVoids"]
            continue
        if key.startswith("SM_LD_Troffer_"):
            fixture = assets.load_asset(lighting+"/"+key)
            if not fixture:
                raise RuntimeError("Run unreal_threshold_troffers.py before building "+key)
            component = batch(kind,fixture,None,key,items)
            component.get_owner().tags = [key.removeprefix("SM_")]
            component.set_collision_profile_name("NoCollision")
            component.set_cast_shadow(False)
            u.log(f"LD: {key}: {len(items)} fixtures")
            continue
        mat = assets.load_asset(ROOT + "/Surfaces/M_Halls_" + key) if key in FINISH or key in ("wallpaper","paper_pale","carpet","acoustic") else mats[key]
        if not mat:
            raise RuntimeError("Missing surface: " + key)
        batch(kind, mesh, mat, key, items)

    masks = [u.Transform(location=[x*100,y*100,z*100],scale=[w,d,h])
             for x,y,z,w,d,h in threshold.darkness()]
    veil = batch(kind,mesh,shaft_material(),"Depth",masks)
    veil.set_collision_profile_name("NoCollision")
    veil.set_cast_shadow(False)
    veil.get_owner().set_actor_enable_collision(False)
    veil.get_owner().tags = ["LD_Void"]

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

    def ladder(tag,model,x,y,z,yaw,height):
        art = model_actor(tag,model,x,y,z,yaw)
        art.set_actor_hidden_in_game(model=="ServiceLadder")
        block = movable(tag+"_Collision",x,y,z+height/2,.10,.77,height,"metal",True)
        block.set_actor_hidden_in_game(True)
        block.get_component_by_class(u.StaticMeshComponent).set_cast_shadow(False)

    for layer in (1,2,3):
        base = -layer*threshold.DEPTH
        for i,(x,y) in enumerate(threshold.ladders(layer)):
            tag = f"LD_Ladder_{i}" if layer==1 else f"LD_Ladder{layer}_{i}"
            ladder(tag,"ServiceLadder",x,y,base,0,threshold.DEPTH)
        for fixture,key,x,y in stack.fixtures(layer):
            if fixture=="case":
                model_actor("LD_Supply_"+key,"SupplyBox",x,y,base)
                from unreal_room_build import _blocker
                _blocker(movable,"LD_Supply_"+key+"_Footprint",x,y,base+scene.EYE,.60,.43,.22)
            else:
                sign("01   /   SERVICE HALLS",x+.17,y,base+1.71,0,11)
        if layer<3:
            # Height below each lip must stay black even far below world zero.
            dark = batch(kind,mesh,shaft_material(layer),f"Depth{layer}",
                         [u.Transform(location=[(x+threshold.OFFSETS[layer])*100,y*100,(base+z)*100],
                                      scale=[w,d,h]) for x,y,z,w,d,h in threshold.darkness()])
            dark.set_collision_profile_name("NoCollision")
            dark.set_cast_shadow(False)
            dark.get_owner().set_actor_enable_collision(False)
            dark.get_owner().tags = [f"LD_Void{layer}"]
    x,y = scene.ZONES["clippers_route_wall"]
    ladder("LD_Loft","LoftLadder",x+6.02,y-3.25,0,180,3.26)

    for i, (x,y,z) in enumerate(annex.TARGETS):
        for j,(dx,dy,dz,w,d,h,key) in enumerate(annex.PLATE):
            movable(f"LD_Plate_{i}_{j}",x+dx,y+dy,z+dz,w,d,h,key)
    number = 1
    for label,model,x,y,yaw in scene.service_props():
        service_prop(label,model,x,y,yaw)
        if model == "Locker":
            side = 1 if yaw == 90 else -1
            for offset in (.191,-.191):
                sign(f"{number:02d}",x+side*offset,y-side*.283,1.342,-yaw,10)
                number += 1
    dx,dy = annex.DUMMY
    for name in ("Calibration","CalibrationHard","CalibrationSoft"):
        model_actor("LD_"+name,name,dx,dy,.02)
    stand = movable("LD_CalibrationStand",dx,dy,.91,.37,.48,1.82,"metal",True)
    stand.set_actor_hidden_in_game(True)
    collision = stand.get_component_by_class(u.StaticMeshComponent)
    collision.set_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY,
                                                u.CollisionResponseType.ECR_IGNORE)
    collision.set_cast_shadow(False)
    sign("ARMOR     /     [ V ]   RESET + CYCLE",dx+.04,dy,2.14,180,13)
    light(dx,dy,color=(1,.88,.68),intensity=740)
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
    sign("RANGE    /    LOANS   [ F ]",24,41.30,2.64,-90,25)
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
            if (i,j) == (3,4) or scene.strip_outage(i,j):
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
    sign("DEPLOY    [ F ]",0,-60.42,3.12,-90,26)
    sign("STORAGE    [ F ]",-8,-75,2.22,90,29)
    sign("SIGNAL LAMP   /   PROJECT",-5,-65.29,2.54,-90,24)
    sign("PERSONAL   /   01",-4,-71.1,2.56,0,28)
    for exit_id in (scene.STABLE, scene.BOOTH):
        x,y = scene.ZONES[exit_id]
        sign("RETURN   [ F ]",x+scene.EXIT_OFFSET,y+4.76,3.76)
    ox,oy = scene.FITTING
    for index,role in enumerate(scene.PRESETS):
        row = next(r for r,_,_ in scene.residents() if r["model"]==role)
        crew(dict(row,width=1.,height=1.,team="meg",yaw=0),ox,oy,index,preview=True)
        for part in ("Hair","Mark"):
            for n in range(1,4 if part=="Hair" else 3):
                key = f"{part}{role}{n}"
                accessory = model_actor("LD_Fit_"+key,key,ox,oy,0,mobile=True)
                accessory.set_actor_hidden_in_game(True)
    camera = spawn(u.CameraActor,"LD_Fitting",ox-5.65,oy,.98)
    camera.tags = ["LD_Fitting"]
    lens = camera.get_component_by_class(u.CameraComponent)
    lens.set_mobility(u.ComponentMobility.MOVABLE)
    lens.set_editor_properties(dict(field_of_view=44.,constrain_aspect_ratio=False))
    sign("M.E.G.     /     KIT CONTROL",ox+1.44,oy-2.53,2.36,180,13)
    sign("01",ox+1.44,oy+2.48,1.28,180,61)
    for dx,dy,z,color,power in ((-1.40,-1.32,2.38,(1,.86,.74),248),
                                (-1.26,1.47,1.65,(.63,.78,.88),75),
                                (.76,.49,2.44,(.61,1,.94),245)):
        lamp = light(ox+dx,oy+dy,color=color,intensity=power)
        lamp.set_actor_location(u.Vector((ox+dx)*100,(oy+dy)*100,z*100),False,True)
        bulb = lamp.get_component_by_class(u.PointLightComponent)
        bulb.set_editor_properties(dict(attenuation_radius=420,source_radius=25))
        # Match the hall strips. Shadowed point lights faulted the DX12 VSM pass here.
    for ordinal,(row,x,y) in enumerate(scene.residents()):
        crew(row,x,y,ordinal)
        sign(row["name"],x,y,2.04,180,16)
        if row["id"] == scene.TRADER:
            sign("[I]   TRADE",x,y,2.32,180,17)
    for x,y,z,yaw,text,_ in panels:
        angle = math.radians(yaw)
        sign(text, x+.05*math.cos(angle),y+.05*math.sin(angle),z,yaw,24)
    from unreal_room_build import place
    house_lighting(spawn)
    place(model_actor,crew,light,sign,movable,scene)
    office_sites(scene)
    field_sites(scene, movable)
    sign("00    /    THRESHOLD",0,-83.84,2.64,90,23)
    spawn(u.PlayerStart,"Threshold",*scene.START,scene.EYE,90)
    u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(
        u.Vector(0,scene.START[1]*100,158),u.Rotator(yaw=90))
    actors.set_selected_level_actors([])
    # A fixed source per working diffuser. No player-relative pooling or distance switch.
    # Restrict expensive dynamic shadows to the closest working panel over each prop.
    from threshold_furniture import offices
    shadows = set()
    for layer in threshold.LAYERS:
        targets = [(x,y) for _,x,y,_ in offices(layer)] + list(threshold.ladders(layer))
        if not layer:
            from radiator_sites import SITES
            targets.extend((x,y) for x,y,_ in SITES)
        targets.extend((x,y) for kind,_,x,y in stack.fixtures(layer) if kind=="case")
        for tx,ty in targets:
            candidates = ((math.hypot(x-tx,y-ty),state,i) for state,bank in sources.items()
                          for i,(x,y,z,_,_,_,reach,_,_) in enumerate(bank)
                          if abs(z+layer*threshold.DEPTH-2.75)<.2 and abs(x-tx)<10
                          and math.hypot(x-tx,y-ty)<reach/100)
            nearest = min(candidates,default=None)
            if nearest:
                shadows.add(nearest[1:])
    u.log(f"LD: SHADOW BANKS {len(shadows)} / PAWN BLOCKERS {len(contacts)}")
    for state,bank in sources.items():
        for i,(x,y,z,pitch,power,tint,reach,w,d) in enumerate(bank):
            tag = f"LD_Bank_{state}_{i}"
            lamp = actors.spawn_actor_from_class(u.RectLight,u.Vector(x*100,y*100,z*100),
                                                  u.Rotator(pitch=pitch))
            lamp.tags = [tag]
            rect = lamp.get_component_by_class(u.RectLightComponent)
            rect.set_mobility(u.ComponentMobility.MOVABLE)
            rect.set_cast_shadows((state,i) in shadows)
            rect.set_light_color(u.LinearColor(*tint,1.))
            rect.set_editor_properties(dict(intensity_units=u.LightUnits.CANDELAS,
                intensity=power,attenuation_radius=reach,specular_scale=.08,
                source_width=d*(45 if state=="Half" else 91),source_height=w*94))
            if i%1500==0:
                u.log(f"LD: EMITTERS {state} {i}/{len(bank)}")
    actors.set_selected_level_actors([])
    if not u.EditorLoadingAndSavingUtils.save_map(world, MAP):
        raise RuntimeError("Map not saved")
    u.log(f"LD: BUILT {MAP}, {sum(map(len,groups.values()))+3*len(masks)} instances")


if __name__ == "__main__":
    if "-LDOfficeFinish" in u.SystemLibrary.get_command_line():
        from unreal_threshold_media import office_paper
        from unreal_threshold_weave import weave
        office_paper()
        folder = ROOT + "/Surfaces"
        weave({key: assets.load_asset(folder + "/ld_weave_" + key + "_1k")
               for key in ("diff","mask","nor_dx","wear")}, folder, "M_Halls_carpet")
    if "-LDRefreshLevelZero" in u.SystemLibrary.get_command_line():
        from unreal_threshold_weave import build as carpet
        from unreal_office_props import prepare
        prepare()
        carpet()
    build()
