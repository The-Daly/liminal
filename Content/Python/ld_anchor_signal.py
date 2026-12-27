"""Local PIE lighting for the Convergence Anchor. World positions in metres."""
from math import cos, sin, tau

import unreal as u


LAMP_Z = 1.32  # Centre of Gauss's active Anchor lens, above the floor pivot.


def _point(world, x, y, z, rgb, reach_cm, radius_cm):
    # Spawn into the supplied play world, never the editor's persistent map.
    # The deferred spawn functions have no generated Python wrapper in UE 5.7.
    api = u.get_default_object(u.GameplayStatics)
    transform = u.Transform(location=[100*x, 100*y, 100*z])
    scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
    actor = api.call_method("BeginDeferredActorSpawnFromClass", (
        world, u.PointLight.static_class(), transform,
        u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None, scale))
    if not actor:
        raise RuntimeError("Could not spawn Anchor light in the play world")
    actor.set_actor_enable_collision(False)
    light = actor.get_component_by_class(u.PointLightComponent)
    light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_cast_shadows(False)
    light.set_intensity_units(u.LightUnits.CANDELAS)
    light.set_intensity(0.)
    light.set_visibility(False)
    light.set_light_color(u.LinearColor(*rgb, 1.))
    light.set_editor_properties(dict(attenuation_radius=reach_cm, source_radius=radius_cm,
                                     specular_scale=.12, indirect_lighting_intensity=0.))
    api.call_method("FinishSpawningActor", (actor, transform, scale))
    return light


class AnchorSignal:
    def __init__(self, world, x, y):
        # Neither radius reaches the ceiling or the next office layer.
        self.lamp = _point(world, x, y, LAMP_Z, (1., .34, .038), 127., 7.)
        self.spill = _point(world, x, y, .43, (.71, 1., .81), 142., 18.)
        self._last = (0., 0.)

    def remove(self):
        for light in (self.lamp, self.spill):
            light.get_owner().destroy_actor()

    def tick(self, time, state, stability, visible):
        if visible and state == "active":
            loss = 1. - min(100, max(0, stability)) / 100.
            pulse = .5 - .5*cos(tau*time/2.8)
            # Overlapping slow waves disturb the carpet, never the room lights.
            drift = .5 + .31*sin(2.1*time) + .19*sin(3.7*time)
            levels = (round(1.6 + 7.4*pulse*pulse, 2), round(3.8*loss*drift, 2))
        else:
            levels = (0., 0.)
        if levels == self._last:
            return
        for light, old, new in zip((self.lamp, self.spill), self._last, levels):
            if new != old:
                light.set_intensity(new)
                if (old > 0.) != (new > 0.):
                    light.set_visibility(new > 0.)
        self._last = levels
