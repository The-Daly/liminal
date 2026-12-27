"""PIE driver for the fault bank on permanent Level 0 RectLights."""
from array import array
from bisect import bisect_left, bisect_right
from math import acos, tau

import unreal as u

from threshold_fluorescence import fault_bank, fault_gain, fault_phases


PREFIX = "LD_Bank_Flicker_"
STANDALONE = "/Game/Expedition/Lighting/BP_Troffer_Flicker.BP_Troffer_Flicker_C"

# Invert the two clamped sine peaks in threshold_fluorescence.fault_bank.
# Only the edges fade; inside the inner radius bank B is fully out. Pad the
# search slightly for rounding at the clamps, never quantize actual output.
_PERIOD = 6.4
_PEAKS = (_PERIOD/4 - .69, _PERIOD/4)
_OUTER = acos(.982) * _PERIOD/tau + 1e-7
_INNER = acos(.982 + 1./94) * _PERIOD/tau - 1e-7


class Troffers:
    def __init__(self, session):
        self.world = session.world
        self.banks = []
        count = sum(1 for tag in session.actors if tag.startswith(PREFIX))
        if count:
            self._instances(session.actors, count)

        # The BP tags its component, not the actor. Only query the specific
        # generated class if loaded; don't load a BP or scan all world actors.
        fixture = u.find_object(None, STANDALONE)
        if fixture:
            for actor in u.GameplayStatics.get_all_actors_of_class(self.world, fixture):
                # A plain StaticMeshComponent has PerInstanceRandom == 0.
                self._add(actor, 0.)
        self._last = [1.] * len(self.banks)
        # Preserve ISM order for active() and diagnostics. Index only faults,
        # not the permanent bright/half/dead fixtures, by material phase.
        self._order = array("I", sorted(range(len(self.banks)), key=lambda i: self.banks[i][2]))
        self._phases = [self.banks[i][2] for i in self._order]
        self._time = None

    def _instances(self, actors, count):
        owner = actors["LD_Troffer_Flicker"]
        mesh = owner.get_component_by_class(u.InstancedStaticMeshComponent)
        if count != mesh.get_instance_count():
            raise RuntimeError("Flicker light numbers must match the Flicker ISM indices")
        seed = mesh.get_editor_property("instancing_random_seed")
        for i, phase in enumerate(fault_phases(seed, count)):
            actor = actors.get(f"{PREFIX}{i}")
            if actor is None:
                raise RuntimeError(f"Missing Flicker light for ISM index {i}")
            self._add(actor, phase)

    def _add(self, actor, phase):
        comp = actor.get_component_by_class(u.RectLightComponent)
        self.banks.append((comp, comp.get_editor_property("intensity"), phase))

    def _sample(self, now, start, end):
        # A window crossing phase zero visits the tail via negative indices,
        # then the head. No per-frame slicing or sets of active components.
        start, end = start % _PERIOD, end % _PERIOD
        first = bisect_left(self._phases, start)
        last = bisect_right(self._phases, end)
        if start > end:
            first -= len(self._order)
        previous_phase = None
        for j in range(first, last):
            i = self._order[j]
            comp, base, phase = self.banks[i]
            if phase != previous_phase:  # Standalone BPs all share phase zero.
                b = fault_bank(now, phase)
                previous_phase = phase
            if b != self._last[i]:
                comp.set_intensity(base * fault_gain(b))
                self._last[i] = b

    def tick(self):
        if not self.banks:
            return
        # Material Time follows game time, including pause and time dilation.
        now = u.GameplayStatics.get_time_seconds(self.world)
        before = self._time
        if now == before:
            return
        for peak in _PEAKS:
            if before is not None and 0 < now-before < 2*_INNER:
                # Sweep both fade edges across the elapsed frame. Include
                # banks that just finished a fade so the final value sticks.
                self._sample(now, peak-_OUTER-now, peak-_INNER-before)
                self._sample(now, peak+_INNER-now, peak+_OUTER-before)
            else:
                # First frame, hitch or rewind: only the two snapshots matter.
                if before is not None:
                    self._sample(now, peak-_OUTER-before, peak+_OUTER-before)
                self._sample(now, peak-_OUTER-now, peak+_OUTER-now)
        self._time = now

    def active(self):
        """Diagnostic snapshot of the permanent fault lights, not a tick dependency."""
        rows = []
        for i, (comp, base, phase) in enumerate(self.banks):
            p = comp.get_world_location()
            rows.append(dict(index=i, state="Flicker", phase=phase, bank_b=self._last[i],
                             base=base, intensity=comp.get_editor_property("intensity"),
                             position=(p.x/100, p.y/100, p.z/100)))
        return rows
