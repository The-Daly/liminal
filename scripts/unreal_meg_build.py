"""Author the M.E.G. floor plan into the expedition map, using shared station finishes."""
from collections import defaultdict
import math

import unreal as u

import meg_plan as h
from unreal_expedition_media import FINISH
from unreal_room_build import _blocker


def _suite(model, movable):
    """Only parts affected by the owner's progress need a movable component."""
    def part(key, name, x, y, z, yaw=0, solid=False):
        tag = "LD_Suite_" + key
        obj = model(tag, name, h.X+x, y, z, yaw, mobile=True)
        obj.set_actor_hidden_in_game(not key.startswith("Starter"))
        if solid:
            center, half = obj.get_actor_bounds(False)
            _blocker(movable, tag+"_Footprint", center.x/100, center.y/100,
                     1.58+z, half.x/50, half.y/50, .96)

    part("StarterCot", "Cot", -3.56, 9.84, 0., 180, True)
    part("LoftCot", "Cot", -3.56, 9.96, h.DECK, 180, True)
    part("LoftRails", "LoftLadder", *h.LADDER, 0., -90)
    part("LoftLocker", "Locker", -.07, 10.76, h.DECK, 0, True)
    part("LoftLocker2", "Locker", -.07, 9.89, h.DECK, 0, True)
    part("LoftTrunk", "Storage1", -3.81, 9.36, 0., 0, True)
    part("LoftDesk", "OfficeSecretary", -3.43, 10.17, 0., 0, True)
    for i in range(1,5):
        part("Storage"+str(i), "Storage"+str(i), -.12, 9.65, 0., 180, True)
        part("Cooker"+str(i), "Cooker"+str(i), -1.56, 10.94, 0., -90, True)
    part("Lamp", "Lamp", -.12, 7.85, 0., 0, True)
    part("Fairy", "Fairy", -4.35, 8.82, 4.91)
    for i in range(4):
        part("Frame"+str(i), "Frame"+str(i), -4.35, 9.39, 1.79)

    def steel(key, x, y, z, w, d, height, color="metal"):
        obj = movable("LD_Suite_Loft"+key, h.X+x,y,z,w,d,height,color)
        obj.set_actor_hidden_in_game(True)

    steel("Deck", -2,10.02,h.DECK-.08,4.87,2.88,.16,"roof")
    for side in (-1,1):
        x = -1.90+side*1.42
        for level in (.49,1.02):
            steel(f"Rail{side}_{level}", x,8.64,h.DECK+level,1.94,.054,.054)
        for i in (-1,1):
            steel(f"Post{side}_{i}", x+i*.94,8.64,h.DECK+.52,.053,.053,1.04)
    # The PIE pawn moves on a horizontal plane. Only the ladder changes planes.
    _blocker(movable, "LD_Suite_LoftEdge_Footprint", h.X-2,8.59,h.DECK+1.58,4.9,.08,1.2)


def place(kind, mesh, mats, model, sign, light, movable, batch):
    groups = defaultdict(list)
    for x,y,z,w,d,height,finish in h.shell():
        groups[finish].append(u.Transform(location=[(h.X+x)*100,y*100,z*100],scale=[w,d,height]))
    for i in range(h.RING_SEGMENTS):
        angle = i*360/h.RING_SEGMENTS
        theta = math.radians(angle)
        groups["mint"].append(u.Transform(
            location=[h.X*100+86*math.cos(theta),86*math.sin(theta),1.1],
            rotation=u.Rotator(yaw=angle),scale=[.035,.175,.012]))
    for key, items in groups.items():
        if key in FINISH or key in ("acoustic", "wallpaper", "carpet"):
            mat = u.load_asset("/Game/Expedition/Surfaces/M_Halls_"+key)
        else:
            mat = mats["ink" if key=="SetCollision" else key]
        if not mat:
            raise RuntimeError("Missing HQ material: "+key)
        comp = batch(kind, mesh, mat, "HQ_"+key, items)
        comp.get_owner().tags = ["LD_HQ_"+key]
        comp.set_cull_distances(3600,4200)
        if key=="SetCollision":
            comp.set_collision_profile_name("BlockAll")
            comp.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
            comp.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,u.CollisionResponseType.ECR_BLOCK)
            comp.set_visibility(False)
            comp.set_cast_shadow(False)
            comp.get_owner().set_actor_hidden_in_game(True)
    for i, (name,x,y,z,yaw) in enumerate(p for wing in h.WINGS for p in wing.props()):
        model(f"LD_HQProp_{i}",name,h.X+x,y,z,yaw)
    for label,x,y,z,yaw,size in h.signs():
        sign(label,h.X+x,y,z,yaw,size)
    for x,y,z,color,power in h.lamps():
        obj = light(h.X+x,y,color=color,intensity=power)
        obj.set_actor_location(u.Vector((h.X+x)*100,y*100,z*100),False,True)
        comp = obj.get_component_by_class(u.PointLightComponent)
        comp.set_editor_properties(dict(attenuation_radius=515,source_radius=22,max_draw_distance=2750))
    _suite(model,movable)
    movable("LD_HQEntry",-2.65,-60.45,1.47,.86,.13,1.21,"metal")
    movable("LD_HQEntryBar",-2.65,-60.53,1.51,.65,.036,.084,"mint")
    sign("M.E.G.  /  HQ",-2.65,-60.55,1.74,-90,10)
