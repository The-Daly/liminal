"""Unattended PIE contact sheet. Never save the temporary level or the active profile."""
import math
import time
import traceback
from tempfile import TemporaryDirectory

import unreal as u
import ld_expedition as live
from character_coverage import VOLUMES as GEAR
from character_regions import VOLUMES as BODY
from unreal_character_lab import verify, FOLDER, NAME


def draw_fit(world, actor, index, gear_only=False):
    transform = actor.get_actor_transform()

    def line(a,b,color):
        p,q = (u.MathLibrary.transform_location(transform,u.Vector(*(v*100 for v in point)))
               for point in (a,b))
        u.SystemLibrary.draw_debug_line(world,p,q,color,4.,.46)

    def ring(points,color):
        for a,b in zip(points,points[1:]+points[:1]):
            line(a,b,color)

    if not gear_only:
        # One contour per section keeps the individual limb stations legible.
        for label, shapes in BODY.items():
            color = u.LinearColor(.02,.68,.89,1)
            if label in ("eyes","ears","jaws","crown","nape"):
                color = u.LinearColor(.62,.95,1,1)
            for shape in shapes:
                points = []
                for i in range(16):
                    phase = math.tau*i/16
                    offset = [math.sin(phase),math.cos(phase)]
                    offset.insert(1 if index == 0 else 0,0)
                    points.append(tuple(c+d*r for c,d,r in zip(shape.center,offset,shape.radii)))
                ring(points,color)
        if index == 1:
            return
    visible = ({"side_r","soft_r","front","neck","helmet","visor"},
               {"front","soft_front","groin","neck","helmet","visor"},
               {"back","soft_back","side_l","soft_l","helmet","neck"})[index]
    if gear_only and index == 0:
        visible = {"extended_front","soft_front","groin","neck","helmet","visor"}
    for label in sorted(visible):
        color = (u.LinearColor(1,.65,.12,1) if label.startswith("soft") else
                 u.LinearColor(1,.18,.028,1))
        for piece in GEAR[label]:
            a,b = piece.rings()
            ring(a,color)
            ring(b,color)
            for p,q in zip(a,b):
                line(p,q,color)


def tick(frame,session):
    s = session
    if frame == 1:
        u.SystemLibrary.execute_console_command(s.world,"r.ScreenPercentage 100",s.pc)
    if frame == 15:
        s.interact(next(t for t in s.places if t.action == "deploy"))
        s.pawn.set_actor_location(u.Vector(3710,3200,158),False,True)
        s.pc.set_control_rotation(u.Rotator(yaw=0,pitch=-19))
        previews.extend(sorted((a for a in u.GameplayStatics.get_all_actors_of_class(
            s.world,u.SkeletalMeshActor) if "PatrolLab" in map(str,a.tags)),
            key=lambda a:a.get_actor_location().y))
        if len(previews) != 3:
            raise ValueError("Expected three Patrol actors")
        for actor in previews:
            component = actor.get_component_by_class(u.SkeletalMeshComponent)
            component.set_morph_target("elbow_fold_r",1.)
            if abs(component.get_socket_location("head").z - 157) > .5:
                raise RuntimeError("Unexpected PIE head position")
    if frame == 100:
        for i,actor in enumerate(previews):
            if i == 1:
                actor.set_actor_hidden_in_game(True)
            draw_fit(s.world,actor,i)
    if frame == 140:
        u.SystemLibrary.flush_persistent_debug_lines(s.world)
        for i,actor in enumerate(previews):
            actor.set_actor_hidden_in_game(True)
            actor.set_actor_rotation(u.Rotator(yaw=(-24,0,124)[i]),False)
            draw_fit(s.world,actor,i,gear_only=True)
    if frame in (85,120,160):
        u.SystemLibrary.execute_console_command(s.world,"Shot",s.pc)


def step(dt):
    global frame
    try:
        if live.failure or time.monotonic() - start > 115:
            raise RuntimeError(live.failure or "PIE timed out")
        if not live.session:
            return
        frame += 1
        tick(frame,live.session)
        if frame < 182:
            return
        u.log("LD: PATROL PREVIEW PASS")
    except Exception:
        u.log_error(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    temp.cleanup()


if __name__ == "__main__":
    args = u.SystemLibrary.get_command_line().lower()
    if "-unattended" not in args or "-renderoffscreen" not in args or "-nullrhi" in args:
        raise RuntimeError("Run only in a dedicated offscreen editor")
    verify()
    level = u.get_editor_subsystem(u.LevelEditorSubsystem)
    if u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_name() != "LD_ServiceHalls_Expedition":
        raise RuntimeError("Expected the expedition start map")
    temp = TemporaryDirectory(dir=live.DEFAULT_SAVE.parents[1])
    live.save_path = live.Path(temp.name)/"preview.json"
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    mesh = u.EditorAssetLibrary.load_asset(FOLDER+"/"+NAME)
    for y,angle in ((3100,-76),(3200,0),(3300,148)):
        instance = actors.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector(3890,y,1),u.Rotator(yaw=angle))
        instance.set_editor_property("tags",["PatrolLab"])
        instance.get_component_by_class(u.SkeletalMeshComponent).set_skeletal_mesh_asset(mesh)
    previews = []
    frame = 0
    start = time.monotonic()
    u.EditorPythonScripting.set_keep_python_script_alive(True)
    handle = u.register_slate_post_tick_callback(step)
    level.editor_request_begin_play()
