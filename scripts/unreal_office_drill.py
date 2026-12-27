"""Rendered -LDOfficePass extension of the disposable hub smoke run."""
import unreal as u

from expedition_scene import EYE
from threshold import EDGE
from unreal_play_review import controls


def exercise(s, command, place, check, sweep):
    settle, input_state, press, photo = controls(s, command, "OFFICE")
    for side in (-6, 6):
        check(abs(sweep(side, -82, side, EDGE-3).y - (EDGE-3)*100) < 1,
              f"side exit at {side} enters office")
        check(abs(sweep(side, EDGE-3, side, -82).y + 8200) < 1,
              f"side exit at {side} returns to concourse")
    place(-8, -73.4, -90)
    yield from settle()
    yield from press("Tab")
    check(s.terminal and s.terminal.mode == "pack", "Tab bypasses station storage")
    yield from press("Tab")
    check(not s.terminal, "Tab closes pack")
    place(0, -87, -90)
    yield from settle(1.)
    # Compare like-for-like PIE captures (the process also owns the editor).
    command("MemReport")
    yield from settle(.5)
    yield from input_state("SpaceBar", True)
    yield from settle(.22)
    check(s.pawn.get_actor_location().z > EYE*100+25, "Space raises pawn")
    yield from settle(.65)
    check(s.takeoff is None and abs(s.pawn.get_actor_location().z-EYE*100) < 1,
          "holding Space lands once on the original plane")
    yield from input_state("SpaceBar", False)

    for label, layer, x, y, yaw, pitch in (
            ("EXITS", 0, .2, -77.8, -90, 0),
            ("RAMP", 0, 54., -153., 0, -19),
            ("RETURN", 1, 67., -153., 180, 18),
            ("WELL", 1, 33., -118.5, 0, 84),
            ("RIM", 1, 24., -119., 0, 55),
            ("SMALL", 1, 18., -117., 15, 75),
            ("SECRETARY", 1, -.32, -117.35, 99, -7),
            ("DRAFTING", 2, -1.18, -116.9, 102, -9),
            ("TYPING", 3, -1.18, -116.9, 102, -9),
            ("RECEPTION", 1, 41.9, -145.8, -137, 0),
            ("GLAZING", 1, 42.4, -148.5, -156, 0),
            ("CONFERENCE", 2, -7., -167.6, 179, 0),
            ("SCREENS", 3, 44., -183.6, 178, 0)):
        s.level(layer)
        s.place_depth(x, y, layer)
        s.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))
        yield from settle(.45)
        check(s.layer == layer and not s.transit, "stable viewpoint: " + label)
        yield from photo(label, show_ui=False)
    yield from press("Tab")
    check(s.terminal and s.terminal.mode == "pack", "Tab opens backpack on lower layer")
    yield from press("Tab")
    s.level(0)
    s.place_depth(0., -72., 0)
    u.log("LD: OFFICE PASSED")
