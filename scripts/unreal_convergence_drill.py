"""Rendered -ExecutePythonScript drill. Three fresh PIE worlds, no player saves."""
import math
import time
import traceback
from pathlib import Path
from tempfile import TemporaryDirectory

import unreal as u
import ld_expedition as live
from convergence_sites import RETURN
from expedition_run import ExpeditionRun, TICKET


TEAMS = ("meg", "bntg", "clippers")


def command(s, text):
    u.SystemLibrary.execute_console_command(s.world, text, s.pc)


def frames(count):
    for _ in range(count):
        yield


def tap(s, key):
    command(s, f"Input.+key {key} 1")
    yield from frames(3)
    command(s, f"Input.-key {key}")
    yield from frames(4)


def place(s, x, y, yaw, pitch=0.):
    s.move.stop_movement_immediately()
    s.place_depth(x, y, 0)
    s.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))
    yield from frames(3)


def check(run, stage, tickets, step, stability=None):
    quest = run.convergence
    actual = run._inventory.personal.quantity(TICKET)
    status = f"{run.team} {step}: {quest.stage}, {actual} tickets, stability {quest.stability}"
    if run.active or quest.stage != stage or actual != tickets:
        raise AssertionError(f"{status}; expected Level 0, {stage}, {tickets} tickets")
    if stability is not None and quest.stability != stability:
        raise AssertionError(f"{status}; expected stability {stability}")
    u.log("LD: CONVERGENCE " + status)


def dispatch_visible(s):
    return any(str(label.get_editor_property("text")).upper().endswith("THE CONVERGENCE")
               for panel, label in s.hud.widgets
               if panel.get_visibility() == u.SlateVisibility.HIT_TEST_INVISIBLE)


def photograph(s):
    if dispatch_visible(s):
        yield from tap(s, "M")
        if dispatch_visible(s):
            raise AssertionError("M did not hide dispatch")
    yield from tap(s, "M")
    yield from frames(38)
    if not dispatch_visible(s) or s.layer or s.transit:
        raise AssertionError("Expected visible dispatch on the upper floor")
    shots = saved / "Screenshots" / "WindowsEditor"
    previous = set(shots.glob("ScreenShot*.png"))
    command(s, "Shot ShowUI")
    for _ in range(180):
        yield
        added = set(shots.glob("ScreenShot*.png")) - previous
        if len(added) > 1:
            raise RuntimeError("Ambiguous PIE screenshot")
        if not added:
            continue
        try:
            data = added.pop().read_bytes()
        except PermissionError:
            continue
        if data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB`\x82"):
            break
    else:
        raise TimeoutError("No complete Shot ShowUI PNG for " + s.run.team)
    path = review / f"{stamp}_{s.run.team}.png"
    with path.open("xb") as output:
        output.write(data)
    u.log("LD: CONVERGENCE CAPTURE " + str(path))
    yield from tap(s, "M")
    if dispatch_visible(s):
        raise AssertionError("M left the dispatch open")


def cross_return(s, stage, tickets):
    x, y = RETURN
    yield from place(s, x, y-5., 90.)
    check(s.run, stage, tickets, "outside return")
    command(s, "Input.+key W 1")
    start = s.time
    while s.pawn.get_actor_location().y < y*100:
        if s.time-start > 5:
            command(s, "Input.-key W")
            raise AssertionError(f"Return walk blocked at {s.pawn.get_actor_location()}")
        yield
    command(s, "Input.-key W")
    s.move.stop_movement_immediately()
    yield from frames(6)


def exercise(s, team):
    run = s.run
    if run.team != team:
        raise AssertionError(f"{live.save_path}: expected {team}, got {run.team}")
    site = run.convergence.site
    reward = run.convergence.reward
    baseline = run.convergence.stability
    initial = run._inventory.personal.quantity(TICKET)
    if reward <= 0:
        raise AssertionError(f"Invalid reward: {reward}")
    command(s, "r.ScreenPercentage 100")
    check(run, "assigned", initial, "fresh assignment")
    yield from cross_return(s, "assigned", initial)
    check(run, "assigned", initial, "premature return", baseline)

    # Keep the camera on the authored approach ray, looking at the anchor.
    dx, dy = site.approach[0]-site.x, site.approach[1]-site.y
    length = math.hypot(dx, dy)
    yaw = math.degrees(math.atan2(-dy, -dx))
    u.log(f"LD: CONVERGENCE {team} {site.name} ({site.x}, {site.y}) m, yaw {yaw:.1f}")

    def approach(distance, turn=0.):
        return place(s, site.x+distance*dx/length, site.y+distance*dy/length,
                     yaw+turn, -19.)

    yield from approach(4.)
    yield from tap(s, "E")
    check(run, "assigned", initial, "out of reach", baseline)
    yield from approach(length, 180.)
    yield from tap(s, "E")
    check(run, "assigned", initial, "facing away", baseline)
    yield from approach(2.)
    yield from photograph(s)
    yield from approach(length)
    yield from tap(s, "E")
    if team == "bntg":
        check(run, "calibrate", initial, "first press only", baseline)
        yield from tap(s, "E")
    check(run, "return", initial, "anchor complete")
    stability = run.convergence.stability
    if not (stability < baseline if team == "clippers" else stability > baseline):
        raise AssertionError(f"{team}: unexpected stability {baseline} -> {stability}")
    yield from tap(s, "E")
    check(run, "return", initial, "duplicate anchor action", stability)
    yield from cross_return(s, "return", initial)
    total = initial + reward
    check(run, "paid", total, "automatic payout", stability)
    yield from cross_return(s, "paid", total)
    check(run, "paid", total, "repeat crossing", stability)
    return total, stability


def drill():
    for team in TEAMS:
        live.save_path = Path(profile.name) / f"{team}.json"
        level.editor_request_begin_play()
        while live.session is None:
            yield
        total, stability = yield from exercise(live.session, team)
        level.editor_request_end_play()
        while level.is_in_play_in_editor() or live.session is not None:
            yield
        # Read the real save after teardown; don't swap objects under live actors.
        for attempt in (1, 2):
            restored = ExpeditionRun(live.save_path)
            if restored.team != team:
                raise AssertionError("Faction changed on reload: " + team)
            check(restored, "paid", total, f"reload {attempt}", stability)
        yield
    u.log("LD: CONVERGENCE DRILL PASSED")


def step(_dt):
    try:
        if live.failure:
            raise RuntimeError(live.failure)
        if time.monotonic() > deadline:
            raise TimeoutError("Convergence PIE timed out: " + str(live.save_path))
        next(suite)
        return
    except StopIteration:
        pass
    except Exception:
        u.log_error("LD: CONVERGENCE DRILL FAILED\n" + traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    live.save_path = original_save
    profile.cleanup()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


level = u.get_editor_subsystem(u.LevelEditorSubsystem)
flags = u.SystemLibrary.get_command_line().lower().split()
if "-nullrhi" in flags or "-immersive" in flags or level.is_in_play_in_editor():
    raise RuntimeError("Use a fresh rendered editor without -immersive or -nullrhi")
world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
if world.get_name() != "LD_ServiceHalls_Expedition":
    if not level.load_level("/Game/Maps/LD_ServiceHalls_Expedition"):
        raise RuntimeError("Cannot load the expedition map")
saved = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
review = saved / "ConvergenceReview"
review.mkdir(parents=True, exist_ok=True)
stamp = time.strftime("%Y%m%d_%H%M%S")
original_save = live.save_path
profile = TemporaryDirectory()
deadline = time.monotonic() + 240
suite = drill()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(step)
