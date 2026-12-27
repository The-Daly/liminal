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
    ("LIP",0,19,-132.25,-76,-26),
    ("SHAFT",0,20.24,-116.46,193,-48),
    ("WIDE",0,23,-144.04,100,-11),
    ("DROP",0,19,-135.87,-35,-54),
    ("OFFICE",0,*threshold.START,90,0),
    ("RAMP",0,55.7,-154.1,12,-17),
    ("LADDER",1,18.7,-115.85,208,22),
    ("FURNITURE",1,0,-118,90,0),
    ("GALLERY",1,*threshold_maze.center(threshold_maze.ENTRY),-90,0),
    ("LIP_2",1,19+threshold.OFFSETS[1],-132.25,-76,-26),
    ("LIP_3",2,19+threshold.OFFSETS[2],-132.25,-76,-26),
    ("SLOPE",0,57.1,-151.94,-15,-31),
    ("CEILING",0,0,-123,90,21),
    ("DIFFUSERS",0,23,-143.6,100,20),
    ("WALKWAY",0,28.2,-123,0,-16),
    ("CARPET",0,0,-123,10,-65),
    ("BRIGHT",0,-7.5,-122.4,90,52),
    ("HALF",0,-7.5,-123.6,-90,52),
    ("DEAD",0,-4.5,-123.6,-90,52),
    ("FLICKER",0,-4.5,-122.4,90,52),
]


def player_views(s):
    """Review the actual operator, HUD and inventory with a disposable pack."""
    from expedition_panel import Terminal
    from field_sites import DENS, ration_sites

    s.operator.handle(s, {"O"}, set(), 0)
    s.operator.handle(s, {"Q"}, set(), 0)
    for index, role in enumerate(live.scene.PRESETS):
        if index:
            s.operator.handle(s, {"Right"}, set(), 0)
        for label, angle in (("FRONT", 18.), ("PACK", 157.)):
            s.operator.angle = angle
            yield role + "_" + label
    s.operator.handle(s, {"O"}, set(), 0)
    s.guided = True
    s.pc.set_control_rotation(u.Rotator(yaw=90))
    yield "OFFICE_HUD"
    s.interact(next(p for p in s.places if p.action == "deploy"))
    assert s.run.active
    s.place_depth(-1.,-4.,0)
    s.pc.set_control_rotation(u.Rotator(yaw=115, pitch=-28))
    yield "RECEIVING"
    s.interact(s.nearby(-1.,-4.))
    site = next(ration_sites())
    s.place_depth(site.x-.56, site.y+1.56,0)
    s.pc.set_control_rotation(u.Rotator(yaw=-70, pitch=-17))
    s.target = site.key
    yield "RESUPPLY"
    s.interact(site)
    s.place_depth(site.x, site.y+6,0)
    s.pc.set_control_rotation(u.Rotator(yaw=-90))
    s.terminal = Terminal(s.run, "pack")
    s.hud.show_terminal(s.terminal)
    yield "INVENTORY"
    s.terminal = None
    s.hud.show_terminal(None)
    # Only the disposable photo profile gets the pistol; rounds came from the case.
    s.run._inventory.carried.add_item(s.run._registry, "weapon_service_pistol")
    s.combat.field.reload()
    s.target = "Hound"
    s.place_depth(*DENS["Hound"].along(4.5),0)
    s.pc.set_control_rotation(u.Rotator(yaw=-90,pitch=-10))
    yield "FIRST_PERSON"


def capture():
    while not live.session:
        yield
    session = live.session
    u.SystemLibrary.execute_console_command(session.world,"r.ScreenPercentage 100",session.pc)
    root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    shots = root / "Screenshots" / "WindowsEditor"
    review = Path(mkdtemp(prefix="LightingReview-",dir=root))
    fault_test = "-LDLampTest" in u.SystemLibrary.get_command_line()
    views = VIEWS[-1:] if fault_test else VIEWS
    if "-LDWalkViews" in u.SystemLibrary.get_command_line():
        views = [
            ("JAMB",0,-.65,-237.4,24,-28),
            ("JAMB_SIDE",0,.24,-237.,48,-39),
            ("ATRIUM",0,77.9,-123.65,-17,0),
            ("COURT_ENTRY",0,-1.65,-236.28,-5,-4),
            ("COURT",0,5.4,-235.2,-23,-6),
            ("CHAIRS",0,4.,-123.7,32,-5),
            ("SOFA",0,.32,-132.7,-137,-15),
            ("WALKWAY",0,21.7,-123,0,-15),
            ("OPENING",0,19.3,-123,0,-10),
            ("CRAWL",0,57.8,-123,0,-6),
            ("SLIT",0,69.25,-123,36,-4),
            ("ATRIUM_FLOOR",0,93.,-124.,-29,18),
            ("GALLERY",0,-512.35,-309.45,-5,0),
            ("LOST_DESK",0,-200.,-358.,175,-9),
            ("CARPET",0,0,-123,10,-68),
            ("OFFICE",0,0,-116,85,-4)]
    if "-LDOfficeViews" in u.SystemLibrary.get_command_line():
        views = [("Archive", 0, -.92, -123.17, 162, -25),
                 ("Desk", 0, .13, -123.15, -151, -21),
                 ("Filing", 1, -.8, -117, 85, -9),
                 ("Approach", 0, -.31, -236.82, -3, -4),
                 ("House", 0, 1.64, -237.58, 6, -5),
                 ("Secretary", 1, -2.17, -116.55, 90, -8),
                 ("Tape", 0, .3, -100., 101, -21),
                 ("Locker", 0, -7.26, -72.8, -110, -17),
                 ("Crate", 0, -1.35, -3.89, 98, -28),
                 ("Door", 1, -3.49, -102.33, 173, -9),
                 ("Dark", 0, 0, -265., -90, 0),
                 ("Medical", 0, 7.88, -69.32, 5, -12),
                 ("Shelves", 0, 76.57, 468.24, -27, -3),
                 ("Cinema", 0, 150., -210., -80, -9),
                 ("Power", 0, 630., 76., 79, 5),
                 ("Cot", 0, 7.44, -67.94, 14, -16),
                 ("ServiceDoor", 0, -7.22, -9.58, -110, -6)]
    if "-LDFieldViews" in u.SystemLibrary.get_command_line():
        from field_sites import DENS, ration_sites
        session.interact(next(p for p in session.places if p.action == "deploy"))
        assert session.run.active
        views = []
        for name, den in DENS.items():
            distance = 5.6 if name in ("Clump", "Duller") else 3.2
            pitch = {"Weaver": 23, "Hound": -17, "Smiler": -1}.get(name, -8)
            views.append((name, 0, *den.along(distance), -90 if den.axis[1] else 180, pitch))
        case = next(ration_sites())
        views.append(("Ration", 0, case.x-.56, case.y+1.56, -70, -17))
    player = "-LDPlayerViews" in u.SystemLibrary.get_command_line()
    if player:
        views = ((name,0,0,0,0,0) for name in player_views(session))
    if "-LDRoomViews" in u.SystemLibrary.get_command_line():
        from unreal_room_smoke import views as drill
        player = True
        views = ((name,0,0,0,0,0) for name in drill(session))
    if "-LDContactViews" in u.SystemLibrary.get_command_line():
        player = True
        def contacts():
            import threshold_stack as stack
            session.until = 0
            session.pc.set_control_rotation(u.Rotator(yaw=0,pitch=-14))
            a,b = threshold.center(threshold.SHAFTS[0])
            session.place_depth(a+.73,b+.64,0)
            yield ("LANDED",1)
            assert session.pc.get_control_rotation().pitch>78.
            a,b = next(threshold.ladders(1))
            session.place_depth(a+1.55,b,1)
            session.pc.set_control_rotation(u.Rotator(yaw=180,pitch=7))
            yield ("LADDER",1)
            assert session.hud.context._last[1]=="Service ladder"
            a,b = stack.CACHE[0]
            session.place_depth(a,b-1.8,1)
            session.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-37))
            yield ("PICKUP",1)
            assert session.hud.context._last[1]=="Survey supply case"
        views = ((name,layer,0,0,0,0) for name,layer in contacts())
    if "-LDToolViews" in u.SystemLibrary.get_command_line():
        from unreal_inspection_smoke import views as drill
        player = True
        views = ((name,0,0,0,0,0) for name in drill(session))
    for name,layer,x,y,yaw,pitch in views:
        if name in live.DENS:
            session.target = name
        elif name == "Ration":
            session.target = case.key
        if not player:
            session.level(layer)
            session.ramp = None
            session.elevation = 0.
            session.place_depth(x,y,layer)
        if name == "CARPET":
            # Material inspection only: lower the same PIE camera to 28 cm.
            session.place_depth(x,y,(live.scene.EYE-.28)/threshold.DEPTH)
        if not player:
            session.pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
        for _ in range(80 if name=="LANDED" else 26 if name.startswith("PORTRAIT_") else 38):
            yield
        if session.layer != layer or session.transit:
            raise AssertionError("Camera no longer stands on solid ground: "+name)
        previous = set(shots.glob("ScreenShot*.png"))
        # Two ballast failures per 6.4 s. Sample longer than one full cycle.
        frame = 0
        start = session.time
        while True:
            command = "Shot ShowUI" if player or "-LDWithHUD" in u.SystemLibrary.get_command_line() else "Shot"
            u.SystemLibrary.execute_console_command(session.world,command,session.pc)
            for _ in range(120):
                yield
                added = set(shots.glob("ScreenShot*.png")) - previous
                if len(added)==1:
                    break
            else:
                raise TimeoutError("Expected one new screenshot: "+name)
            previous.update(added)
            for _ in range(1 if fault_test else 4):
                yield
            data = added.pop().read_bytes()
            if not data.endswith(b"IEND\xaeB`\x82"):
                raise RuntimeError("Incomplete screenshot: "+name)
            suffix = f"_{frame:03d}" if fault_test else ""
            prefix = "PLAYER_" if player else "THRESHOLD_"
            (review / (prefix+name+suffix+".png")).write_bytes(data)
            frame += 1
            if not fault_test or session.time-start>=7.2:
                break
        if fault_test:
            u.log(f"LD: LAMP SEQUENCE {frame} frames in {session.time-start:.3f} s")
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
immersive = "-immersive" in u.SystemLibrary.get_command_line()
if not immersive:
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    if world.get_name()!="LD_ServiceHalls_Expedition":
        assert level.load_level("/Game/Maps/LD_ServiceHalls_Expedition")
saved = live.DEFAULT_SAVE.parents[1]
profile = TemporaryDirectory(dir=saved)
live.save_path = Path(profile.name)/"review.json"
deadline = time.monotonic()+230
frames = capture()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(step)
if not immersive:
    level.editor_request_begin_play()
