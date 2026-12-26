"""Offscreen PIE lighting review. Run with -ExecutePythonScript, not in a live editor."""
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
import time
import traceback

import unreal as u

import ld_expedition as live
import threshold
import threshold_maze

# Name, floor index, XY metres, control yaw and pitch. Preserve the first
# three angles for comparing the direction of the bounce across revisions.
VIEWS = [
    ("OPENING",0,26,-123,0,-16),
    ("LIP",0,20.4,-132.55,-82,-31),
    ("SHAFT",0,26,-122,190,-45),
    ("WIDE",0,20.6,-141.35,83,-9),
    ("DROP",0,20.65,-133.31,-69,-58),
    ("OFFICE",0,*threshold.START,90,0),
    ("RAMP",0,55.5,-153,0,-25),
    ("LADDER",1,24.7,-121.85,208,22),
    ("FURNITURE",1,0,-118,90,0),
    ("GALLERY",1,*threshold_maze.center(threshold_maze.ENTRY),-90,0),
    ("LIP_2",1,20.4+threshold.OFFSETS[1],-132.55,-82,-31),
    ("LIP_3",2,20.4+threshold.OFFSETS[2],-132.55,-82,-31),
    ("INTACT",0,21,-135.56,-90,-53),
    ("BREAK",0,21,-136.07,-90,-76),
    ("OPEN",0,21,-135.56,-90,-53),
    ("GRID",0,20.4,-132.55,-82,-31),
]


def capture():
    while not live.session:
        yield
    session = live.session
    u.SystemLibrary.execute_console_command(session.world,"r.ScreenPercentage 100",session.pc)
    root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    shots = root / "Screenshots" / "WindowsEditor"
    review = Path(mkdtemp(prefix="LightingReview-",dir=root))
    for name,layer,x,y,yaw,pitch in VIEWS:
        session.level(layer)
        session.place_depth(x,y,layer)
        session.pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
        if name=="BREAK":
            while not session.transit or session.time-session.transit[0]<.46:
                yield
            if not session.collapsing:
                raise AssertionError("Missing breakaway floor")
        else:
            for _ in range(38):
                yield
            if session.layer != layer or session.transit:
                raise AssertionError("Camera no longer stands on solid ground: "+name)
        previous = set(shots.glob("ScreenShot*.png"))
        u.SystemLibrary.execute_console_command(session.world,"Shot",session.pc)
        for _ in range(120):
            yield
            added = set(shots.glob("ScreenShot*.png")) - previous
            if len(added)==1:
                break
        else:
            raise TimeoutError("Expected one new screenshot: "+name)
        for _ in range(4):
            yield
        data = added.pop().read_bytes()
        if not data.endswith(b"IEND\xaeB`\x82"):
            raise RuntimeError("Incomplete screenshot: "+name)
        (review / ("THRESHOLD_"+name+".png")).write_bytes(data)
        u.log("LD: CAPTURE "+name)
        while session.transit:
            yield
    u.log("LD: LIGHTING REVIEW READY "+str(review))


def step(dt):
    try:
        if live.failure or time.monotonic()>deadline:
            raise RuntimeError(live.failure or "Lighting review timed out")
        next(frames)
        return
    except StopIteration:
        pass
    except Exception:
        u.log_error(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    live.save_path = live.DEFAULT_SAVE
    profile.cleanup()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


level = u.get_editor_subsystem(u.LevelEditorSubsystem)
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if world.get_name()!="LD_ServiceHalls_Expedition":
    assert level.load_level("/Game/Maps/LD_ServiceHalls_Expedition")
saved = live.DEFAULT_SAVE.parents[1]
profile = TemporaryDirectory(dir=saved)
live.save_path = Path(profile.name)/"review.json"
deadline = time.monotonic()+150
frames = capture()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(step)
level.editor_request_begin_play()
