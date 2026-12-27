"""Rendered PIE input checks. Fixtures reposition the tester, never grant loot."""
import math
from time import monotonic
from pathlib import Path
from tempfile import mkdtemp

import unreal as u

import expedition_range as annex
import expedition_scene as scene
import threshold
from expedition_run import ARMED_CASES, OFFICE_CASES, PART_CASES, RIFLE_AMMO, SHELLS, TICKET, ExpeditionRun
from field_attachments import LIGHT, REFLEX, SCOPE
from expedition_viewmodel import WEAPON_KEYS


def exercise(s, command, place, check):
    root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_saved_dir()))
    review = Path(mkdtemp(prefix="GunReview-", dir=root))
    u.log("LD: GUN REVIEW " + str(review))

    def settle(seconds=.3):
        end = s.time + seconds
        while s.time < end:
            yield

    def input_state(key, down):
        # Slate can tick repeatedly before the next PIE input sample.
        command(f"Input.+key {key} 1" if down else f"Input.-key {key}")
        deadline = monotonic() + 4
        while (key in s.held) != down:
            if monotonic() >= deadline:
                raise AssertionError(f"Input timeout: {key}, down={down}, held={s.held}, depth={s.layer}")
            yield

    def press(key):
        yield from input_state(key, True)
        yield from input_state(key, False)
        # Keep successive clicks outside the editor's double-click window.
        yield from settle(.38)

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
    c = s.combat
    gun = c.field
    view = c.long_view

    def choose(item, action):
        panel = s.terminal
        grid = panel.layout
        grid.select(next(i for i, row in enumerate(grid.cells) if row and row.key == item))
        yield from press("Enter")
        assert action in panel.context_actions, (item, action, panel.context_actions)
        for _ in range(panel.context_actions.index(action)):
            yield from press("Down")
        yield from press("Enter")
        assert not panel.context_actions

    def search(depth, key):
        _, _, x, y = next(item for item in s.offices[depth] if item[1] == key)
        s.level(depth)
        s.place_depth(x, y-1, depth)
        s.pc.set_control_rotation(u.Rotator(yaw=90, pitch=-45))
        yield from settle(.55)
        yield from press("E")
        check(s.run.office_searched(key), "picked up " + key + ": " + s.message)

    for depth, expected in enumerate((2, 4, 7), 1):
        visible = set()
        for kind, key, _, _ in s.offices[depth]:
            if kind == "case":
                tag = "LD_Supply_" + key
                hidden = s.actors[tag].get_editor_property("hidden")
                assert s.actors[tag+"_Footprint"].get_actor_enable_collision() != hidden, tag
                if not hidden:
                    visible.add((depth, key))
        check(len(visible) == expected and visible <= OFFICE_CASES, f"depth {depth}: {expected} physical cases")

    for depth, weapon in enumerate((rifle, pipe, short), 1):
        key = next(k for (d,k), bundle in ARMED_CASES.items() if d == depth and weapon in bundle)
        yield from search(depth, key)
        yield from press("E")
        check(count(weapon) == 1, "cannot duplicate " + key)
        if depth == 1:
            for key in ("One", "K", "F"):
                yield from press(key)
            check(gun.item_id == rifle and not gun.light and gun.optic == "None", "no free fittings")

    for (depth, key), part in PART_CASES.items():
        yield from search(depth, key)
        check(count(part) == 1, "found " + part)
    for key in ("zero-3-0", "zero-3-2"):
        yield from search(3, key)
    check(count(TICKET) == 45, "trading budget from eight searches")

    yield from press("Two")
    yield from press("I")
    yield from choose(rifle, "Equip")
    yield from choose(REFLEX, "Mount")
    yield from choose(LIGHT, "Mount")
    yield from choose(LIGHT, "Remove")
    check(not gun.light and count(LIGHT) == 1, "unmounted light remains in inventory")
    yield from choose(LIGHT, "Mount")
    yield from photo("OFFICE_PARTS")
    yield from press("I")
    yield from press("G")
    check(s.field.mounted and s.field.lens.get_editor_property("intensity") > 4300, "Level 0 weapon light")
    yield from press("G")

    for depth, key, ammo in ((0,"One",RIFLE_AMMO), (1,"One",RIFLE_AMMO), (2,"Two",SHELLS), (3,"Three",SHELLS)):
        s.level(depth)
        s.place_depth(*threshold.START, depth)
        s.pc.set_control_rotation(u.Rotator(yaw=90))
        yield from settle()
        yield from press(key)
        check(gun.item_id == WEAPON_KEYS[key] and view.active, f"Level 0 depth {depth} equip")
        if key == "Two":
            yield from press("F")
            yield from press("K")
            check(not gun.light and gun.optic == "None", "no sharing reserved rifle parts")
        before = count(ammo)
        if not gun.loaded:
            yield from press("L")
            while gun.reloading:
                yield
        yield from input_state("RightMouseButton", True)
        yield from settle(.6)
        check(c.aim == 1 and gun.loaded > 0, f"Level 0 depth {depth} loaded ADS")
        if not depth:
            yield from photo("OFFICE_ADS")
        yield from press("LeftMouseButton")
        yield from input_state("RightMouseButton", False)
        yield from settle(.4)
        disk = ExpeditionRun(s.run._path)
        check(not s.run.active and count(ammo) == before-1 and disk._inventory.carried.quantity(ammo) == before-1,
              f"Level 0 depth {depth} saved one spent round")
        check(s.noise_until == 0 and not any(c.down), f"depth {depth} isolated from Service Halls")

    s.level(0)
    s.place_depth(-8, -72.3, 0)
    yield from settle()
    yield from press("One")
    yield from press("LeftMouseButton")
    check(not c.visible and not gun.controls and count(RIFLE_AMMO) == 4, "no combat at station")
    s.level(3)
    _,_,x,y = next(item for item in s.offices[3] if item[0] == "gate")
    s.place_depth(x+1,y,3)
    s.pc.set_control_rotation(u.Rotator(yaw=180))
    yield from settle()
    yield from press("E")
    check(s.run.active and count(RIFLE_AMMO)==4 and count(SHELLS)==5, "entered Service Halls with remaining ammo")
    gun = c.field  # Deploy creates a fresh controller for the expedition.
    trader = next(p for p in s.places if p.key == scene.TRADER)
    place(trader.x-1, trader.y, 0)
    yield from settle()
    yield from press("I")
    panel = s.terminal
    check(panel.mode == "trade", "Turnstile opened")
    for _ in panel.rows():
        if panel.rows()[panel.index].key == LIGHT:
            break
        yield from press("J")
    yield from press("E")
    check(count(LIGHT) == 2 and count(TICKET) == 5, "bought second light for 40 tickets")
    yield from press("I")

    x,y = annex.FIRING_LINE
    place(x,y,0)
    yield from settle()
    yield from press("I")
    yield from choose(rifle, "Equip")
    check(gun.item_id == rifle and gun.light and gun.optic == "Reflex", "equipped and fitted rifle via pack")
    yield from photo("FITTINGS")
    yield from press("I")
    yield from press("G")
    check(s.field.mounted and s.field.lens.get_editor_property("intensity")>4300, "powered weapon light")
    yield from press("G")
    yield from press("LeftMouseButton")
    check(count(RIFLE_AMMO)==4 and not any(c.down), "empty rifle cannot fire")
    for key, mesh, ammo, loaded in (("One","DisplayCarbine",RIFLE_AMMO,4),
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
        yield from input_state("RightMouseButton", True)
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
        yield from input_state("RightMouseButton", False)
        yield from settle(.4)
        check(c.aim==0, mesh+" left ADS")
        if key == "Two":
            yield from press("F")  # release the second light for the sawed-off
    yield from press("One")
    check(gun.loaded==0 and gun.reserve==3 and gun.optic=="Scope" and gun.light, "saved fittings, not free ammo")
    yield from press("L")
    yield from press("Two")
    yield from settle(1.)
    check(not gun.reloading and not gun.loaded and gun.reserve==3, "switch cancelled load, shells conserved")
    yield from press("L")
    while gun.reloading:
        yield
    place(x-2,y-1.46,math.degrees(math.atan2(1.46,25)))
    yield from settle()
    yield from press("LeftMouseButton")
    check(not any(c.down) and count(SHELLS)==2, "lane divider blocked shotgun spread")
    yield from press("One")
    yield from press("L")
    while gun.reloading:
        yield
    yield from press("I")
    yield from press("LeftMouseButton")
    check(not view.active and gun.loaded==3 and count(RIFLE_AMMO)==3, "pack hides rifle and blocks shooting")
    yield from press("I")
    place(*annex.BENCH,90)
    yield from press("E")
    check(c.loan and not view.active, "practice pistol replaced rifle")
    yield from press("One")
    check(not c.loan and c.weapon is gun and gun.loaded==3, "loan returned, field magazine unchanged")
    fx,fy = scene.ZONES[scene.FLICKER]
    place(fx-8,fy,0)
    yield from settle(.2)
    check(c.trace() in s.parts, "Flicker Stalker visible outside the range")
    yield from press("LeftMouseButton")
    check(s.hunter.staggered and gun.loaded==2 and count(RIFLE_AMMO)==2,
          "live rifle shot interrupted pursuit and consumed one round")
    x,y = scene.ZONES[scene.STABLE]
    place(x+scene.EXIT_OFFSET,y+6,90)
    yield from press("E")
    disk = ExpeditionRun(s.run._path)
    saved = disk._inventory.carried
    check(disk.fittings == {rifle: (SCOPE, LIGHT), pipe: (REFLEX,), short: (LIGHT,)}
          and saved.quantity(LIGHT) == 2, "extracted fittings and purchased light persisted")
    check(not s.run.active and not view.active and saved.quantity(RIFLE_AMMO)==2
          and saved.quantity(SHELLS)==2 and all(saved.quantity(k)==1 for k in (rifle,pipe,short)),
          "extracted guns and exact unspent ammo survive reload")
    u.log("LD: LONG GUN DRILL PASSED")
