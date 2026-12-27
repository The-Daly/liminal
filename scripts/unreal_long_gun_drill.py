"""Rendered PIE input checks. Fixtures reposition the tester, never grant loot."""
import math
from pathlib import Path
from tempfile import mkdtemp

import unreal as u

import expedition_range as annex
import expedition_scene as scene
from expedition_run import ARMED_CASES, RIFLE_AMMO, SHELLS, ExpeditionRun
from expedition_viewmodel import WEAPON_KEYS


def exercise(s, command, place, check):
    root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    review = Path(mkdtemp(prefix="GunReview-", dir=root))
    u.log("LD: GUN REVIEW " + str(review))

    def settle(seconds=.3):
        end = s.time + seconds
        while s.time < end:
            yield

    def press(key):
        # Separate consecutive presses beyond the editor's double-click window.
        command(f"Input.+key {key} 1")
        for _ in range(20):
            yield
            if key in s.held:
                break
        else:
            raise AssertionError(f"Input not received: {key}, held={s.held}, message={s.message}")
        command(f"Input.-key {key}")
        yield from settle(.26)
        assert key not in s.held, key

    def photo(name):
        yield from settle(.45)
        shots = root / "Screenshots" / "WindowsEditor"
        before = set(shots.glob("ScreenShot*.png"))
        command("Shot ShowUI")
        for _ in range(150):
            yield
            latest = set(shots.glob("ScreenShot*.png")) - before
            if not latest:
                continue
            assert len(latest) == 1
            try:
                data = latest.pop().read_bytes()
            except PermissionError:
                continue
            if data.endswith(b"IEND\xaeB`\x82"):
                (review / (name+".png")).write_bytes(data)
                u.log("LD: GUN CAPTURE " + name)
                return
        raise TimeoutError("Missing " + name)

    command("r.ScreenPercentage 100")
    # During PIE startup a single Slate tick can span the whole warmup time.
    for _ in range(45):
        yield
    if "-AudioMixer" in u.SystemLibrary.get_command_line():
        check(s.combat.sound.office and s.combat.sound.office.is_playing(), "audio mixer playing hum")
    count = lambda key: s.run._inventory.carried.quantity(key)
    rifle, pipe, short, _ = WEAPON_KEYS.values()
    # Visit tagged, physically placed cases in the three lower offices.
    for depth, weapon in enumerate((rifle, pipe, short), 1):
        key = next(k for (d,k), bundle in ARMED_CASES.items() if d == depth and weapon in bundle)
        _,_,x,y = next(item for item in s.offices[depth] if item[1] == key)
        s.level(depth)
        s.place_depth(x,y-1,depth)
        s.pc.set_control_rotation(u.Rotator(yaw=90,pitch=-45))
        yield from settle()
        yield from press("E")
        check(count(weapon) == 1 and s.run.office_searched(key), "picked up " + key)
        yield from press("E")
        check(count(weapon) == 1, "cannot duplicate " + key)
    _,_,x,y = next(item for item in s.offices[3] if item[0] == "gate")
    s.place_depth(x+1,y,3)
    s.pc.set_control_rotation(u.Rotator(yaw=180))
    yield from press("E")
    check(s.run.active and count(RIFLE_AMMO)==6 and count(SHELLS)==7, "entered Service Halls with case ammo")
    c = s.combat
    gun = c.field
    view = c.long_view
    x,y = annex.FIRING_LINE
    place(x,y,0)
    yield from settle()
    yield from press("I")
    panel = s.terminal
    grid = panel.layout
    def choose(action):
        grid.select(next(i for i, row in enumerate(grid.cells) if row and row.key==rifle))
        yield from press("Enter")
        assert action in panel.context_actions, panel.context_actions
        for _ in range(panel.context_actions.index(action)):
            yield from press("Down")
        yield from press("Enter")
        assert not panel.context_actions

    yield from choose("Equip")
    yield from choose("Cycle optic")
    yield from choose("Mount light")
    check(gun.item_id == rifle and gun.light and gun.optic == "Reflex", "equipped and fitted rifle via pack")
    yield from photo("FITTINGS")
    yield from press("I")
    yield from press("G")
    check(s.field.mounted and s.field.lens.get_editor_property("intensity")>4300, "powered weapon light")
    yield from press("G")
    yield from press("LeftMouseButton")
    check(count(RIFLE_AMMO)==6 and not any(c.down), "empty rifle cannot fire")
    for key, mesh, ammo, loaded in (("One","DisplayCarbine",RIFLE_AMMO,6),
                                     ("Two","PipeShotgun",SHELLS,1),
                                     ("Three","SawedOff",SHELLS,2)):
        while any(c.down):
            yield
        if key != "One":
            yield from press(key)
        check(gun.item_id == WEAPON_KEYS[key] and mesh in view.active, mesh + " equipped")
        check(all(part.get_editor_property("hidden") for part in c.gun), "no sidearm overlap")
        before = count(ammo)
        yield from press("L")
        check(gun.reloading, "timed load " + mesh)
        if key == "One":
            yield from photo("RELOAD")
        while gun.reloading:
            yield
        check(gun.loaded == loaded and count(ammo)==before, "loaded from pack " + mesh)
        yield from photo(mesh.upper())
        if key != "One":
            yield from press("K")
            check(gun.optic == ("Reflex" if key=="Two" else "None"), mesh+" attachment compatibility")
            yield from press("F")
            check("FieldLight" in view.active, mesh+" fitted light visible")
        command("Input.+key RightMouseButton 1")
        yield from settle(.6)
        check(c.aim==1 and c.trace() in c.plates[1], mesh+" centred and aiming")
        if key=="One":
            yield from photo("REFLEX")
            prev = c.camera.get_fov_angle()
            yield from press("K")
            check("Scope" in view.active and "Reflex" not in view.active and
                  c.camera.get_fov_angle() < prev, "exclusive scope narrows live FOV")
        yield from photo(mesh.upper()+"_ADS")
        yield from press("LeftMouseButton")
        check(c.down[1]>0 and gun.loaded==loaded-1 and count(ammo)==before-1,
              mesh+" hit and spent exactly one round")
        command("Input.-key RightMouseButton")
        yield from settle(.4)
        check(c.aim==0, mesh+" left ADS")
    yield from press("One")
    check(gun.loaded==0 and gun.reserve==5 and gun.optic=="Scope" and gun.light, "saved fittings, not free ammo")
    yield from press("L")
    yield from press("Two")
    yield from settle(1.)
    check(not gun.reloading and not gun.loaded and gun.reserve==5, "switch cancelled load, shells conserved")
    yield from press("L")
    while gun.reloading:
        yield
    place(x-2,y-1.46,math.degrees(math.atan2(1.46,25)))
    yield from settle()
    yield from press("LeftMouseButton")
    check(not any(c.down) and count(SHELLS)==4, "lane divider blocked shotgun spread")
    yield from press("One")
    yield from press("L")
    while gun.reloading:
        yield
    yield from press("I")
    yield from press("LeftMouseButton")
    check(not view.active and gun.loaded==5 and count(RIFLE_AMMO)==5, "pack hides rifle and blocks shooting")
    yield from press("I")
    place(*annex.BENCH,90)
    yield from press("E")
    check(c.loan and not view.active, "practice pistol replaced rifle")
    yield from press("One")
    check(not c.loan and c.weapon is gun and gun.loaded==5, "loan returned, field magazine unchanged")
    fx,fy = scene.ZONES[scene.FLICKER]
    place(fx-8,fy,0)
    yield from settle(.2)
    check(c.trace() in s.parts, "Flicker Stalker visible outside the range")
    yield from press("LeftMouseButton")
    check(s.hunter.staggered and gun.loaded==4 and count(RIFLE_AMMO)==4,
          "live rifle shot interrupted pursuit and consumed one round")
    x,y = scene.ZONES[scene.STABLE]
    place(x+scene.EXIT_OFFSET,y+6,90)
    yield from press("E")
    saved = ExpeditionRun(s.run._path)._inventory.carried
    check(not s.run.active and not view.active and saved.quantity(RIFLE_AMMO)==4
          and saved.quantity(SHELLS)==4 and all(saved.quantity(k)==1 for k in (rifle,pipe,short)),
          "extracted guns and exact unspent ammo survive reload")
    u.log("LD: LONG GUN DRILL PASSED")
