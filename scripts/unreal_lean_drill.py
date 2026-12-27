"""Rendered PIE: Level 0 reference views, corner clearance and reusable water."""
import unreal as u

from expedition_run import EMPTY_BOTTLE, SURVEY_CASES, WATER, ExpeditionRun
from unreal_play_review import controls, warmup


VIEWS = (
    ("ENTRY", 0, -123, 90, -3),
    ("OFFICE", 0, -116, 85, -4),
    ("PARALLAX", .8, -116, 85, -4),
    ("RADIATOR", .35, -117.52, -157, -14),
    ("CARPET", 0, -123, 10, -18),
    ("RETURNS", -17.35, -241.15, 94, -2),
    ("OFFSET", -21.95, -240.6, 93, -2),
    ("GALLERY", -512.35, -309.45, -5, 0),
    ("REVERSE", -468, -309, 180, 0),
    ("LOST_DESK", -200., -358., 175, -9),
    ("ATRIUM", 77.9, -123.65, -17, 0),
    ("FLOOR", 93, -124, -29, 18),
)


def exercise(s, command, place, check):
    settle, key, press, photo = controls(s, command, "LEAN")
    yield from warmup(s, command, check)
    combat = s.combat
    camera = combat.camera

    def look(x, y, yaw, pitch=0):
        place(x, y, yaw)
        s.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))
        yield from settle(.5)

    def hold(button, down=True):
        yield from key(button, down)
        yield from settle(.35)

    def count(item):
        return s.run._inventory.carried.quantity(item)

    if "-LDQuick" not in u.SystemLibrary.get_command_line():
        for name, x, y, yaw, pitch in VIEWS:
            yield from look(x, y, yaw, pitch)
            if name in ("GALLERY", "REVERSE"):
                yield from settle(3.)
            yield from photo(name)

    # Take the rifle and water from one actual lower-office case.
    case = SURVEY_CASES[1]
    _, _, x, y = next(p for p in s.offices[1] if p[1] == case)
    s.level(1)
    s.place_depth(x, y-1, 1)
    s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-50))
    yield from settle(.55)
    yield from hold("E")
    check(not s.run.office_searched(case), "E does not search")
    yield from hold("E", False)
    yield from press("F")
    check(s.run.office_searched(case) and count(WATER), "F retrieves water and rifle")
    s.level(0)
    yield from look(20, -124.23, 0)
    yield from press("One")
    yield from press("L")
    while combat.weapon.reloading:
        yield
    check(combat.visible and combat.weapon.loaded, "field rifle ready")
    for button, sign, y in (("E", 1, -124.23), ("Q", -1, -121.77)):
        yield from look(20, y, 0)
        feet = s.pawn.get_actor_location()
        _, eye, edge = combat.sightline()
        check((edge-eye).length() < 150, f"{button}: neutral sight blocked {eye} -> {edge}")
        if button == "E":
            yield from photo("COVER")
        yield from hold(button)
        _, leaned, end = combat.sightline()
        roll = camera.get_camera_rotation().roll
        check(35 < (leaned.y-eye.y)*sign < 44 and abs(roll) > 9,
              f"{button}: eye {eye} -> {leaned}, roll {roll:.1f}")
        check((end-leaned).length() > 300, f"{button}: clear sight to {end}")
        check((feet-s.pawn.get_actor_location()).length() < 1, "stationary capsule")
        yield from photo("RIGHT" if sign > 0 else "LEFT")
        yield from hold("RightMouseButton")
        before = combat.weapon.loaded
        yield from press("LeftMouseButton")
        check(combat.aim > .95 and combat.weapon.loaded == before-1, "leaned ADS shot")
        yield from hold("RightMouseButton", False)
        yield from hold(button, False)
        check((camera.get_camera_location()-eye).length() < 1, "neutral on release")

    yield from look(20.54, -124.7, -90)
    yield from hold("E")
    check(0 < s.lean.amount < .7, f"wall clamps lens to {s.lean.amount:.2f}")
    yield from hold("Q")
    check(not s.lean.amount, "opposing lean keys cancel")
    yield from hold("Q", False)
    yield from look(20.54, -125, 0)
    before = combat.weapon.loaded
    yield from press("LeftMouseButton")
    check(combat.weapon.loaded == before and "obstructed" in s.message, "blocked muzzle preserves ammo")
    yield from hold("E", False)

    yield from look(0, -123, 90)
    yield from hold("Q")
    yield from hold("LeftShift")
    check(not s.lean.amount, "sprint cancels lean")
    yield from hold("LeftShift", False)
    check(s.lean.amount < -.9, "unobstructed lean after sprint")
    s.run.office_tick(30, 1)
    initial, sanity = count(WATER), s.run.sanity
    yield from press("I")
    check(not s.lean.amount, "opening the pack cancels lean")
    yield from hold("Q", False)
    grid = s.terminal.layout

    def water_cell():
        return next(i for i, row in enumerate(grid.cells) if row and row.key == WATER)

    # Drive the PIE mouse buttons; substitute only the offscreen cursor position.
    x, y = s.hud._position(water_cell())
    cursor = (x+12, y+12)
    s.hud._mouse = lambda: cursor
    try:
        yield from hold("LeftMouseButton")
        check(grid.held is not None, "water picked up from grid")
        cursor = (-511, -134)
        yield from settle()
        yield from hold("LeftMouseButton", False)
    finally:
        del s.hud._mouse
    check(count(WATER) == initial-1 and count(EMPTY_BOTTLE) == 1 and s.run.sanity > sanity,
          "portrait drop drinks once")
    check(ExpeditionRun(s.run._path)._inventory.carried.quantity(EMPTY_BOTTLE) == 1,
          "empty bottle survives reload")
    yield from press("I")
    audio = "-AudioMixer" in u.SystemLibrary.get_command_line()
    if audio:
        # Force a silent voice to stop, rather than relying on mixer timing.
        combat.sound.hum.stop()
        yield from settle()
        u.SystemLibrary.collect_garbage()
    yield from look(-2.1, -70.3, -169, -28)
    if audio:
        check(combat.sound.hum.is_playing(), "station hum resumes on return")
        combat.sound.office.stop()
    yield from photo("COOLER")
    yield from press("F")
    check(count(WATER) == initial and not count(EMPTY_BOTTLE), "station refill: " + s.message)
    yield from look(0, -123, 90)
    if audio:
        check(combat.sound.office.is_playing(), "office hum resumes after refill")
    s.run.office_tick(30, 1)
    yield from press("I")
    x, y = s.hud._position(water_cell())
    s.hud._mouse = lambda: (x+12, y+12)
    try:
        yield from press("RightMouseButton")
        check("Drink" in s.terminal.context_actions, "water context action")
        for _ in range(s.terminal.context_actions.index("Drink")):
            yield from press("Down")
        yield from photo("DRINK")
        menu = s.hud
        selected = s.terminal.context_index
        menu._mouse = lambda: (menu.MENU_X+16, menu.MENU_Y+selected*menu.MENU_STEP+8)
        check(menu.pack_action_hit() == selected, "Drink click target")
        yield from press("LeftMouseButton")
    finally:
        del s.hud._mouse
    check(count(WATER) == initial-1 and count(EMPTY_BOTTLE) == 1, "Drink after refill")
    yield from press("I")
    u.log("LD: LEAN DRILL PASSED")
