"""Author the M.E.G. floor plan into the expedition map, using shared station finishes."""
from collections import defaultdict
import math

import unreal as u

import meg_plan as h
from armory_models import MESHES, RACK, RACK_Y
from unreal_expedition_media import FINISH
from unreal_room_build import _blocker


def _suite(model, movable, light):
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
    for name in ("LoftWorkshop", "LoftServices"):
        part(name, name, 0., 0., 0.)
    # Shared mesh pivots preserve small parts; block only the actual furniture.
    for key,x,y,w,d,floor in (
            ("Desk",-3.935,8.44,.87,2.56,0.), ("Stool",-3.374,8.09,.43,.43,0.),
            ("Shelves",-3.995,10.55,.73,1.56,0.),
            ("Bedside",-2.41,10.98,.72,.62,h.DECK), ("Bookcase",-1.43,11.24,1.,.34,h.DECK)):
        _blocker(movable, "LD_Suite_Loft"+key+"_Footprint", h.X+x,y,1.58+floor,w,d,.96)
    for i in range(1,5):
        part("Storage"+str(i), "Storage"+str(i), -.12, 9.65, 0., 180, True)
        part("Cooker"+str(i), "Cooker"+str(i), -1.56, 10.94, 0., -90, True)
    part("Lamp", "Lamp", -.12, 7.85, 0., 0, True)
    part("Fairy", "Fairy", -2.06, 11.42, 4.88, -90)
    for i in range(4):
        part("Frame"+str(i), "Frame"+str(i), -3.21, 11.43, 1.54, -90)

    for key,x,y,z,power,radius in (
            ("Desk",-3.84,8.66,1.22,92,215), ("Bedside",-2.54,11.01,3.53,105,240),
            ("Lamp",-.21,7.85,1.44,88,220), ("Fairy",-2.2,11.12,4.71,75,245)):
        obj = light(h.X+x,y,"LD_Cabin_"+key,(1.,.49,.17),power)
        obj.set_actor_location(u.Vector((h.X+x)*100,y*100,z*100),False,True)
        obj.get_component_by_class(u.PointLightComponent).set_editor_properties(
            dict(attenuation_radius=radius,source_radius=9,max_draw_distance=1800))
        obj.set_actor_hidden_in_game(True)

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
    for key,x,z in RACK:
        # Centre the parent once. All additional meshes share its artwork pivot.
        pivot = u.Vector((h.X+x)*100,RACK_Y*100,z*100)
        for index,name in enumerate(MESHES[key]):
            obj = model("LD_Rack_"+name,name,h.X+x,RACK_Y,z,180)
            if not index:
                center, _ = obj.get_actor_bounds(False)
                pivot += pivot-center
            obj.set_actor_location(pivot,False,True)
    for label,x,y,z,yaw,size in h.signs():
        sign(label,h.X+x,y,z,yaw,size)
    for x,y,z,color,power in h.lamps():
        obj = light(h.X+x,y,color=color,intensity=power)
        obj.set_actor_location(u.Vector((h.X+x)*100,y*100,z*100),False,True)
        comp = obj.get_component_by_class(u.PointLightComponent)
        comp.set_editor_properties(dict(attenuation_radius=515,source_radius=22,max_draw_distance=2750))
    _suite(model,movable,light)
    movable("LD_HQEntry",-2.65,-60.45,1.47,.86,.13,1.21,"metal")
    movable("LD_HQEntryBar",-2.65,-60.53,1.51,.65,.036,.084,"mint")
    sign("M.E.G.  /  HQ",-2.65,-60.55,1.74,-90,10)
