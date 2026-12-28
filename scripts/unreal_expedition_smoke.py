"""Unattended PIE test. Run only with -ExecutePythonScript in a disposable editor."""
import math
import time
import traceback
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import unreal as u
import ld_expedition as live
import expedition_scene as scene
import expedition_range as annex
import threshold
import threshold_stack as stack
from expedition_locker import contents
from expedition_injury import VEST
from expedition_run import ExpeditionRun, BATTERY, TICKET
from expedition_wayfinding import signs


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)
    u.log("LD: PASS " + detail)


def command(text):
    s = live.session
    u.SystemLibrary.execute_console_command(s.world, text, s.pc)


def tap(key):
    # The editor can tick Slate several times before PIE samples an input.
    # Hold each edge across actual game frames, including after a camera cut.
    world = live.session.world
    if key in ("F", "I"):
        previous = u.GameplayStatics.get_time_seconds(world)
        while u.GameplayStatics.get_time_seconds(world) == previous:
            yield
    for event in (f"Input.+key {key} 1", f"Input.-key {key}"):
        command(event)
        for _ in range(3):
            previous = u.GameplayStatics.get_time_seconds(world)
            while u.GameplayStatics.get_time_seconds(world) == previous:
                yield


def deposit_after_return(s):
    arrived = u.GameplayStatics.get_time_seconds(s.world)
    while u.GameplayStatics.get_time_seconds(s.world) <= arrived or "F" in s.held:
        yield
    pos = s.pawn.get_actor_location()
    focus = s.nearby(pos.x/100, pos.y/100)
    check(focus and focus.action == "deposit", f"locker in focus after return: {pos}")
    yield from tap("F")


def place(x, y, yaw=None, pitch=0):
    s = live.session
    s.move.stop_movement_immediately()
    s.pawn.set_actor_location(u.Vector(x*100,y*100,scene.EYE*100),False,True)
    if yaw is not None:
        s.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))


def walk_graph(s):
    """Sweep the real 35 cm pawn between centers, not just the floor plan."""
    cells = scene.floor()
    edges = defaultdict(set)
    for x,y in cells:
        for end in ((x+1,y),(x,y+1)):
            if end not in cells:
                continue
            place(x*scene.CELL,y*scene.CELL)
            goal = u.Vector(end[0]*scene.CELL*100,end[1]*scene.CELL*100,scene.EYE*100)
            s.pawn.set_actor_location(goal,True,True)
            if (s.pawn.get_actor_location()-goal).length() < 1:
                edges[x,y].add(end)
                edges[end].add((x,y))
    seen = set()
    pending = [(0,-9)]
    while pending:
        current = pending.pop()
        if current not in seen:
            seen.add(current)
            pending.extend(edges[current]-seen)
    missing = [zone for zone,(x,y) in scene.ZONES.items()
               if (x/scene.CELL,y/scene.CELL) not in seen]
    check(not missing, f"pawn sweep: {len(seen)} cells reachable, missing zones: {missing}")
    from service_halls_plan import GALLERY
    check(GALLERY<=seen, "entire concrete gallery reachable")
    check(annex.RANGE in seen and (3,4) in seen and (4,4) in seen, "walkable loan counter and firing line")


def walk_to(s, yaw, x, y, tolerance=24, rise=0.):
    s.pc.set_control_rotation(u.Rotator(yaw=yaw))
    yield
    yield
    command("Input.+key W 1")
    start = s.time
    goal = u.Vector(x*100,y*100,(scene.EYE+rise)*100)
    # A long render frame can carry the pawn past a waypoint between samples.
    # Steer back using ordinary input, never warp through a missed corner.
    while True:
        delta = goal-s.pawn.get_actor_location()
        if delta.length() <= tolerance:
            break
        if s.time-start > 18:
            command("Input.-key W")
            raise AssertionError(f"Walk to {goal} blocked at {s.pawn.get_actor_location()}")
        velocity = s.pawn.get_velocity()
        if delta.x*velocity.x + delta.y*velocity.y < 0:
            s.move.stop_movement_immediately()
        s.pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(delta.y,delta.x))))
        yield
    command("Input.-key W")
    yield
    s.move.stop_movement_immediately()
    s.pc.set_control_rotation(u.Rotator(yaw=yaw))


def walk_drill(s):
    from threshold_travel import WALK, SPRINT
    from threshold_atrium import STAIR_Y
    position = s.pawn.get_actor_location
    for key in ("LeftShift","RightShift"):
        place(23,-123,0)
        yield
        command("Input.+key W 1")
        command(f"Input.+key {key} 1")
        start = s.time
        while s.time-start<.85:
            yield
        check(s.sprinting and s.pawn.get_velocity().length() > .92*SPRINT,key+" reaches sprint speed")
        command(f"Input.-key {key}")
        start = s.time
        while s.time-start<.55:
            yield
        check(not s.sprinting and abs(s.pawn.get_velocity().length()-WALK)<10,"release returns to walk")
        command("Input.-key W")
        yield
    for name,x,y,a,b in (("Desk",0,-124.23,-2.4,-124.23),
                          ("Chair stack",6.96,-123.6,6.96,-121.65),
                          ("Sofa",0,-135.2,-2.4,-135.2),
                          ("Crate",-2,-3.6,-2,-2)):
        place(x,y)
        goal = u.Vector(a*100,b*100,scene.EYE*100)
        s.pawn.set_actor_location(goal,True,True)
        check((position()-goal).length()>45,name+" blocks pawn")
    place(56,-123)
    yield from walk_to(s,0,77.7,-123,13)
    yield from walk_to(s,90,77.7,STAIR_Y,15)
    yield from walk_to(s,0,92,STAIR_Y,24,-6)
    check(not s.run.active and s.layer==0 and abs(s.elevation+6)<.01,"low link and 36 stair descent")
    yield from walk_to(s,180,77.6,STAIR_Y,24)
    check(abs(s.elevation)<.01,"atrium climb back")
    s.pc.set_control_rotation(u.Rotator(yaw=90))


def drop_drill(s):
    position = s.pawn.get_actor_location
    check_model(s.actors["LD_Loft"],"LoftLadder")
    for i in range(len(threshold.SHAFTS)):
        check_model(s.actors[f"LD_Ladder_{i}"],"ServiceLadder",hidden=True)
    veil = s.actors["LD_Void"]
    comp = veil.get_component_by_class(u.InstancedStaticMeshComponent)
    check(not veil.get_editor_property("hidden") and not veil.get_actor_enable_collision()
          and comp.get_material(0).get_name()=="M_Threshold_Depth"
          and comp.get_instance_count()==5*len(threshold.OPENINGS),"opaque visual-only shafts")
    check(True,"steel ladder models and material slots")
    check(not any(k.startswith("LD_Collapse") for k in s.actors),"no folding panels in shafts")
    place(threshold.BRIDGE_START-1.9,threshold.BRIDGE_Y)
    yield from walk_to(s,0,threshold.BRIDGE_END+1.9,threshold.BRIDGE_Y)
    check(not s.below and not s.transit, "walked the narrow bridge end to end")
    grade = s.actors["LD_PitGrade"]
    check(grade.get_editor_property("blend_weight")==1., "shaft exposure active on bridge")
    place(19,-131)
    for yaw,x,y in ((-90,19,-136),(0,23,-136),(-90,23,-145)):
        yield from walk_to(s,yaw,x,y,tolerance=14)
        check(not s.below and not s.transit,f"crossed grid to {x},{y} on carpet strips")
    for w,e,south,north in threshold.PITS+threshold.SMALL:
        x,y = (w+e)/2,(south+north)/2
        if (w,e,south,north) in threshold.PITS:
            place(x,threshold.BRIDGE_Y)
            s.pc.set_control_rotation(u.Rotator(yaw=90 if y>threshold.BRIDGE_Y else -90))
            yield
            command("Input.+key W 1")
            start = s.time
            while not s.transit and s.time-start<2:
                yield
            command("Input.-key W")
        else:
            place(x,y)
            yield
        start = s.time
        while (s.transit or not s.below) and s.time-start<2:
            yield
        p = position()
        check(s.below and veil.get_editor_property("hidden") and
              grade.get_editor_property("blend_weight")==0. and
              not s.actors["LD_Ladder_0"].get_editor_property("hidden") and
              w<p.x/100<e and south<p.y/100<north and
              abs(p.z-(scene.EYE-threshold.DEPTH)*100)<1, f"landed from opening {x},{y}")
        check(s.pc.get_control_rotation().pitch>78 and not s.pc.is_look_input_ignored(),
              "upward landing and look input restored")
        s.level(0)
        s.place_depth(*threshold.START,0)
        yield
    for layer in range(1,4):
        for i, (a,b) in enumerate(threshold.ladders(layer)):
            s.level(layer-1)
            x,y = threshold.center(threshold.SHAFTS[i])
            s.place_depth(x+threshold.OFFSETS[layer-1],y,layer-1)
            yield
            start = s.time
            while (s.transit or s.layer!=layer) and s.time-start<3:
                yield
            check(s.layer==layer and not s.transit and s.pc.get_control_rotation().pitch>78,
                  f"shaft arrival on deck {layer+1}")
            s.place_depth(a+1.45,b,layer)
            s.pc.set_control_rotation(u.Rotator(yaw=0))
            yield from tap("F")
            check(not s.transit and not s.hud.context._last[0],"cannot climb when facing away")
            s.pc.set_control_rotation(u.Rotator(yaw=180))
            # Slate callbacks may precede the next input/HUD tick after a hitch.
            start = s.time
            while "Mount" not in s.hud.context._last[0] and s.time-start < .5:
                yield
            check("Mount" in s.hud.context._last[0],"ladder action in focus")
            yield from tap("F")
            check(s.transit and s.transit.climb,"single tap mounts")
            yield from tap("F")
            start = s.time
            while s.transit and s.time-start<2:
                yield
            check(s.layer==layer and not s.pc.is_move_input_ignored(),"second tap cancels")
            yield from tap("F")
            command("Input.+key W 1")
            start = s.time
            while s.time-start<4 and (s.transit or s.layer==layer):
                yield
            command("Input.-key W")
            yield
            check(s.layer==layer-1 and not s.transit and abs(position().x/100-a+.90)<.03
                  and not s.pc.is_move_input_ignored(),f"W climb from {a},{b} to solid carpet")
    s.level(0)
    s.place_depth(*threshold.START,0)
    s.pc.set_control_rotation(u.Rotator(yaw=90))


def check_model(actor, name, hidden=False):
    component = actor.get_component_by_class(u.StaticMeshComponent)
    mesh = component.get_editor_property("static_mesh")
    assert mesh and mesh.get_name() == "SM_LD_" + name, name
    assert actor.get_editor_property("hidden") == hidden, name
    prefixes = ("M_Field_", "M_LD_Armory_") if name in ("ServicePistol","PistolFrame") else ("M_Field_",)
    assert component.get_num_materials() >= 4 and all(
        mat and mat.get_name().startswith(prefixes) for mat in component.get_materials()), name
    if name in ("ServicePistol","PistolFrame"):
        assert any(mat.get_name() == "M_LD_Armory_gunmetal" for mat in component.get_materials()), name
    return component


def range_drill(s):
    c = s.combat
    before = s.run.pack
    yield from tap("T")
    check(s.target == "range" and "m" in s.guide.hint(0,0,0,s.target), "range directions")
    place(0,0)
    yield from walk_to(s, 0, annex.BENCH[0], 0)
    yield from walk_to(s, 90, *annex.BENCH)
    s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-25))
    yield
    yield
    check(s.nearby(*annex.BENCH).action == "practice", "walked from Receiving to the loan counter")
    yield from tap("F")
    check(c.loan and c.visible and c.loan.reserve == 16, "loan issued, pistol visible")
    check_model(c.gun[0],"PistolFrame")
    check(c.slide.static_mesh.get_name()=="SM_LD_PistolSlide", "articulated pistol")
    check_model(c.gun[1],"FieldGlove")
    check(not any(tag.startswith("LD_Gun_") for tag in s.actors), "original pistol and glove meshes, no box rig")
    x,y = annex.FIRING_LINE
    place(x,y)
    s.pc.set_control_rotation(u.Rotator(yaw=0))
    yield from tap("LeftMouseButton")
    check("Reload required" in s.message, "dry click")
    yield from tap("L")
    check(c.loan.reloading, "reload input")
    while c.loan.reloading:
        yield
    check(c.loan.loaded == 8 and c.loan.reserve == 8, "magazine loaded")
    command("Input.+key RightMouseButton 1")
    start = s.time
    while s.time - start < .46:
        yield
    check(c.aim == 1 and c.trace() in c.plates[1], "iron sights align with the center plate")
    command("Input.-key RightMouseButton")
    yield from tap("I")
    check(c.aim == 0 and all(obj.get_editor_property("hidden") for obj in c.gun),
          "inventory clears ADS and hides both meshes")
    yield from tap("LeftMouseButton")
    check(not c.visible and c.loan.loaded == 8, "inventory blocks shooting")
    yield from tap("I")
    # A point inside the next lane sees a divider before the center plate.
    place(x-2,y-1.46)
    s.pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(1.46,25))))
    yield
    yield
    check(c.trace() not in c.plates[1] and c.trace() is not None, "solid cover in line of sight")
    yield from tap("LeftMouseButton")
    check(not any(c.down) and c.loan.loaded == 7, f"lane barrier stops a single shot, {c.loan.loaded} left")
    place(x,y)
    for i, (px,py,_) in enumerate(annex.TARGETS):
        s.pc.set_control_rotation(u.Rotator(yaw=math.degrees(math.atan2(py-y,px-x))))
        if i == 1:
            command("Input.+key RightMouseButton 1")
            start = s.time
            while s.time - start < .38:
                yield
            check(c.aim == 1, "hold RMB to aim after reopening")
        elif i == 2:
            command("Input.-key RightMouseButton")
            start = s.time
            while s.time - start < .38:
                yield
            check(c.aim == 0, "release RMB restores point firing")
        yield
        yield
        yield from tap("LeftMouseButton")
        check(c.down[i] > 0 and c.plates[i][0].get_editor_property("hidden"), f"plate {i+1} hit")
    while any(c.down):
        yield
    check(not any(p[0].get_editor_property("hidden") for p in c.plates), "plates reset")
    dx,dy = annex.DUMMY
    place(dx-2,dy)
    s.pc.set_control_rotation(u.Rotator(yaw=0,pitch=math.degrees(math.atan2(1.29-scene.EYE,2))))
    yield
    yield
    for index,(hard,soft,remaining) in enumerate(((True,True,100),(False,True,96),(False,False,80))):
        if index:
            yield from tap("V")
        for tag,present in (("Hard",hard),("Soft",soft)):
            assert s.actors["LD_Calibration"+tag].get_editor_property("hidden") != present
        yield from tap("LeftMouseButton")
        check(c.dummy.health.hp["thorax"] == remaining and "Thorax" in s.message,
              f"dummy {c.dummy.label}: {s.message}")
    check(c.loan.loaded == 1 and not s.run.injuries.health.bleeding, "dummy isolated; one round per shot")
    place(dx,32)
    s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=math.degrees(math.atan2(1.29-scene.EYE,dy-32))))
    yield
    yield
    before_hp = c.dummy.health.hp.copy()
    yield from tap("LeftMouseButton")
    check(not c.loan.loaded and c.dummy.health.hp == before_hp, "partition blocks shot at exposed dummy")
    place(0,0)
    yield
    yield
    check(c.loan is None and s.run.pack == before and not c.visible, "loan returned without changing pack")


def animated_crew(s):
    rigs = {}
    for row,x,y in scene.residents():
        role = row["model"]
        actor = s.actors["LD_Crew_"+row["id"]]
        comp = actor.get_component_by_class(u.SkeletalMeshComponent)
        assert comp and comp.get_skeletal_mesh_asset().get_name() == "SK_LD_"+role
        if role not in rigs:
            morphs = comp.get_skeletal_mesh_asset().get_all_morph_target_names()
            check(len(morphs)>=20, f"{role}: {len(morphs)} corrective and facial morphs")
        assert comp.get_num_bones() == 39 and comp.get_bone_index("lid_down") >= 0
        clip = comp.get_editor_property("animation_data").get_editor_property("anim_to_play")
        assert clip and clip.get_name() == "A_LD_"+role+"_Idle"
        assert comp.get_material(comp.get_material_index("fabric")).get_name() == "M_LD_Weave_"+row["team"]
        assert comp.get_material(comp.get_material_index("Iris")).get_name() == "M_LD_Iris"
        assert any(mat and mat.get_name().startswith("M_LD_Face") for mat in comp.get_materials())
        rigs.setdefault(role,(x,y,comp,clip))
    check(len([a for a in s.actors if a.startswith("LD_Crew_")]) == 21, "21 fitted, faction-tinted crew")
    original = s.pawn.get_actor_location()
    rot = s.pc.get_control_rotation()
    for role,(x,y,comp,clip) in rigs.items():
        place(x-2,y)
        s.pc.set_control_rotation(u.Rotator(yaw=0,pitch=-10))
        if "-nullrhi" in u.SystemLibrary.get_command_line().lower():
            comp.set_editor_property("visibility_based_anim_tick_option",
                                     u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        for _ in range(6):
            yield
        start = s.time
        pos = comp.get_position()
        wrist = comp.get_socket_location("hand_r")
        head = comp.get_socket_location("head")
        # Head turns alone cannot change the distance between these pivots.
        gaps = []
        while s.time - start < clip.get_play_length()*.62:
            yield
            gaps.append((comp.get_socket_location("lid_down")-comp.get_socket_location("head")).length())
        blink = max(gaps)-min(gaps)
        check(blink > .42,f"{role} eyelid travel {blink:.3f} cm")
        travel = (comp.get_socket_location("hand_r")-wrist).length()
        check(comp.is_playing() and abs(comp.get_position()-pos) > .5 and travel > .01
              and 135 < head.z < 175, f"{role} animation, wrist travel {travel:.3f} cm, head Z {head.z:.2f}")
    s.pawn.set_actor_location(original,False,True)
    s.pc.set_control_rotation(rot)


def fitting(s):
    origin = s.pawn.get_actor_location()
    manager = u.GameplayStatics.get_player_camera_manager(s.world,0)
    view = s.operator
    yield from tap("O")
    check(view.active and (manager.get_camera_location()-view.camera.get_actor_location()).length()<1,
          "operator inspection camera active")
    from operator_roster import ROSTER
    check(view.close and len(view.panel.cards) == len(ROSTER) == 25, "25 preset portraits")
    check(s.pc.show_mouse_cursor, "operator card pointer")
    initial = s.run.look
    for role in scene.PRESETS:
        visible = [m for m in view.models if not m.get_editor_property("hidden")]
        check(visible == [s.actors["LD_Operator_"+role]], role+" preview")
        yield from tap("Right")
    yield from tap("Q")
    check(not view.close, "full operator view")
    yield from tap("K")
    yield from tap("W")
    check(view.angle != -7 and (s.pawn.get_actor_location()-origin).length()<1 and not s.run.active,
          "operator rotates; no movement or deployment")
    yield from tap("O")
    check(not view.active and all(m.get_editor_property("hidden") for m in view.models)
          and (manager.get_camera_location()-origin).length()<1 and not s.pc.show_mouse_cursor
          and initial == s.run.look and s.run.persona is None, "returned without saving preview")
    yield from tap("O")
    yield from tap("Left")
    check(view.cursor == 24, "first to last character")
    yield from tap("E")
    selected = ExpeditionRun(live.save_path)
    check(not view.active and selected.persona == ROSTER[-1].key and
          selected.look == ROSTER[-1].look and not s.run.active, "confirmed operator persists")
    yield from tap("O")
    check(view.cursor == 24, "reopens saved character")
    yield from tap("Right")
    yield from tap("Enter")
    check(not view.active and s.run.persona == ROSTER[0].key, "confirm with Enter")


def pack_drill(s):
    before = s.run.pack
    yield from tap("I")
    grid = s.terminal.layout
    first, second = grid.cells[:2]
    check(first and second and s.hud.pack_open and s.pc.show_mouse_cursor and
          len(s.hud.icons) >= 3, "illustrated pack and cursor")
    check(s.portrait.open and s.hud.operator_portrait, "live operator in pack")
    grid.select(0)
    yield from tap("E")
    yield from tap("Right")
    yield from tap("E")
    check(grid.held == 0 and grid.cells[:2] == [first, second], "reject intersecting tools")
    yield from tap("R")
    yield from tap("Down")
    yield from tap("Down")
    yield from tap("E")
    check(grid.cells[17] == first and grid.origin(18) == 17 and grid.cells[0] is None,
          "rotated and moved tool into free space")
    grid.select(2)
    ticket = grid.cells[2]
    check(ticket and ticket.key == TICKET, "ticket stack in pack")
    yield from tap("E")
    grid.select(48)
    yield from tap("E")
    check(grid.cells[48] == ticket and not grid.cells[2], "ticket moved to pouch")
    yield from tap("RightMouseButton")
    check("Inspect" in s.terminal.context_actions, "right click opens item actions")
    yield from tap("Q")
    yield from tap("I")
    check(not s.pc.show_mouse_cursor and not s.hud.pack_open, "closed kit and released cursor")
    yield from tap("I")
    check(s.terminal.layout.cells[17] == first and s.terminal.layout.cells[48] == ticket and s.run.pack == before,
          "reopened with layout intact; no change to loot")
    yield from tap("I")


def check_sets(s):
    from expedition_sets import SETS, placements
    from threshold_furniture import offices, waymarks

    def model(tag, name):
        component = s.actors[tag].get_component_by_class(u.StaticMeshComponent)
        mesh = component.get_editor_property("static_mesh")
        assert mesh.get_name() == "SM_LD_" + name and all(component.get_materials()), tag

    for zone in SETS:
        for i,(name,*_) in enumerate(placements(zone)):
            model(f"LD_Set_{SETS[zone]}_{i}",name)
    check(True, "Blender room sets, archive, cinema, medical locker and switchgear")
    for layer in threshold.LAYERS:
        for i,(name,*_) in enumerate(offices(layer)):
            model(f"LD_Office_{layer}_{i}_{name}", name)
    for i,(name,*_) in enumerate(waymarks(scene.ZONES)):
        model(f"LD_Waymark_{i}", name)
    check(True, "modeled offices on four floors and local tape markers")
    for family in ("hide","strand","shroud","shell"):
        mat = u.load_asset("/Game/Expedition/Entities/M_Field_Entity_"+family)
        used = {tex.get_name(): tex for tex in u.MaterialEditingLibrary.get_used_textures(mat)}
        for suffix,codec in (("diff","TC_DEFAULT"),("nor_dx","TC_NORMALMAP"),("mask","TC_MASKS")):
            tex = used[f"ld_{family}_{suffix}_2k"]
            assert tex.get_editor_property("srgb") == (suffix=="diff")
            assert tex.get_editor_property("compression_settings") == getattr(u.TextureCompressionSettings,codec)
        check(True, family+" color, normal and packed mask bindings")


def verify_banks(s):
    """Check every physical source against its lens, including shared actors."""
    from unreal_light_banks import PREFIX, SIZE
    from collections import Counter

    # Component order may change across reloads. Compare the complete
    # multiset in millimetres instead of relying on editor-only indices.
    def position(v):
        return round(v.x, 1), round(v.y, 1), round(v.z, 1)

    fixtures = Counter()
    grouped = 0
    for tag, owner in s.actors.items():
        if tag.startswith(PREFIX):
            components = owner.get_components_by_class(u.RectLightComponent)
            assert len(components) == SIZE, tag
            for comp in components:
                assert not comp.get_editor_property("cast_shadows"), tag
            grouped += SIZE
        elif tag.startswith("LD_Bank_"):
            components = [owner.get_component_by_class(u.RectLightComponent)]
        else:
            continue
        for lamp in components:
            assert lamp.get_editor_property("intensity") > 0, tag
            fixtures[position(lamp.get_world_location())] += 1
    check(grouped > 10000 and s.troffers.banks, f"{grouped} fixed sources share owners")
    for state in ("Half","Bright","Flicker","Dead"):
        mesh = s.actors["LD_Troffer_"+state].get_component_by_class(u.InstancedStaticMeshComponent)
        count = 0 if state == "Dead" else mesh.get_instance_count()
        for i in range(count):
            panel = mesh.get_instance_transform(i, True)
            local = u.Vector(0,-13.7 if state=="Half" else 0,-2.7)
            origin = position(u.MathLibrary.transform_location(panel, local))
            if fixtures[origin] < 1:
                raise AssertionError(f"{state} {i} missing source at {origin}")
            fixtures[origin] -= 1
        check(True, f"verified all {count} {state} sources at their live banks")
    check(not any(fixtures.values()), "no extra lights or duplicate banks")


def first_session():
    while live.session is None:
        yield
    s = live.session
    position = s.pawn.get_actor_location
    check(abs(position().y - threshold.START[1]*100) < 5, "spawned on Level 0")
    batches = u.GameplayStatics.get_all_actors_of_class(s.world, batch_class)
    count = sum(b.get_component_by_class(u.InstancedStaticMeshComponent).get_instance_count()
                for b in batches)
    panels = signs()
    expected = (sum(1 for _ in scene.furnished(panels)) + 3*sum(1 for _ in threshold.darkness())
                + sum(1 for _ in stack.ramp_parts()) + sum(1 for _ in scene.service_doors()))
    import threshold_returns
    expected += sum(1 for layer in threshold.LAYERS for _ in threshold_returns.partitions(layer))
    expected += len(threshold.OPENINGS)*3
    import meg_plan
    expected += sum(1 for _ in meg_plan.shell()) + meg_plan.RING_SEGMENTS
    feet = s.actors["LD_PawnFootprints"].get_component_by_class(u.InstancedStaticMeshComponent)
    check(feet.get_instance_count()>0 and feet.get_collision_response_to_channel(
        u.CollisionChannel.ECC_VISIBILITY)==u.CollisionResponseType.ECR_IGNORE,"low props do not block shots above them")
    # The beacon uses the same batch class, but it is spawned after loading the map.
    beacon = sum(part.get_instance_count() for part in s.anchor.mesh.groups.values())
    check(beacon > 0 and s.anchor.mesh.state == s.run.convergence.state,
          f"runtime anchor has {beacon} pieces")
    check(count-beacon == expected+feet.get_instance_count(), f"reloaded {count-beacon} map instances")
    verify_banks(s)
    check_sets(s)
    surfaces = {b.get_component_by_class(u.InstancedStaticMeshComponent).get_material(0).get_name()
                for b in batches}
    check(all("M_Halls_"+key in surfaces for key in ("acoustic","wallpaper","carpet","concrete")),
          "Level 0 and 1 finishes")
    carpet = u.load_asset("/Game/Expedition/Surfaces/M_Halls_carpet")
    textures = {tex.get_name(): tex for tex in u.MaterialEditingLibrary.get_used_textures(carpet)}
    for channel, compression in (("diff","TC_DEFAULT"), ("nor_dx","TC_NORMALMAP"),
                                 ("mask","TC_MASKS"), ("wear","TC_MASKS")):
        tex = textures.get(f"ld_weave_{channel}_1k")
        check(tex and tex.get_editor_property("srgb") == (channel=="diff")
              and tex.get_editor_property("compression_settings") ==
              getattr(u.TextureCompressionSettings,compression),
              f"carpet uses {channel} with correct color space and compression")
    from threshold_fluorescence import BANKS
    fixtures = {}
    for actor in batches:
        component = actor.get_component_by_class(u.InstancedStaticMeshComponent)
        asset = component.get_editor_property("static_mesh")
        if asset.get_name() == "SM_LD_ServiceDoor":
            check(component.get_instance_count() == sum(1 for _ in scene.service_doors())
                  and all(component.get_materials()), "instanced steel corridor doors")
        if asset.get_name().startswith("SM_LD_Troffer_"):
            fixtures[asset.get_name().split("_")[-1]] = component
    for state,banks in BANKS.items():
        lamp = fixtures[state]
        finishes = tuple(lamp.get_material(lamp.get_material_index(slot)).get_name()
                         for slot in ("bank_a","bank_b"))
        check(lamp.get_instance_count()>0 and finishes==tuple("M_Troffer_"+b for b in banks),
              f"{state} fixture with independent lens banks")
    for suffix in ("","1","2"):
        lining = u.load_asset("/Game/Expedition/M_Threshold_Depth"+suffix)
        check({tex.get_name() for tex in u.MaterialEditingLibrary.get_used_textures(lining)}
              ==set(textures),"same carpet maps on shaft returns "+(suffix or "0"))
    grade = s.actors["LD_Grade"].get_editor_property("settings")
    check(grade.get_editor_property("override_bloom_intensity") and
          grade.get_editor_property("bloom_intensity") > 1, "bloom override survived reload")
    clips = s.combat.sound.clips
    check(len(clips) == 10 and all(w.get_editor_property("duration") > 0 for w in clips.values())
          and clips["hum"].get_editor_property("looping"), "sound assets and looping hum")
    if "-AudioMixer" in u.SystemLibrary.get_command_line():
        check(s.combat.sound.office and s.combat.sound.office.is_playing(), "audio mixer playing hum")
    mounted = {}
    for actor in u.GameplayStatics.get_all_actors_of_class(s.world, u.TextRenderActor):
        pos = actor.get_actor_location()
        label = actor.get_component_by_class(u.TextRenderComponent).get_editor_property("text")
        mounted[round(pos.x/100,1),round(pos.y/100,1),str(label)] = pos.z
    for x,y,z,yaw,text,_ in panels:
        angle = math.radians(yaw)
        at = (round(x+.05*math.cos(angle),1),round(y+.05*math.sin(angle),1),text)
        if abs(mounted.get(at,0)-z*100) > 1:
            raise AssertionError(f"Missing transit legend {at} in {len(mounted)} labels")
    check(len(panels) > 0, f"{len(panels)} transit legends loaded in position")
    check(all(s.hud.viewport.is_widget_added(panel) for panel,_ in s.hud.widgets), "HUD attached")
    check(len(list(scene.residents())) == 21, "roster complete")
    check_model(s.actors["LD_FlickerModel"],"Flicker")
    check(all(obj.get_editor_property("hidden") for obj in s.parts), "Stalker mesh with invisible hit zones")
    props = list(scene.service_props())
    for key,model,x,y,yaw in props:
        component = s.actors["LD_Prop_"+key].get_component_by_class(u.StaticMeshComponent)
        assert component.get_editor_property("static_mesh").get_name() == "SM_LD_"+model
        assert any(mat.get_name().startswith("M_Halls_") for mat in component.get_materials())
    check(bool(props), f"{len(props)} service props, wood and painted metal")
    # Let PIE take the input focus before the first press, including cold starts.
    for _ in range(45):
        yield
    yield from tap("R")
    check(s.guided and not s.run.active,"Level 0 station guidance")
    yield from fitting(s)
    for a,b in zip(threshold.HOME,threshold.HOME[1:]):
        x,y = threshold.center(a)
        gx,gy = threshold.center(b)
        yield from walk_to(s,math.degrees(math.atan2(gy-y,gx-x)),gx,gy)
    yield from walk_to(s,90,0,-79)
    check(position().y > threshold.EDGE*100 and not s.run.active,"walked Level 0 to station without travel")
    for cell,neighbors in threshold.layout().items():
        for dest in neighbors:
            if dest<=cell:
                continue
            place(*threshold.center(cell))
            x,y = threshold.center(dest)
            goal = u.Vector(x*100,y*100,scene.EYE*100)
            s.pawn.set_actor_location(goal,True,True)
            if (position()-goal).length() > 1:
                raise AssertionError(f"Office path blocked at {cell} to {dest}")
    check(True,"swept every Level 0 doorway")
    yield from walk_drill(s)
    yield from drop_drill(s)
    place(0,-79)
    yield
    yield from animated_crew(s)
    return (yield from station_leg(s))


def station_leg(s):
    """Resume checks at the crew and gate without replaying every shaft."""
    position = s.pawn.get_actor_location
    for row,x,y in scene.residents():
        place(x-1,y,0)
        yield from tap("F")
        check(row["line"] in s.message, "talk to " + row["name"])
    place(0,scene.DOOR_Y-1.6,90)
    command("Input.+key W 1")
    start = s.time
    while s.time-start < 1.25:
        yield
    command("Input.-key W")
    u.log("LD: Gate position " + str(position()))
    check(-6100 < position().y < -6000, "walk input and solid gate")
    yield from tap("F")
    check(s.run.active and s.open, "deployed by F")
    yield from tap("Escape")
    check(s.menu.page == "field" and not s.menu._shelter(), "deployment overrides safe station")
    yield from tap("Down")
    yield from tap("Enter")
    check(s.preferences.is_open, "open settings from field menu")
    yield from tap("Escape")
    check(s.menu.page == "field" and not s.preferences.is_open, "return to menu")
    yield from tap("Escape")
    check(not s.menu.page and s.run.active, "resume deployed session")
    yield from tap("O")
    check(not s.operator.active, "no fitting during deployment")
    walk_graph(s)
    place(0,scene.DOOR_Y-.65)
    command("Input.+key W 1")
    start = s.time
    while s.time-start < 1.5:
        yield
    command("Input.-key W")
    check(not s.open and position().y >= scene.RECEIVING_ENTRY[1]*100-1,
          "crossed, resealed and arrived at Receiving")
    yield from range_drill(s)
    return (yield from transactions(s))


def transactions(s):
    """Exercise station, inventory and extraction independently of the long walk."""
    position = s.pawn.get_actor_location
    x,y = scene.ZONES[scene.BOOTH]
    place(x+scene.EXIT_OFFSET,y+6,90)
    yield
    check(s.nearby(position().x/100,position().y/100).key == scene.BOOTH, "ticket booth in focus")
    yield from tap("F")
    check(s.run.active and "requires" in s.message,
          f"hidden booth rejects empty pack: {s.message}, menu={s.menu.page}, keys={s.held}")
    place(-2,-3.5,90,-35)
    yield from tap("F")
    check("Tickets 5" in s.run.status and s.run.sanity < 100, "arrival loot and drain")
    yield from tap("F")
    check("already" in s.message, "one loot per cache")
    yield from pack_drill(s)
    from expedition_run import WATER, EMPTY_BOTTLE
    yield from tap("I")
    grid = s.terminal.layout
    grid.select(next(i for i, row in enumerate(grid.cells) if row and row.key == WATER))
    yield from tap("Enter")
    for _ in range(s.terminal.context_actions.index("Drink")):
        yield from tap("Down")
    yield from tap("Enter")
    check("Drank" in s.message and s.run._inventory.carried.quantity(EMPTY_BOTTLE) == 1,
          "Almond Water from inventory leaves a bottle")
    yield from tap("I")
    yield from tap("N")
    check(s.target != scene.STABLE, "navigation input")
    yield from tap("R")
    check(s.target == scene.STABLE, "return guidance")
    x,y = scene.ZONES[scene.FLICKER]
    place(x-1,y)
    s.pc.set_control_rotation(u.Rotator(yaw=0))
    while s.run.active and not s.run.injuries.health.bleeding:
        yield
    check(s.run.active and not s.run.vest and s.run.injuries.health.hp["thorax"] == 48,
          "first unarmored strike wounds; can escape and extract")
    x,y = scene.ZONES[scene.STABLE]
    place(x+scene.EXIT_OFFSET,y+6,90)
    yield from tap("F")
    check(not s.run.active, "stable return")
    while s.return_at:
        yield
    check(abs(position().x+800) < 5, "safe room after fade")
    yield from deposit_after_return(s)
    check("deposited" in s.message, f"storage: {s.message}")
    yield from tap("I")
    check(s.terminal.mode == "locker", "open locker panel")
    for _ in range(len(s.terminal.rows())):
        if s.terminal.rows()[s.terminal.index].key == TICKET:
            break
        yield from tap("K")
    yield from tap("Right")
    yield from tap("E")
    check("Withdrew" in s.message and "Tickets 2 " in s.run.status, "split stack to pack")
    yield from tap("F")
    yield from tap("Right")
    yield from tap("E")
    check("Stored" in s.message and "Tickets 0 " in s.run.status, "bank partial stack again")
    yield from tap("I")
    place(-5,-66.6,90)
    yield from tap("F")
    check("Contributed" in s.message, "project board")
    saved = s.run.status
    check(ExpeditionRun(live.save_path).status == saved, "save reload")
    for hidden in (True,False):
        place(0,scene.DOOR_Y-1,90)
        yield from tap("F")
        place(-2,-3.5,90,-35)
        yield from tap("F")
        if hidden:
            x,y = scene.ZONES[scene.BOOTH]
            place(x+scene.EXIT_OFFSET,y+6,90)
            yield from tap("F")
            check(not s.run.active and "Extracted" in s.message, "ticket booth with ticket")
        else:
            trader = next(p for p in s.places if p.key == scene.TRADER)
            place(trader.x-1,trader.y,0)
            yield from tap("I")
            check(s.terminal.mode == "trade", "Turnstile opens on site")
            heading = s.pc.get_control_rotation().yaw
            yield from tap("E")
            check("Need" in s.message, "no unaffordable purchase")
            balance = s.run._inventory.carried.quantity(TICKET)
            yield from tap("F")
            credit = s.terminal.rows()[0].price
            yield from tap("E")
            check("Sold" in s.message and s.run._inventory.carried.quantity(TICKET) == balance+credit, "sell scrap")
            yield from tap("F")
            yield from tap("K")
            cost = s.terminal.rows()[s.terminal.index].price
            yield from tap("E")
            check("Bought" in s.message and any(row[0]==BATTERY for row in s.run.pack)
                  and s.run._inventory.carried.quantity(TICKET) == balance+credit-cost, "buy battery")
            # Fund the test profile only. Use the actual trader UI and prices for gear.
            purchases = {VEST:1,"weapon_service_pistol":1, "ammo_9mm_crude":8}
            budget = sum(r.price * purchases.get(r.key,0) for r in s.terminal.rows())
            pack = s.run._inventory.carried
            initial = pack.quantity(TICKET)
            pack.add_item(s.run._registry,TICKET,budget)
            for item, qty in purchases.items():
                for _ in s.terminal.rows():
                    if s.terminal.rows()[s.terminal.index].key == item:
                        break
                    yield from tap("K")
                for _ in range(qty - 1):
                    yield from tap("Right")
                if qty > 1:
                    check(s.terminal and s.terminal.quantity == qty and
                          abs(s.pc.get_control_rotation().yaw-heading) < .1,
                          "quantity arrows do not turn away from the trader")
                yield from tap("E")
                check("Bought" in s.message and s.run._inventory.carried.quantity(item) == qty,
                      "buy via terminal " + item)
            check(s.run._inventory.carried.quantity(TICKET) == initial, "pistol kit debited at seed prices")
            check(s.run.vest, "traded vest worn")
            place(0,0)
            yield from tap("F")
            check(s.terminal is None, "cancel when leaving trade range")
            for zone in (*scene.WINGS,"fogged_storage_bay","utility_room_cluster"):
                x,y = scene.ZONES[zone]
                place(x-2,y-3.5,90,-30)
                yield from tap("F")
                check("Looted" in s.message, "loot " + zone)
                yield from tap("F")
                check("already" in s.message, "no repeat " + zone)
            pack = s.run._inventory.carried
            yield from tap("L")
            while s.combat.field.reloading:
                yield
            check(s.combat.field.loaded == 8, "field weapon loaded from pack")
            x,y = scene.ZONES[scene.FLICKER]
            place(x-8,y)
            s.pc.set_control_rotation(u.Rotator(yaw=0))
            yield
            yield
            check(s.combat.trace() in s.parts, "Flicker Stalker in sight")
            before = pack.quantity("ammo_9mm_crude")
            yield from tap("LeftMouseButton")
            check(s.hunter.staggered and pack.quantity("ammo_9mm_crude") == before-1,
                  "live shot interrupts Stalker and consumes one round")
            yield from tap("I")
            check(s.terminal.mode == "pack", "inspect field pack")
            place(x,y)
            while s.run.active and not s.run.injuries.health.bleeding:
                yield
            check(s.run.active and s.run.injuries.health.hp["thorax"] == 61, "vest reduced first strike")
            while s.run.active and s.run.injuries.health.hp["thorax"] == 61:
                yield
            check(s.run.active and s.run.injuries.health.hp["thorax"] == 22, "vest buys another warning")
            while s.run.active:
                yield
            check("died" in s.message and s.run.status == saved, "Stalker hard loss, safe state intact")
            check(s.terminal is None, "death closed field pack")
        while s.return_at:
            yield
    for _ in range(4):
        place(0,scene.DOOR_Y-1,90)
        yield from tap("F")
        assert not s.run.vest and not s.run.injuries.health.bleeding
        place(-2,-3.5,90,-35)
        yield from tap("F")
        x,y = scene.ZONES[scene.STABLE]
        place(x+scene.EXIT_OFFSET,y+6,90)
        yield from tap("F")
        while s.return_at:
            yield
        yield from deposit_after_return(s)
        place(-5,-66.6,90)
        yield from tap("F")
    check(s.run.lamp and ExpeditionRun(live.save_path).lamp, "Signal Lamp completed and saved")
    check(not s.actors["LD_Signal"].get_editor_property("hidden"), "lamp visible in world")
    return contents(s.run)


def unarmed_drill(s):
    from field_sites import DENS

    for kind, den in DENS.items():
        x, y = den.xy
        creature = s.field.encounters[kind]
        place(x, y - 1.25 if kind == "Clump" else y + .85)
        s.pc.set_control_rotation(u.Rotator(yaw=90))
        if kind == "Smiler":
            mesh = s.field.bodies[kind].get_component_by_class(u.StaticMeshComponent)
            for slot in ("shroud","strand","glint"):
                index = mesh.get_material_index(slot)
                check(index >= 0 and mesh.get_material(index).get_name()=="M_Field_Entity_"+slot,
                      "Smiler slot " + slot)
            yield from tap("G")
        if kind == "Clump":
            command("Input.+key W 1")
        until = s.time + .8
        while creature.phase != "windup" and s.time < until:
            yield
        if kind == "Clump":
            command("Input.-key W")
            s.move.stop_movement_immediately()
        check(creature.phase == "windup" and s.field.warning, "warned contact " + kind)
        if kind == "Hound":
            s.pc.set_control_rotation(u.Rotator(yaw=-90))
        elif kind == "Duller":
            place(x-2, y)
        elif kind == "Smiler":
            yield from tap("G")
        elif kind in ("Weaver", "Mimic"):
            place(*den.along(3.4))
        until = s.time + 1.8
        while s.time < until:
            yield
        check(creature.phase not in ("windup","cooldown") and s.run.injuries.health.hp["thorax"] == 100,
              "unarmed escape " + kind)
    place(0,0)
    yield


def field_drill(s):
    from field_sites import DENS, marker, ration_sites, tag_model
    from expedition_run import AMMO, RESUPPLY

    field = s.field
    stored = contents(s.run)
    yield from unarmed_drill(s)
    count = lambda: s.run._inventory.carried.quantity(AMMO)
    tags = [p for p in s.places if p.action == "loot"]
    for p in tags:
        check_model(s.actors[marker("Tag",p.key)], tag_model(p.key))
    check(len(tags) == 20 and "LD_TradePlate" not in s.actors,
          "20 physical cache tags; no floating trade plate")
    sites = {p.key:p for p in ration_sites()}
    for zone in scene.WINGS:
        yield from tap("B")
        p = sites[zone]
        check(s.target == zone and "m" in s.guide.hint(0,0,0,zone), "route to " + zone)
        case = s.actors[marker("Ration",zone)]
        check_model(case, "RationCase")
        check_model(s.actors[marker("Stand",zone)], "RationStand")
        place(p.x,p.y+1.6,-90,-21)
        before = count()
        yield from tap("F")
        check(case.get_editor_property("hidden") and count() == before + RESUPPLY[zone][AMMO]
              and not s.run.searched(zone), "live field bundle at " + zone)
        pack = s.run.pack
        yield from tap("F")
        check("already" in s.message and s.run.pack == pack, "no duplicate " + zone)
    place(p.x-4,p.y+1.6,-90,-35)
    yield from tap("F")
    check(s.run.searched(zone) and s.actors[marker("Tag",zone)].get_editor_property("hidden"),
          "regular cache still usable, search tag cleared")
    # Supply no ammunition via test fixtures. The field pistol uses the case rounds.
    if not s.combat.field.owned:
        s.run._inventory.carried.add_item(s.run._registry,"weapon_service_pistol")
    yield from tap("L")
    while s.combat.field.reloading:
        yield
    check(s.combat.field.loaded == 8 and count() == 14, "field cases supply a full magazine + six")
    for kind, den in DENS.items():
        yield from tap("H")
        check(s.target == kind and "m" in s.guide.hint(0,0,0,kind), "scanner route " + kind)
        creature = field.encounters[kind]
        mesh = field.bodies[kind].get_component_by_class(u.StaticMeshComponent)
        check(mesh.get_editor_property("static_mesh").get_name() == "SM_LD_" + kind
              and all(m and m.get_name().startswith("M_Field_") for m in mesh.get_materials()),
              "field model + materials " + kind)
        place(*den.along(6.))
        s.pc.set_control_rotation(u.Rotator(yaw=-90 if den.axis[1] else 180))
        yield
        if kind == "Smiler":
            yield from tap("G")
            check(field.lens.get_editor_property("intensity") > 0 and creature.phase == "stalk",
                  "torch attracts Smiler")
            yield from tap("G")
            check(not field.light_on and creature.phase == "watch", "darkness breaks Smiler pursuit")
        # Let moving cores reach their leash, then aim the real player camera.
        until = s.time + 1.5
        while s.time < until:
            yield
        check(kind in field.warning and creature.phase != "windup", "approach warning " + kind)
        origin = s.combat.camera.get_camera_location()
        target = field.cores[kind].get_actor_location()
        s.pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(origin,target))
        yield
        yield
        check(s.combat.trace() == field.cores[kind], "unobstructed visibility trace " + kind)
        before = count()
        yield from tap("LeftMouseButton")
        check(creature.phase == "stagger" and count() == before-1,
              "one live round interrupts " + kind)
    den = DENS["Weaver"]
    yield from tap("G")
    place(*den.xy)
    yield
    yield
    check(field.encounters["Weaver"].phase == "windup" and not s.run.injuries.health.bleeding,
          "overhead warning before contact")
    place(*den.along(3.2))
    yield
    yield
    check(field.encounters["Weaver"].phase == "hang", "stepped clear of dropping web")
    # A side strike can split damage with an arm. Face the web from just
    # inside its footprint and allow time for four warnings and recoveries.
    s.pc.set_control_rotation(u.Rotator(yaw=180))
    place(*den.along(.9))
    until = s.time + 21.
    while s.run.active and s.time < until:
        yield
    check(not s.run.active and "Weaver" in s.message and count() == 0
          and not field.light_on and contents(s.run) == stored, "contact loss, torch off, safe locker")
    while s.return_at:
        yield
    place(0,scene.DOOR_Y-1,90)
    yield from tap("F")
    check(s.run.active and not any(s.actors[marker("Ration",key)].get_editor_property("hidden")
                                   for key in sites), "redeploy rearms emergency cases")
    place(p.x,p.y+1.6,-90,-21)
    yield from tap("F")
    remaining = count()
    x,y = scene.ZONES[scene.STABLE]
    place(x+scene.EXIT_OFFSET,y+6,90)
    yield from tap("F")
    check(remaining > 0 and not s.run.active and count() == remaining, "live rounds survive extraction")
    while s.return_at:
        yield
    yield from deposit_after_return(s)
    check(count() == 0 and any(key==AMMO and n>=remaining for key,_,n in contents(ExpeditionRun(live.save_path))),
          "deposited live rounds survive save reload")


def test():
    if "-LDCatalogReview" in u.SystemLibrary.get_command_line():
        from unreal_catalog_drill import exercise
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from exercise(live.session, command, check)
        return
    if "-LDArmoryReview" in u.SystemLibrary.get_command_line():
        from unreal_armory_drill import exercise
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from exercise(live.session, command, check)
        return
    if "-LDHQReview" in u.SystemLibrary.get_command_line():
        from unreal_meg_drill import exercise
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from exercise(live.session, command, check)
        return
    if "-LDHubViews" in u.SystemLibrary.get_command_line():
        from unreal_hub_drill import exercise
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from exercise(live.session, command, place, check, verify_banks)
        return
    if "-LDLean" in u.SystemLibrary.get_command_line():
        from unreal_lean_drill import exercise
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from exercise(live.session, command, place, check)
        return
    if "-LDMakeCards" in u.SystemLibrary.get_command_line():
        from unreal_roster_cards import capture
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from capture(live.session, command, place, check)
        return
    if "-LDTraces" in u.SystemLibrary.get_command_line():
        from unreal_trace_drill import exercise
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from exercise(live.session, command, place, check)
        return
    if "-LDLongGuns" in u.SystemLibrary.get_command_line():
        from unreal_long_gun_drill import exercise
        while live.session is None:
            yield
        assert live.session.run._path == live.save_path
        yield from exercise(live.session, command, place, check)
        return
    if "-LDTransactionsOnly" in u.SystemLibrary.get_command_line():
        while live.session is None:
            yield
        s = live.session
        place(0,scene.DOOR_Y-1,90)
        yield from tap("F")
        yield from transactions(s)
        u.log("LD: TRANSACTION DRILL PASSED")
        return
    if "-LDFieldOnly" in u.SystemLibrary.get_command_line():
        while live.session is None:
            yield
        place(0,scene.DOOR_Y-1,90)
        yield from tap("F")
        yield from field_drill(live.session)
        u.log("LD: FIELD DRILL PASSED")
        return
    if "-LDStationLeg" in u.SystemLibrary.get_command_line():
        while live.session is None:
            yield
        for _ in range(30):
            yield
        stored = yield from station_leg(live.session)
    else:
        stored = yield from first_session()
    check(bool(stored), "left supplies in the locker")
    level.editor_request_end_play()
    while level.is_in_play_in_editor() or live.session is not None:
        yield
    yield
    level.editor_request_begin_play()
    while live.session is None:
        yield
    s = live.session
    check(not s.run.active and contents(s.run) == stored, "locker restored across PIE restart")
    check(s.run.lamp and not s.actors["LD_Signal"].get_editor_property("hidden"),
          "completed lamp restored across PIE restart")
    place(-8,-72.3,-90)
    yield from tap("I")
    check(s.terminal.mode=="locker" and s.terminal.rows(), "locker usable after restart")
    yield from tap("E")
    check("Withdrew" in s.message, "withdraw after restart")
    yield from tap("I")
    for i,y in enumerate(stack.RAMPS):
        s.place_depth(56,y,i)
        s.pc.set_control_rotation(u.Rotator(yaw=0))
        yield
        command("Input.+key W 1")
        start = s.time
        while s.pawn.get_actor_location().x<6600 and s.time-start<7:
            yield
        command("Input.-key W")
        yield
        s.move.stop_movement_immediately()
        check(s.layer==i+1 and s.pawn.get_actor_location().x>6500,f"walked ramp to layer {i+2}")
        initial = s.run.sanity
        x,y = stack.CACHE[0]
        s.place_depth(x,y-1,i+1)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-53))
        yield from tap("F")
        check("Looted" in s.message and s.run.sanity<initial,f"office loot and sanity {i+2}")
        check(s.actors[f"LD_Supply_zero-{i+1}-0"].get_editor_property("hidden"), "empty office case removed")
        yield from tap("F")
        check("already" in s.message, "office cache cannot repeat")
        goal = u.Vector(x*100,y*100,(scene.EYE-threshold.DEPTH*(i+1))*100)
        s.pawn.set_actor_location(goal,True,True)
        check((s.pawn.get_actor_location()-goal).length()<1,"cleared pickup no longer blocks pawn")
        if i == 0:
            yield from tap("I")
            check(s.hud.pack_open and s.terminal.layout, "pack accessible below Level 0")
            yield from tap("I")
        s.place_depth(0,-226,i+1)
        goal = u.Vector(0,-23700,(scene.EYE-threshold.DEPTH*(i+1))*100)
        s.pawn.set_actor_location(goal,True,True)
        yield
        check((s.pawn.get_actor_location()-goal).length()<1,f"entered office maze {i+2}")
    x,y = stack.GATES[-1]
    s.place_depth(x+1,y,3)
    s.pc.set_control_rotation(u.Rotator(yaw=180))
    yield from tap("F")
    check(s.layer==0 and s.run.active and s.pawn.get_actor_location().y>-6000,"deep service entry")
    yield from field_drill(s)
    u.log("LD: STATION LEG PASSED" if "-LDStationLeg" in u.SystemLibrary.get_command_line()
          else "LD: EXPEDITION SMOKE PASSED")


def step(_dt):
    try:
        if live.failure:
            raise RuntimeError(live.failure)
        if time.monotonic() > deadline:
            raise TimeoutError("PIE smoke timed out")
        next(suite)
        return
    except StopIteration:
        pass
    except Exception:
        u.log_error("LD: EXPEDITION SMOKE FAILED\n" + traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    live.save_path = live.DEFAULT_SAVE
    temp.cleanup()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


level = u.get_editor_subsystem(u.LevelEditorSubsystem)
immersive = "-immersive" in u.SystemLibrary.get_command_line()
if not immersive:
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if world.get_name() != "LD_ServiceHalls_Expedition":
        assert level.load_level("/Game/Maps/LD_ServiceHalls_Expedition")
    batch_class = u.EditorAssetLibrary.load_blueprint_class("/Game/Expedition/BP_HallBatch")
temp = TemporaryDirectory()
profile = live.DEFAULT_SAVE.name if "-LDHubViews" in u.SystemLibrary.get_command_line() else "smoke.json"
live.save_path = Path(temp.name) / profile
deadline = time.monotonic() + (720 if "-LDCatalogReview" in u.SystemLibrary.get_command_line() else 345)
suite = test()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(step)
if not immersive:
    level.editor_request_begin_play()
