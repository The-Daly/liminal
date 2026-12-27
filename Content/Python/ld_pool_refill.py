"""Optional Level 37 PIE bridge. No dependency on the separate visit inventory."""
import json
import re

import unreal as u

import ld_expedition as live
from expedition_run import ExpeditionRun


MAP = "/Game/Expedition/Levels/L37/L37_Sublimity"
_handle = globals().get("_handle")
_held = globals().get("_held", False)


def _submerged_fraction(bottom, top):
    # L37's tagged grids are 100 cm squares in mesh space. Intersect the
    # vertical capsule axis with the sheet, including pitched raceways.
    if not bottom.z < 0 <= top.z:
        return 0.
    t = -bottom.z / (top.z - bottom.z)
    x = bottom.x + t * (top.x - bottom.x)
    y = bottom.y + t * (top.y - bottom.y)
    return t if abs(x) <= 50 and abs(y) <= 50 else 0.


def water_depth(world, pawn):
    """Actual cm above the capsule bottom, not the nominal floor depth."""
    capsule = pawn.get_component_by_class(u.CapsuleComponent)
    if not capsule:
        return 0.
    pos = pawn.get_actor_location()
    half = capsule.get_scaled_capsule_half_height()
    feet = u.Vector(pos.x, pos.y, pos.z-half)
    head = u.Vector(pos.x, pos.y, pos.z+half)
    local = u.MathLibrary.inverse_transform_location
    # These surfaces have NoCollision. Query actual instance bounds, not a
    # physics overlap or the combined bounds of all district water meshes.
    for actor in u.GameplayStatics.get_all_actors_with_tag(world, "L37_surface"):
        batch = actor.get_component_by_class(u.InstancedStaticMeshComponent)
        if batch:
            indices = batch.get_instances_overlapping_sphere(pos, half, True)
            sheets = (batch.get_instance_transform(i, True) for i in indices)
        else:
            sheets = (actor.get_actor_transform(),)
        for sheet in sheets:
            fraction = _submerged_fraction(local(sheet, feet), local(sheet, head))
            if fraction:
                # Bay grids scale local Z by .01, unlike the entry sheets.
                # Convert the intersection back to world cm using the capsule.
                return fraction * (2 * half)
    return 0.


def in_water(world, pawn):
    return water_depth(world, pawn) > 0.


def _refill():
    # live.save_path defaults to profile_path() and may be redirected by a
    # disposable drill. Never hold a stale run across presses, PIE or reloads.
    path = live.save_path
    if live.session is not None or not path.is_file():
        return "Return to the station and load your character first."
    data = json.loads(path.read_bytes())
    if not isinstance(data, dict) or not data.get("player_state_id") or data.get("active"):
        return "Profile unavailable. Bottle unchanged."
    return ExpeditionRun(path).refill("poolrooms")


def tick(_dt):
    global _held
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    if not world or not re.fullmatch(r"(?:UEDPIE_\d+_)?L37_Sublimity", world.get_name()):
        _held = False
        return
    if u.GameplayStatics.is_game_paused(world):
        return
    pc = u.GameplayStatics.get_player_controller(world, 0)
    if not pc:
        return
    button = live.KEYS["F"]
    down = pc.is_input_key_down(button)
    pressed = down and not _held and pc.was_input_key_just_pressed(button)
    _held = down
    if not pressed:
        return
    pawn = pc.get_controlled_pawn()
    if not pawn:
        return
    try:
        message = _refill() if in_water(world, pawn) else "Step into the water to refill."
    except Exception as exc:
        u.log_warning(f"LD: Poolrooms refill unavailable: {exc}")
        message = "Refill unavailable. Check the Output Log."
    u.SystemLibrary.print_string(world, message, True, False, u.LinearColor(.85, .95, 1., 1.), 2.5)
    u.log("LD: POOL REFILL " + message)


def register():
    global _handle
    if _handle is None:
        _handle = u.register_slate_post_tick_callback(tick)
