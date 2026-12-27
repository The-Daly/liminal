"""Local single-player PIE survey patrol, not replicated AI or network relevancy.

Party.tick and the live visibility proxies keep the gameplay cadence. Only
cosmetic work may depend on the local viewer; never use it to authorize hits.
"""

import math
import random

import unreal as u

from ld_expedition_combat import hittable
from party_model import Party, TEAMS


_EVENTS = ("discover", "heard", "warn")
_LABEL = {"meg":"M.E.G.","bntg":"B.N.T.G.","clippers":"Clippers"}
_LINES = (
    ("Look what I found. The carpet's dry here.", "Hey! Who's out there?",
     "Stop there. Show me your hands."),
    ("Three doors. Same room behind every one.", "Quiet. Those aren't our steps.",
     "Back off! Leave the bag."),
    ("The hum stops here. Mark this turn.", "Hello? Is someone down there?",
     "Last warning. Turn around."),
)
_REACH = 2.4
# Beyond the 125 m weapon trace (and the crew's normal 55 m draw distance).
_FULL_POSE_METRES = 130.
_FAR_INTERVAL = .1


def _move(actor, location, rotation):
    actor.set_actor_location_and_rotation(location, rotation, False, True)


class FieldParty:
    def __init__(self, session):
        self.s = session
        actors = session.actors
        self.bodies = {team: [actors[f"LD_Party_{team}_{i}"] for i in range(5)]
                       for team in TEAMS}
        self.cores = [actors[f"LD_SearchHit_{i}"] for i in range(5)]
        self.gear = {weapon: [actors[f"LD_{label}_{i}"] for i in range(5)]
                     for weapon, label in (("pistol", "Sidearm"), ("melee", "Pry"))}
        self._voices = {}
        self.party = None
        for pool in (*self.bodies.values(), *self.gear.values(), self.cores):
            for actor in pool:
                actor.set_actor_enable_collision(False)
                actor.set_actor_hidden_in_game(True)
        # The prebuilt single-node idles otherwise keep ticking while parked.
        for pool in self.bodies.values():
            for body in pool:
                body.get_component_by_class(u.SkeletalMeshComponent).set_component_tick_enabled(False)
        self.stop()

    def stop(self):
        if self.party:
            for i, mesh in enumerate(self._meshes):
                member = self.party.members[i]
                self.cores[i].set_actor_enable_collision(False)
                self.bodies[self.party.team][i].set_actor_hidden_in_game(True)
                self.gear[member.weapon][i].set_actor_hidden_in_game(True)
                mesh.set_component_tick_enabled(False)
        self._voices.clear()
        self._attenuation = None
        self.warning = ""
        self.party = None
        self._pending = None
        self._voice_wait = 0.
        self._meshes = []

    def start(self, force=None, *, seed=None):
        self.stop()
        if not self.s.run.active:
            return
        if seed is None:
            seed = (self.s.run.cycle << 32) | random.getrandbits(32)
        self.party = Party(seed, force=force)
        count = len(self.party.members)
        if not count:
            return
        self._attenuation = u.SoundAttenuation()
        self._kick = [0.] * count
        self._stride = [0.] * count
        self._pose_wait = [_FAR_INTERVAL*(i+1)/count for i in range(count)]
        for i, member in enumerate(self.party.members):
            body = self.bodies[self.party.team][i]
            mesh = body.get_component_by_class(u.SkeletalMeshComponent)
            mesh.set_component_tick_enabled(True)
            mesh.play(True)  # A previous deployment may have frozen this rig on death.
            self._meshes.append(mesh)
            self._pose(i, member, False)
            body.set_actor_hidden_in_game(False)
            self.gear[member.weapon][i].set_actor_hidden_in_game(False)
            hittable(self.cores[i])

    def _clear(self, i, member, height):
        # Other party members can screen the target. Ignore only its own box.
        hit = u.SystemLibrary.line_trace_single(
            self.s.world, self.s.combat.camera.get_camera_location(),
            u.Vector(member.x*100, member.y*100, height),
            u.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [self.s.pawn, self.cores[i]],
            u.DrawDebugTrace.NONE, True)
        return not hit

    def shot(self, actor) -> str:
        if not self.party or not self.s.run.active:
            return ""
        for i, member in enumerate(self.party.members):
            if actor == self.cores[i] and member.alive:
                result = self.party.hit(i, self.s.run.team)
                if not member.alive:
                    self.cores[i].set_actor_enable_collision(False)
                    self._meshes[i].stop()
                    self._kick[i] = 0.
                return result
        return ""

    def nearby(self, x, y) -> int | None:
        if not self.party or not self.s.run.active:
            return None
        candidates = sorted((math.hypot(m.x-x, m.y-y), i)
                            for i, m in enumerate(self.party.members)
                            if not m.alive and not m.looted)
        for distance, i in candidates:
            member = self.party.members[i]
            if distance <= _REACH and self.s.facing(member.x-x,member.y-y,True) and self._clear(i,member,26):
                return i
        return None

    def search(self, i) -> str:
        if not self.party or not self.s.run.active or i is None:
            return ""
        pos = self.s.pawn.get_actor_location()
        if self.nearby(pos.x/100, pos.y/100) != i:
            return "Move closer to an unsearched surveyor."
        return self.s.run.search_party(i, self.party.members[i])

    def _pose_due(self, i, member, dt, x, y):
        # The weapon is a separate actor. Don't throttle either visual if a
        # camera still sees one, or during a fall (including its last frame).
        self._pose_wait[i] -= dt
        if (self._pose_wait[i] > 1e-6 and member.alive
                and math.hypot(member.x-x, member.y-y) > _FULL_POSE_METRES
                and not self.bodies[self.party.team][i].was_recently_rendered(.25)
                and not self.gear[member.weapon][i].was_recently_rendered(.25)):
            return False
        self._pose_wait[i] = _FAR_INTERVAL
        return True

    def _pose(self, i, member, walking, visuals=True):
        # The crew rigs look down local -X; Party.yaw already accounts for it.
        yaw = member.yaw
        facing = u.Rotator(yaw=yaw)
        if member.alive:
            _move(self.cores[i], u.Vector(member.x*100, member.y*100, 85), facing)
        if not visuals:
            return
        back = u.MathLibrary.get_forward_vector(facing)
        left = u.MathLibrary.get_right_vector(facing)
        fall = member.fall**2 * (3 - 2*member.fall)
        step = math.sin(self._stride[i]) if walking else 0.
        kick = self._kick[i]
        base = u.Vector(member.x*100, member.y*100, 21*fall+1.8*step*step)
        pose = u.Rotator(yaw=yaw, pitch=89*fall+kick*3, roll=step*1.6)
        _move(self.bodies[self.party.team][i], base + back*(78*fall), pose)
        prop = self.gear[member.weapon][i]
        hand = self._meshes[i].get_socket_location("hand_r") - back*4 - u.Vector(0,0,6)
        if not member.alive:
            hand = hand*(1-fall) + (base - left*47 - u.Vector(0,0,18))*fall
        if member.weapon == "pistol":
            # ServicePistol uses the viewmodel camera origin, not the grip.
            rot = u.Rotator(yaw=yaw+180, pitch=(-48+kick*55)*(1-fall), roll=90*fall)
            scale = prop.get_actor_scale3d()
            hand -= u.MathLibrary.get_forward_vector(rot)*(36*scale.x)
            hand -= u.MathLibrary.get_right_vector(rot)*(14.3*scale.y)
            hand += u.MathLibrary.get_up_vector(rot)*(18*scale.z)
        else:
            rot = u.Rotator(yaw=yaw, pitch=(60+65*kick)*(1-fall), roll=90*fall)
        _move(prop, hand, rot)

    def _speak(self, i, event):
        team = TEAMS.index(self.party.team)
        line = _EVENTS.index(event)
        key = f"VO{team}_{line}"
        if key not in self._voices:
            self._voices[key] = u.load_asset("/Game/Expedition/Voices/" + key)
        m = self.party.members[i]
        if self._voices[key]:
            u.GameplayStatics.play_sound_at_location(
                self.s.world, self._voices[key], u.Vector(m.x*100, m.y*100, 155), u.Rotator(),
                attenuation_settings=self._attenuation)
        label = "Nearby voice" if event == "heard" else _LABEL[self.party.team]
        self.s.notify(label + " / " + _LINES[team][line])
        self._voice_wait = 3.6

    def _attack(self, i, event, x, y):
        m = self.party.members[i]
        self._kick[i] = 1.
        clip = "shot" if event == "fire" else "hit"
        u.GameplayStatics.play_sound_at_location(
            self.s.world, self.s.combat.sound.clips[clip],
            u.Vector(m.x*100, m.y*100, 110), u.Rotator(), attenuation_settings=self._attenuation)
        bearing = math.degrees(math.atan2(m.y-y, m.x-x)) - self.s.pc.get_control_rotation().yaw
        self.s.notify(self.s.run.encounter_strike(_LABEL[self.party.team]+" patrol", bearing))

    def tick(self, dt, x, y, noisy: bool):
        if not self.party:
            return
        if not self.s.run.active:
            self.stop()
            return
        members = self.party.members
        if not members or dt <= 0:
            return
        self._voice_wait = max(0., self._voice_wait-dt)
        before = [(m.x, m.y, m.fall) for m in members]
        visible = {i for i,m in enumerate(members)
                   if m.alive and math.hypot(m.x-x, m.y-y) <= 20 and self._clear(i,m,145)}
        events = self.party.tick(dt, x, y, self.s.run.team, noisy, visible)
        self.warning = ""
        if self.party.team != self.s.run.team and visible:
            threat = min((members[i] for i in visible),key=lambda m: math.hypot(m.x-x,m.y-y))
            cue = "Pistol contact" if threat.weapon=="pistol" else "Pry bar contact"
            self.warning = _LABEL[self.party.team]+"   /   "+cue+"   /   Break sight"
        for i, m in enumerate(members):
            px, py, fall = before[i]
            if fall == 1.:
                continue
            travel = math.hypot(m.x-px, m.y-py)
            self._stride[i] = (self._stride[i] + travel*math.tau/1.35) % math.tau
            self._kick[i] = max(0., self._kick[i]-dt*4)
            self._pose(i, m, travel > .001, visuals=self._pose_due(i, m, dt, x, y))
            if m.fall == 1.:
                self._meshes[i].set_component_tick_enabled(False)
        for i, event in events:
            if event in _EVENTS:
                if self._voice_wait == 0:
                    self._speak(i, event)
                elif event == "warn":
                    self._pending = i
            elif i in visible:
                self._pending = None
                self._attack(i, event, x, y)
                return
        if self._pending is not None and self._voice_wait == 0:
            i, self._pending = self._pending, None
            if i in visible and self.s.run.team != self.party.team:
                self._speak(i, "warn")
