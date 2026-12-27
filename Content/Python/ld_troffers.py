"""PIE driver for the fault bank on permanent Level 0 RectLights."""
import unreal as u

from threshold_fluorescence import fault_bank, fault_gain, fault_phases


PREFIX = "LD_Bank_Flicker_"
STANDALONE = "/Game/Expedition/Lighting/BP_Troffer_Flicker.BP_Troffer_Flicker_C"


class Troffers:
    def __init__(self, session):
        self.world = session.world
        lights = {int(tag[len(PREFIX):]): actor for tag, actor in session.actors.items()
                  if tag.startswith(PREFIX)}
        self.banks = []
        if lights:
            self._instances(session.actors["LD_Troffer_Flicker"], lights)

        # The BP tags its component, not the actor. Only query the specific
        # generated class if loaded; don't load a BP or scan all world actors.
        fixture = u.find_object(None, STANDALONE)
        if fixture:
            for actor in u.GameplayStatics.get_all_actors_of_class(self.world, fixture):
                # A plain StaticMeshComponent has PerInstanceRandom == 0.
                self._add(actor, 0.)
        self._last = [1.] * len(self.banks)

    def _instances(self, owner, lights):
        mesh = owner.get_component_by_class(u.InstancedStaticMeshComponent)
        count = mesh.get_instance_count()
        if lights.keys() != set(range(count)):
            raise RuntimeError("Flicker light numbers must match the Flicker ISM indices")
        seed = mesh.get_editor_property("instancing_random_seed")
        for i, phase in enumerate(fault_phases(seed, count)):
            self._add(lights[i], phase)

    def _add(self, actor, phase):
        comp = actor.get_component_by_class(u.RectLightComponent)
        self.banks.append((comp, comp.get_editor_property("intensity"), phase))

    def tick(self):
        if not self.banks:
            return
        # Material Time follows game time, including pause and time dilation.
        now = u.GameplayStatics.get_time_seconds(self.world)
        for i, (comp, base, phase) in enumerate(self.banks):
            b = fault_bank(now, phase)
            if b != self._last[i]:
                comp.set_intensity(base * fault_gain(b))
                self._last[i] = b

    def active(self):
        """Diagnostic snapshot of the permanent fault lights, not a tick dependency."""
        rows = []
        for i, (comp, base, phase) in enumerate(self.banks):
            p = comp.get_world_location()
            rows.append(dict(index=i, state="Flicker", phase=phase, bank_b=self._last[i],
                             base=base, intensity=comp.get_editor_property("intensity"),
                             position=(p.x/100, p.y/100, p.z/100)))
        return rows
