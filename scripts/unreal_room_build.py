"""Editor placement for quarters C and pooled expedition actors."""
import unreal as u

from room_layout import SITES


def _blocker(movable, tag, x, y, z, w, d, h):
    # Keep a solid profile so runtime can enable collision at actor level alone.
    actor = movable(tag, x, y, z, w, d, h, "ink", True)
    actor.set_actor_enable_collision(False)
    actor.set_actor_hidden_in_game(True)
    comp = actor.get_component_by_class(u.StaticMeshComponent)
    comp.set_collision_profile_name("BlockAll")
    comp.set_cast_shadow(False)
    comp.set_visibility(False)
    if tag.endswith("_Footprint"):
        comp.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
        comp.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)


def _fixtures(model_actor, movable):
    for site, names in (
        ("cot", ("Cot",)),
        ("storage", ("Storage1", "Storage2", "Storage3", "Storage4")),
        ("cooker", ("Cooker1", "Cooker2", "Cooker3", "Cooker4")),
        ("print", ("Frame0", "Frame1", "Frame2", "Frame3")),
        ("lights", ("Fairy",)), ("lamp", ("Lamp",)),
        ("sweater", ("Sweater",)), ("hat", ("Hat",)),
        ("coat", ("Coat",)), ("curio", ("Curio",)),
    ):
        for name in names:
            tag = "LD_Home_" + name
            actor = model_actor(tag, name, *SITES[site], mobile=True)
            actor.set_actor_hidden_in_game(site != "cot")
            if site in ("lamp","coat","sweater"):
                center,half = actor.get_actor_bounds(False)
                _blocker(movable,tag+"_Footprint",center.x/100,center.y/100,1.58,half.x/50,half.y/50,.22)
            if site in ("storage", "cooker"):
                # The early footlocker is far smaller than the final vault.
                # Bounds already incorporate the site's yaw; convert cm to m.
                center, half = actor.get_actor_bounds(False)
                _blocker(movable, tag+"_Collision", center.x/100, center.y/100,
                         center.z/100, half.x/50, half.y/50, half.z/50)
                foot = tag+"_Footprint"
                _blocker(movable,foot,center.x/100,center.y/100,1.58,half.x/50,half.y/50,.22)


def _lighting(light):
    lx, ly, lz, _ = SITES["lamp"]
    sx, sy, sz, _ = SITES["lights"]
    for name, x, y, z, color, intensity, reach, radius in (
        ("Ceiling", -16, -72, 3.08, (1., .89, .69), 960, 610, 36),
        ("Bulb", lx, ly, lz+1.39, (1., .59, .29), 410, 320, 17),
        ("String", sx+.28, sy, sz, (1., .71, .44), 185, 260, 12),
    ):
        actor = light(x, y, "LD_Home_"+name, color, intensity)
        actor.set_actor_location(u.Vector(x*100, y*100, z*100), False, True)
        comp = actor.get_component_by_class(u.PointLightComponent)
        comp.set_editor_properties(dict(attenuation_radius=reach, source_radius=radius,
                                        max_draw_distance=2100))
        actor.set_actor_hidden_in_game(name != "Ceiling")


def place(model_actor, crew, light, sign, movable, scene):
    """Place visible defaults; runtime reveals equipped items and pool members."""
    _fixtures(model_actor, movable)
    _lighting(light)
    sign("C   /   QUARTERS", -11.985, -72, 2.825, 0, 16)

    def parked(tag, model):
        actor = model_actor(tag, model, 0, 0, -5, mobile=True)
        actor.set_actor_hidden_in_game(True)

    parked("LD_WornHat", "WornHat")
    for i in range(16):
        parked(f"LD_Tag_{i}", "PaintTag")

    rows = [row for row, _, _ in scene.residents()]
    for offset, team in enumerate(("meg","bntg","clippers")):
        for i in range(5):
            role = scene.PRESETS[(offset+i)%len(scene.PRESETS)]
            row = next(r for r in rows if r["team"] == team and r["model"] == role)
            if i >= 3:
                row = dict(row,height=.95 if i==3 else 1.04,width=.98 if i==3 else 1.02)
            crew(row, 0, 0, i, tag=f"LD_Party_{team}_{i}")
    for i in range(5):
        _blocker(movable, f"LD_SearchHit_{i}", 0, 0, -5, .49, .49, 1.7)
        parked(f"LD_Pry_{i}", "Pry")
        parked(f"LD_Sidearm_{i}", "ServicePistol")
