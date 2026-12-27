"""Rendered -ExecutePythonScript PIE check; requires the optional L37 map and Water."""
from pathlib import Path
from tempfile import TemporaryDirectory
import time
import traceback

import unreal as u

import ld_expedition as live
import ld_pool_refill as pool
from expedition_run import EMPTY_BOTTLE, WATER, ExpeditionRun


def frames(n):
    for _ in range(n):
        yield


def check(empty, filled):
    pack = ExpeditionRun(path)._inventory.carried
    actual = pack.quantity(EMPTY_BOTTLE), pack.quantity(WATER)
    if actual != (empty, filled):
        raise AssertionError(f"Expected {empty} empty / {filled} full; got {actual}")


def drill():
    seed = ExpeditionRun(path)
    seed._inventory.carried.add_item(seed._registry, EMPTY_BOTTLE, 2)
    seed._save()
    before = path.read_bytes()
    level.editor_request_begin_play()
    while not (world := editor.get_game_world()) or not (
            pc := u.GameplayStatics.get_player_controller(world, 0)) or not (
            pawn := pc.get_controlled_pawn()):
        yield
    yield from frames(12)
    capsule = pawn.get_component_by_class(u.CapsuleComponent)

    def place(x, y, floor, surface=None):
        half = capsule.get_scaled_capsule_half_height()
        pawn.get_movement_component().stop_movement_immediately()
        pawn.set_actor_location(u.Vector(x, y, floor+half+2), False, True)
        yield from frames(12)
        pos = pawn.get_actor_location()
        feet = pos.z - capsule.get_scaled_capsule_half_height()
        depth = pool.water_depth(world, pawn)
        detail = (f"x={pos.x:.1f} y={pos.y:.1f} feet={feet:.2f} floor={floor} "
                  f"surface={surface} depth={depth:.2f} cm")
        u.log("LD: POOL REFILL CONTACT " + detail)
        if abs(pos.x-x) > 5 or abs(pos.y-y) > 5 or abs(feet-floor) > 6:
            raise AssertionError("Pawn did not settle on the intended bed: " + detail)
        expected = 0. if surface is None else surface-feet
        if abs(depth-expected) > .1:
            raise AssertionError("Unexpected water depth: " + detail)

    def press(down):
        command = "Input.+key F 1" if down else "Input.-key F"
        u.SystemLibrary.execute_console_command(world, command, pc)
        yield from frames(5)
        if pc.is_input_key_down(live.KEYS["F"]) != down:
            raise AssertionError("Input not delivered: " + command)

    yield from place(600, 1160, 0)
    yield from press(True)
    # L37 basins.centre(0, 0), Lantern Court: clear centre of the first
    # district bay. Its instanced water is 24 cm above the walkable bed.
    yield from place(4900, 5400, 330, 354)
    yield from press(False)
    if path.read_bytes() != before:
        raise AssertionError("Dry press or held F wrote the pack")
    u.log("LD: POOL REFILL DRY / HELD PASSED")
    for count in (1, 2, 2):
        yield from press(True)
        check(2-count, count)
        yield from press(False)
    level.editor_request_end_play()
    while level.is_in_play_in_editor() or editor.get_game_world():
        yield
    check(0, 2)
    u.log("LD: POOL REFILL DRILL PASSED")


def step(_dt):
    try:
        if time.monotonic() > deadline:
            raise TimeoutError("Pool refill PIE timed out")
        next(suite)
        return
    except StopIteration:
        pass
    except Exception:
        u.log_error("LD: POOL REFILL DRILL FAILED\n" + traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    if level.is_in_play_in_editor():
        level.editor_request_end_play()
    profile.cleanup()
    u.EditorPythonScripting.set_keep_python_script_alive(False)


level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
if level.is_in_play_in_editor() or "-executepythonscript=" not in u.SystemLibrary.get_command_line().lower():
    raise RuntimeError("Run in a fresh disposable -ExecutePythonScript process")
if not u.EditorAssetLibrary.does_asset_exist(pool.MAP):
    raise RuntimeError("Optional L37 assets required: " + pool.MAP)
if editor.get_editor_world().get_name() != "L37_Sublimity" and not level.load_level(pool.MAP):
    raise RuntimeError("Cannot load " + pool.MAP)
pool.register()
profile = TemporaryDirectory()
# Never route late PIE teardown callbacks to a real character in this process.
live.save_path = path = Path(profile.name) / "meg.json"
deadline = time.monotonic() + 120
suite = drill()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(step)
