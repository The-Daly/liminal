"""Service Halls PIE adapter: optional encounters and visible supply claims."""
import math

import unreal as u

from field_sites import DENS, marker
from hall_encounters import Encounter
from ld_expedition_combat import hittable


# Existing sound cues, pitched separately from the Flicker Stalker's alarm.
TELLS = {
    "Hound": ("bang", .63), "Clump": ("step", .69), "Duller": ("step", .45),
    "Smiler": ("flicker", .59), "Weaver": ("reload", .55), "Mimic": ("bang", 1.34),
}


class Field:
    def __init__(self, session):
        self.s = session
        self.torch = session.actors["LD_FieldTorch"]
        self.lens = self.torch.get_component_by_class(u.SpotLightComponent)
        self.bodies = {k: session.actors[marker("Den", k)] for k in DENS}
        self.cores = {k: session.actors[marker("Core", k)] for k in DENS}
        for core in self.cores.values():
            hittable(core)
        self.reset()

    def reset(self):
        self.light_on = False
        self.lens.set_intensity(0.)
        self.noise_until = 0.
        self.warning = ""
        self.encounters = {k: Encounter(k) for k in DENS}
        for creature in self.encounters.values():
            self.pose(creature)
        run = self.s.run
        for p in self.s.places:
            if p.action == "loot":
                self.s.actors[marker("Tag", p.key)].set_actor_hidden_in_game(run.searched(p.key))
            elif p.action == "resupply":
                self.s.actors[marker("Ration", p.key)].set_actor_hidden_in_game(run.resupplied(p.key))
        for fixtures in self.s.offices.values():
            for action, key, _, _ in fixtures:
                if action == "case":
                    self.office(key)

    def office(self, key):
        self.s.actors["LD_Supply_" + key].set_actor_hidden_in_game(self.s.run.office_searched(key))

    def search(self, p):
        run = self.s.run
        if p.action == "resupply":
            result = run.resupply(p.key)
            self.s.actors[marker("Ration", p.key)].set_actor_hidden_in_game(run.resupplied(p.key))
        else:
            result = run.loot(p.key)
            self.s.actors[marker("Tag", p.key)].set_actor_hidden_in_game(run.searched(p.key))
        return result

    def shot(self, actor):
        self.noise_until = self.s.time + 1.6
        for kind, core in self.cores.items():
            if core == actor:
                return self.encounters[kind].hit()
        return ""

    def pose(self, creature):
        kind = creature.kind
        den = DENS[kind]
        x, y = den.xy
        x += creature.x
        y += creature.y
        bob = 0.
        if kind == "Smiler":
            bob = .06 * math.sin(3 * self.s.time)
        elif kind == "Weaver" and creature.phase == "windup":
            bob = -.48
        elif creature.phase in ("chase", "rush", "scrape", "lunge", "stalk"):
            bob = abs(.05 * math.sin(13 * self.s.time))
        lean = -8. if creature.phase == "windup" else 6. if creature.phase == "stagger" else 0.
        rotation = u.Rotator(yaw=creature.yaw, pitch=lean if kind != "Weaver" else 0.)
        for actor, z in ((self.bodies[kind], creature.z), (self.cores[kind], den.core[0])):
            actor.set_actor_location_and_rotation(
                u.Vector(x * 100, y * 100, (z + bob) * 100), rotation, False, True)

    def tick(self, dt, x, y, pressed):
        s = self.s
        if "G" in pressed:
            self.light_on = not self.light_on
            self.lens.set_intensity(4300. if self.light_on else 0.)
        camera = s.combat.camera
        if self.light_on:
            self.torch.set_actor_location_and_rotation(
                camera.get_camera_location(), camera.get_camera_rotation(), False, True)

        self.warning = ""
        noisy = s.time < self.noise_until or s.pawn.get_velocity().length() > 145.
        yaw = s.pc.get_control_rotation().yaw
        for kind, creature in self.encounters.items():
            a, b = DENS[kind].xy
            px, py = x - a, y - b
            # Avoid six actor updates each frame while walking the main circuit.
            if max(abs(px), abs(py)) > 12 and creature.phase == "idle" and not (
                    creature.x or creature.y or creature.yaw):
                continue
            before = creature.phase
            contact = creature.tick(dt, px, py, yaw, self.light_on, noisy)
            self.pose(creature)
            if not creature.warning:
                continue
            self.warning = creature.warning
            if before == "idle" or (before != "windup" and creature.phase == "windup"):
                clip, pitch = TELLS[kind]
                s.combat.sound.play(clip, .55 if creature.phase == "windup" else .28, pitch)
            if contact:
                bearing = math.degrees(math.atan2(creature.y - py, creature.x - px))
                s.notify(s.run.encounter_strike(kind, bearing - yaw))
                return
