"""Rendered -LDHubViews drill, one disposable PIE profile per launcher."""
import unreal as u

import ld_expedition as live
import expedition_scene as scene
from convergence_sites import RETURN
from expedition_run import ExpeditionRun, TICKET
from expedition_scene import EYE
from faction_hub import BAYS, STATION_START, board
from threshold import EDGE
from ld_inspect import readout
from starter_packs import ISSUE
from unreal_play_review import controls, warmup


def exercise(s, command, place, check):
    settle, _, press, photo = controls(s, command, "HUB")
    yield from warmup(s, command, check)
    team = live.DEFAULT_SAVE.stem
    faction = ISSUE[team].faction
    check(s.run.team == team and not s.run.active, "fresh profile " + team)
    models = {"SM_LD_" + bay.model for bay in BAYS.values()}
    found = []
    for actor in u.GameplayStatics.get_all_actors_of_class(s.world, u.StaticMeshActor):
        mesh = actor.get_component_by_class(u.StaticMeshComponent).get_editor_property("static_mesh")
        if mesh and mesh.get_name() in models:
            found.append(mesh.get_name())
    check(found == ["SM_LD_" + BAYS[team].model], "only matching bench: " + str(found))

    def sweep(x, y, end_x, end_y):
        place(x, y)
        target = u.Vector(end_x*100, end_y*100, EYE*100)
        s.pawn.set_actor_location(target, True, True)
        return s.pawn.get_actor_location()

    if "-ldstationstart" in u.SystemLibrary.get_command_line().lower().split():
        x, y, yaw = STATION_START
        start = s.pawn.get_actor_location()
        check(abs(start.x-x*100) < 1 and abs(start.y-y*100) < 1 and
              abs(s.pc.get_control_rotation().yaw-yaw) < .1, "station spawn facing desk")
        check(abs(sweep(x, y, x, EDGE-3).y - (EDGE-3)*100) < 1, "walkable into Level 0")
        yield from settle()
        check(s.run.in_office and s.hud.station_alpha == 0., "station overlay faded out")
        check(abs(sweep(x, EDGE-3, x, y).y - y*100) < 1, "walkable back to station")
        yield from settle()
        check(not s.run.in_office and s.hud.station_alpha == 1., "station overlay restored")

    for name, x, y, yaw, pitch in (
        ("DOOR", 0., -82., 90., 0.),
        ("OFFICES", 0., -72., -90., 0.),
        ("ENTRY", 0., -79., 62., 0.),
        ("AISLE", -.6, -75.2, 36., 2.),
        ("FRONT", -.5, -72., 0., 4.),
        ("DETAIL", 1.32, -72.47, 11., -4.),
    ):
        place(x, y, yaw)
        s.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))
        yield from settle(.7)
        yield from photo(team + "_" + name, show_ui=False)

    check(faction in readout(s, 0., -72.)[2], "correct zone reader")
    labels = {str(actor.get_component_by_class(u.TextRenderComponent).get_editor_property("text"))
              for actor in u.GameplayStatics.get_all_actors_of_class(s.world, u.TextRenderActor)}
    check({board(team).upper(), "KIT CONTROL", "01   /   SERVICE HALLS"} <= labels, "correct shared signs")
    check(abs(sweep(*RETURN, 0, -61).y + 6100) < 1, "clear office return to deployment aisle")
    check(abs(sweep(-8, -72, -15, -72).x + 1500) < 1, "clear west door to Quarters C")
    place(-2., scene.COOLER[1], 180)
    yield from settle()
    check(s.nearby(-2., scene.COOLER[1]).action == "refill", "cooler reachable")
    for y in (-76., -68.):
        place(5., y, 0)
        yield from settle()
        check(s.nearby(5., y).action == "talk" and not s.run.in_office and not s.run.active,
              f"non-combat crew contact at {y}")
    for y in (-74.85, -69.15):
        check(abs(sweep(0, y, 7, y).x - 700) < 1, f"clear end passage {y}")
    check(270 < sweep(0, -72, 6, -72).x < 323, "front counter collision")
    check(457 < sweep(7, -72, 0, -72).x < 510, "backing collision")
    place(5.55, -72, 180)
    yield from settle()
    check(not s.nearby(5.55, -72), "no dispatch through wall")
    place(1.7, -72, 0)
    yield from settle()
    check(s.nearby(1.7, -72).action == "dispatch", "counter focus")
    yield from photo(team + "_PROMPT")
    yield from press("F")
    check(s.anchor.open, "read dispatch")
    yield from press("F")
    check(not s.anchor.open, "close dispatch")
    place(-5, -66.6, 90)
    yield from settle()
    yield from press("F")
    check(s.anchor.open == (team != "meg"), "only M.E.G. receives the lamp project")
    if s.anchor.open:
        yield from press("M")
    place(-8, -73.4, -90)
    yield from settle()
    yield from press("I")
    check(s.terminal and s.terminal.mode == "locker" and faction.upper() in s.terminal.display()[0],
          "personal locker profile")
    yield from press("I")
    place(0, -61.4, 90)
    yield from settle()
    yield from press("F")
    check(s.run.active, "deploy after station interaction")
    place(-2, -3.5, 90)
    yield from settle()
    yield from press("F")
    check(s.run._inventory.carried.quantity(TICKET) >= 5, "receiving cache")
    x, y = scene.ZONES[scene.STABLE]
    place(x+scene.EXIT_OFFSET, y+6, 90)
    yield from settle()
    yield from press("F")
    check(not s.run.active, "stable extraction")
    yield from settle(1.)
    check(abs(s.pawn.get_actor_location().x+800) < 5, "returned to personal locker")
    before = s.run._inventory.personal.quantity(TICKET)
    yield from press("F")
    restored = ExpeditionRun(live.save_path)
    check(restored.team == team and restored._inventory.personal.quantity(TICKET) >= before+5,
          "deposited tickets survive profile reload")
    u.log("LD: HUB PASSED " + team)
