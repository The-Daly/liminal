"""Rendered Level 0 searches, collision, save round-trip and operator review."""
import unreal as u

from expedition_run import ExpeditionRun, RIFLE_AMMO, WATER
from expedition_scene import EYE, PRESETS
from field_attachments import LIGHT, REFLEX
from office_traces import IMPRINT, TRACES, TRUNK
from operator_appearance import STYLES
from operator_roster import ROSTER
from threshold import DEPTH
from unreal_play_review import controls, warmup


def exercise(s, command, place, check):
    settle, input_state, press, photo = controls(s, command, "TRACE")
    yield from warmup(s, command, check)

    def view(x, y, layer, yaw, pitch):
        s.level(layer)
        s.move.stop_movement_immediately()
        s.place_depth(x, y, layer)
        s.pc.set_control_rotation(u.Rotator(yaw=yaw, pitch=pitch))
        yield from settle(.6)

    def verify_model(actor, name):
        mesh = actor.get_component_by_class(u.StaticMeshComponent)
        assert mesh.get_editor_property("static_mesh").get_name() == "SM_LD_" + name
        assert mesh.get_num_materials() and all(mesh.get_materials()), name

    def visible(actor):
        return not actor.get_editor_property("hidden")

    def sweep(site):
        target = u.Vector(site.x*100, site.wall_y*100, (EYE-site.layer*DEPTH)*100)
        s.pawn.set_actor_location(target, True, True)
        gap = target.y - s.pawn.get_actor_location().y
        # A wall alone stops the camera ~35 cm away. The prop must stop it sooner.
        check(site.depth*100 + 25 < gap < site.depth*100 + 46, f"solid {site.label} gap {gap:.1f} cm")

    x, y = IMPRINT
    yield from view(x-.72, y-1.65, 0, 61, -47)
    verify_model(s.traces.imprint, "Imprint")
    check(visible(s.traces.imprint) and not s.traces.imprint.get_actor_enable_collision()
          and not s.hud.context._last[0], "surface trace has no prompt or collision")
    yield from photo("IMPRINT")
    yield from press("E")
    check(not s.run.pack and not s.run._office_opened, "no search or reward at dry carpet")
    for key, site in TRACES.items():
        if key == TRUNK:
            continue  # Separate trunk approach, claim and persistence checks below.
        tag = "LD_Supply_" + key
        stock, remnant = s.actors[tag], s.traces.remnants[key]
        verify_model(stock, site.stocked)
        verify_model(remnant, site.remnant)
        check(visible(stock) and visible(remnant) == (site.remnant == "Spill"), "initial pose " + key)
        x, y = site.target
        yield from view(x, site.wall_y + 1, site.layer, -90, -40)
        yield from press("E")
        check(not s.hud.context._last[0] and not s.run.office_searched(key), "no search through wall " + key)
        locker = site.layer == 3
        if locker:
            for actor in (stock, remnant):
                materials = {m.get_name() for m in actor.get_component_by_class(u.StaticMeshComponent).get_materials()}
                check({"M_Halls_wallpaper", "M_Station_skirting"} <= materials and not
                      {"M_Field_ov_cast", "M_Field_ov_break"} & materials, "wall enfolds both locker poses")
            yield from view(x-.8, y-2.45, site.layer, 72, -24)
            yield from photo("RUG")
            yield from view(x-.92, y-2.65, site.layer, 72, -6)
            yield from photo("OVERLAP_WIDE")
        yield from view(x-.55, y-1.85 if locker else y-.68, site.layer, 74 if locker else 60,
                        -13 if locker else -56)
        check(s.hud.context._last == ("E) Search", site.label), "focused prompt " + key)
        yield from photo(site.stocked.upper())
        if site.layer == 1:
            from unreal_search_options import SearchOptions
            cue = s.hud.context
            yield from photo("SEARCH_TAG")
            cue.show()
            s.hud.context = SearchOptions(s.hud)
            for style in ("FOCUS", "STRIP"):
                s.hud.context.select(style)
                yield from photo("SEARCH_" + style)
                check(s.hud.context._last[0] == "E) Search", "search preview " + style)
            s.hud.context.show()
            s.hud.context = cue
            pack = s.run._inventory.carried
            original = pack.max_slots
            pack.max_slots = 0
            yield from press("E")
            pack.max_slots = original
            check("full" in s.message and visible(stock) and not s.run.office_searched(key),
                  "full pack leaves spill untouched")
        sweep(site)
        yield from view(x, y-1, site.layer, 90, -20 if locker else -46)
        yield from press("E")
        check(s.run.office_searched(key) and not visible(stock) and visible(remnant)
              and not s.hud.context._last[0], "empty pose " + key)
        saved = ExpeditionRun(s.run._path)
        check(saved.office_searched(key) and saved.pack == s.run.pack, "saved claim and loot " + key)
        yield from press("E")
        check("already" in s.message and saved.pack == s.run.pack, "no duplicate search " + key)
        if locker:
            yield from photo("OVERLAP_OPEN")
        sweep(site)
    count = s.run._inventory.carried.quantity
    check(count(WATER) == 3 and count("weapon_survey_rifle") == 1 and count(RIFLE_AMMO) == 6
          and count(LIGHT) == 1 and count(REFLEX) == 1, "original site rewards")
    s.field.reset()
    check(all(not visible(s.actors["LD_Supply_" + k]) and visible(s.traces.remnants[k])
              for k in TRACES if k != TRUNK), "field refresh retains empty poses")

    yield from view(0, -123, 0, 90, -86)
    yield from input_state("W", True)
    yield from photo("STRIDE")
    check(s.body.visible and s.body.forward > .15, "walking lower body")
    yield from input_state("W", False)
    yield from view(0, -123, 0, 90, 0)
    yield from press("O")
    for role in PRESETS:
        check(s.operator.active and PRESETS[s.operator.index] == role, "fitting " + role)
        yield from photo(role.upper() + "_FACE")
        yield from press("Q")
        yield from photo(role.upper() + "_KIT")
        yield from press("Q")
        yield from press("Right")
    yield from press("O")
    check(not s.operator.active and s.run.persona is None, "cancel returns without replacing appearance")
    yield from press("O")
    panel = s.operator.panel
    check(len(panel.cards) == 25, "25 image widgets")
    for i, person in enumerate(ROSTER):
        s.operator.preview(s, i)
        yield
        mesh = s.operator.models[s.operator.index].get_component_by_class(u.SkeletalMeshComponent)
        hair = s.actors[f"LD_Fit_Hair{person.role}{1+STYLES.index(person.look.style)}"]
        check(PRESETS[s.operator.index] == person.role and visible(hair)
              and set(person.morphs) <= set(map(str, mesh.get_skeletal_mesh_asset().get_all_morph_target_names()))
              and u.load_asset("/Game/Expedition/Roster/T_LD_Card_" + person.key) is not None
              and sum(map(visible, s.operator.models)) == 1, "fitted " + person.name)
    s.operator.preview(s, 5)
    yield from press("E")
    check(not s.operator.active and ExpeditionRun(s.run._path).persona == ROSTER[5].key
          and not s.run.active, "confirmed character; E did not deploy")
    yield from press("I")
    check(s.portrait.open and PRESETS[s.operator.index] == ROSTER[5].role
          and s.hud.operator_portrait and visible(s.operator.models[s.operator.index]),
          "selected model in backpack")
    yield from press("I")
    check(not s.portrait.open and not s.pc.show_mouse_cursor, "returned to Level 0")
    from unreal_ingress_drill import exercise as ingress
    yield from ingress(s, check, view, verify_model, visible, press, photo, settle)
    u.log("LD: TRACE DRILL PASSED")
