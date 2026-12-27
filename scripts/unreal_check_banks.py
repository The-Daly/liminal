"""NullRHI preflight: inspect persisted light overrides before allocating shadow pages."""
from collections import Counter

import unreal as u
from unreal_expedition_build import MAP
from unreal_light_banks import PREFIX, SIZE


def check():
    world = u.EditorLoadingAndSavingUtils.load_map(MAP)
    if not world:
        raise RuntimeError("Cannot load " + MAP)
    rows = Counter()
    for actor in u.GameplayStatics.get_all_actors_of_class(world, u.Actor):
        if not any(str(t).startswith(PREFIX) for t in actor.tags):
            continue
        lamps = actor.get_components_by_class(u.RectLightComponent)
        if len(lamps) != SIZE:
            raise RuntimeError(actor.get_name())
        for c in lamps:
            key = (c.get_editor_property("intensity") > 0,
                   c.get_editor_property("cast_shadows"),
                   round(c.get_world_rotation().pitch))
            rows[key] += 1
    u.log("LD: BANK PREFLIGHT (powered, shadows, pitch) " + str(rows))
    if not rows or set(rows) != {(True, False, -90)}:
        raise RuntimeError("Fixed bank lost serialized overrides")


if __name__ == "__main__":
    check()
