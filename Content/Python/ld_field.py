"""Service Halls PIE adapter: optional encounters and visible supply claims."""
import math
from dataclasses import dataclass

import unreal as u

from field_sites import DENS, marker
from expedition_run import OFFICE_CASES
from hall_encounters import Encounter
from ld_expedition_combat import hittable


# Existing sound cues, pitched separately from the Flicker Stalker's alarm.
TELLS = {
    "Hound": ("bang", .63), "Clump": ("step", .69), "Duller": ("step", .45),
    "Smiler": ("flicker", .59), "Weaver": ("reload", .55), "Mimic": ("bang", 1.34),
}

# Breath rate (rad/s), phase offset, fractional height change, stride length (metres).
_RHYTHM = {
    "Hound": (3.6, .4, .013, 1.44), "Clump": (2.7, 1.7, .016, 1.05),
    "Duller": (1.4, 3.1, .004, 1.85), "Smiler": (1.8, 4.4, .009, 0.),
    "Weaver": (1.5, 2.2, .009, 0.), "Mimic": (2.1, 5.3, .005, 1.36),
}


@dataclass
class _Motion:
    """Presentation only. Never feed the eased facing back into gaze or damage."""
    x: float = 0.
    y: float = 0.
    yaw: float = 0.
    stride: float = 0.
    moving: float = 0.
    tension: float = 0.
    active: bool = False

    def advance(self, creature, dt, stride_length):
        target = {"windup": 1., "stagger": -.75}.get(creature.phase, 0.)
        self.active = dt is not None
        if dt is None:
            self.yaw, self.tension = creature.yaw, target
            self.moving = self.stride = 0.
        elif dt > 0:
            delta = (creature.yaw - self.yaw + 180.) % 360. - 180.
            # Turn at up to 360 degrees/s, then ease out. A frame may span both.
            rate, decay = 360., 11.
            cruise = min(dt, max(0., abs(delta) / rate - 1. / decay))
            remaining = (abs(delta) - rate * cruise) * math.exp(-decay * (dt - cruise))
            self.yaw += math.copysign(abs(delta) - remaining, delta)
            if stride_length:
                distance = math.hypot(creature.x - self.x, creature.y - self.y)
                self.stride = (self.stride + math.tau * distance / stride_length) % math.tau
                speed = min(1., distance / (2. * dt))
                self.moving += (speed - self.moving) * (1. - math.exp(-12. * dt))
            self.tension += (target - self.tension) * (1. - math.exp(-7. * dt))
        self.x, self.y = creature.x, creature.y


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
        self.mounted = False
        self.lens.set_intensity(0.)
        self.noise_until = 0.
        self.warning = ""
        self.encounters = {k: Encounter(k) for k in DENS}
        self._motion = {k: _Motion() for k in DENS}
        for creature in self.encounters.values():
            self.pose(creature)
        run = self.s.run
        self.s.traces.arrange(self.s, run.cycle)
        for p in self.s.places:
            if p.action == "loot":
                self.s.actors[marker("Tag", p.key)].set_actor_hidden_in_game(run.searched(p.key))
            elif p.action == "resupply":
                self.s.actors[marker("Ration", p.key)].set_actor_hidden_in_game(run.resupplied(p.key))
        for layer in self.s.offices:
            for action, key, _, _ in self.s.offices[layer]:
                if action == "case":
                    self.office(key, stocked=(layer, key) in OFFICE_CASES)

    def office(self, key, *, stocked=True):
        used = not stocked or self.s.run.office_searched(key)
        self.s.actors["LD_Supply_" + key].set_actor_hidden_in_game(used)
        solid = not used or key in self.s.traces.remnants
        self.s.actors["LD_Supply_" + key + "_Footprint"].set_actor_enable_collision(solid)
        self.s.traces.refresh(key, used)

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

    def pose(self, creature, dt=None):
        kind = creature.kind
        den = DENS[kind]
        x, y = den.xy
        x, y = (x + creature.x) * 100, (y + creature.y) * 100
        rate, offset, depth, stride_length = _RHYTHM[kind]
        motion = self._motion[kind]
        motion.advance(creature, dt, stride_length)
        phase = rate * self.s.time + offset
        breath = math.sin(phase) if dt is not None else 0.
        scale = 1. + depth * breath
        core_z = den.core[0]
        if kind == "Weaver":
            # The ceiling pads are at local Z=0. Stretch about them, keeping the
            # original 48 cm warning drop at the core, not at the mesh pivot.
            reach = creature.z - core_z
            drop = max(0., motion.tension)
            scale += drop * (.48 / reach - depth * breath)
            core_z = creature.z - reach * scale
            pitch = roll = 0.
        else:
            # Compress through the floor pivot instead of lifting the entire mesh.
            step = motion.moving * math.sin(motion.stride)
            scale -= .014 * step * step + .012 * motion.tension
            pitch = -.22 * breath - .48 * motion.moving - 1.8 * motion.tension
            roll = .15 * breath * math.cos(.5 * phase) + .48 * step
        body = self.bodies[kind]
        body.set_actor_scale3d(u.Vector(1., 1., scale))
        body.set_actor_location_and_rotation(
            u.Vector(x, y, creature.z * 100), u.Rotator(yaw=motion.yaw, pitch=pitch, roll=roll),
            False, True)
        # No cosmetic lean, stride or turn lag on the trace-only hit box.
        self.cores[kind].set_actor_location_and_rotation(
            u.Vector(x, y, core_z * 100), u.Rotator(yaw=creature.yaw), False, True)

    def update_torch(self, pressed):
        s = self.s
        mounted = s.combat.visible and "FieldLight" in s.combat.long_view.active
        if not s.run.active and not (s.run.in_office and mounted):
            if self.light_on or self.mounted:
                self.lens.set_intensity(0.)
                self.light_on = self.mounted = False
            return
        if "G" in pressed:
            self.light_on = not self.light_on
        if mounted != self.mounted or "G" in pressed:
            self.mounted = mounted
            # Keep one beam and one detection state, even when switching guns.
            self.lens.set_intensity((6900. if mounted else 4300.) if self.light_on else 0.)
        camera = s.combat.camera
        if self.light_on:
            origin = camera.get_camera_location()
            rotation = camera.get_camera_rotation()
            if mounted:
                lens, rotation = s.combat.long_view.light_pose()
                # The view model has no collision. Don't put the emitter through a wall.
                if not u.SystemLibrary.line_trace_single(
                        s.world, origin, lens, u.TraceTypeQuery.TRACE_TYPE_QUERY1,
                        False, [s.pawn], u.DrawDebugTrace.NONE, True):
                    origin = lens
            self.torch.set_actor_location_and_rotation(origin, rotation, False, True)

    def tick(self, dt, x, y, pressed):
        s = self.s
        self.update_torch(pressed)
        self.warning = ""
        noisy = s.time < self.noise_until or s.pawn.get_velocity().length() > 145.
        yaw = s.pc.get_control_rotation().yaw
        for kind, creature in self.encounters.items():
            a, b = DENS[kind].xy
            px, py = x - a, y - b
            # Avoid six actor updates each frame while walking the main circuit.
            distant = max(abs(px), abs(py)) > 12
            if distant and creature.phase == "idle" and not (
                    creature.x or creature.y or creature.yaw):
                if self._motion[kind].active:
                    self.pose(creature)
                continue
            before = creature.phase
            contact = creature.tick(dt, px, py, yaw, self.light_on, noisy)
            self.pose(creature, dt)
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
