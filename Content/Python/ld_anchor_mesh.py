"""The Convergence: local survey kit, metres relative to the carpet."""
import math
from collections import defaultdict

import unreal as u


LAMP_Z = 1.32


def _parts(state):
    groups = defaultdict(list)

    def piece(shape, finish, p, size, yaw=0., pitch=0.):
        groups[shape, finish].append(u.Transform(
            location=[v*100 for v in p], scale=list(size),
            rotation=u.Rotator(yaw=yaw, pitch=pitch)))

    def box(finish, p, size, yaw=0.):
        piece("Cube", finish, p, size, yaw)

    def rod(finish, a, b, diameter):
        x, y, z = (q-p for p, q in zip(a, b))
        piece("Cylinder", finish, tuple((p+q)/2 for p, q in zip(a, b)),
              (diameter, diameter, math.dist(a, b)+.001),
              math.degrees(math.atan2(y, x)), -math.degrees(math.atan2(math.hypot(x,y), z)))

    def lead(*points):
        for a, b in zip(points, points[1:]):
            rod("rubber", a, b, .009)

    # Faded tape at the three survey feet, plus a salvaged battery and its webbing.
    for angle in (0, 120, 240):
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        box("khaki", (.319*c, .319*s, .002), (.052,.098,.003), angle)
        box("black", (.315*c, .315*s, .004), (.018,.05,.002), angle)
    box("canvas", (.122, .113, .052), (.148,.122,.104))
    for x in (.079,.165):
        box("rubber", (x,.113,.053), (.018,.126,.107))
        box("steel", (x,.113,.11), (.023,.032,.008))
    box("rust", (.147,-.131,.008), (.14,.045,.016), -24)
    box("steel", (.135,-.157,.019), (.088,.022,.011), -9)

    if state == "active":
        for angle in (0, 120, 240):
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            def leg(t):
                return ((.319-.28*t)*c, (.319-.28*t)*s, .026+.604*t)
            rod("rubber", leg(0), leg(.08), .043)
            rod("steel", leg(.06), leg(.57), .023)
            rod("gunmetal", leg(.51), leg(1), .035)
            rod("rust", leg(.49), leg(.54), .044)
            rod("steel", (0,0,.31), leg(.37), .012)
            rod("rubber", leg(.345), leg(.39), .034)
            rod("steel", leg(1), (0,0,.63), .045)
            rod("gunmetal", (.052*c,.052*s,1.26), (.052*c,.052*s,1.38), .006)
        rod("gunmetal", (0,0,.26), (0,0,.96), .047)
        rod("steel", (0,0,.94), (0,0,1.27), .028)
        for z, d, length in ((.31,.074,.04),(.63,.125,.06),(.696,.072,.032),
                             (.955,.06,.045),(1.25,.115,.033),(1.384,.114,.03)):
            rod("gunmetal", (0,0,z-length/2), (0,0,z+length/2), d)
        rod("amber", (0,0,LAMP_Z-.05), (0,0,LAMP_Z+.05), .095)
        for z in (1.275,1.365):
            rod("steel", (0,0,z), (0,0,z+.006), .103)
        box("canvas", (-.055,0,.826), (.104,.212,.188))
        box("black", (-.11,0,.826), (.013,.195,.17))
        box("khaki", (-.118,.036,.864), (.006,.088,.038))
        for i in range(6):
            box("steel", (-.119,.036,.762+.011*i), (.008,.089,.004))
        for z in (.783,.863):
            rod("steel", (-.115,-.051,z), (-.142,-.051,z), .035)
            rod("rubber", (-.139,-.051,z), (-.15,-.051,z), .029)
        rod("rubber", (-.062,.075,.918), (-.082,.087,1.205), .009)
        lead((-.04,.105,.83),(-.08,.147,.72),(-.069,.14,.56),(.02,.11,.44),
             (.04,.071,.24),(.119,.109,.106))
        lead((-.04,-.104,.79),(.039,-.157,.765),(.082,-.086,.91),(0,0,1.19))
        # Separate hidden query body. Never intercept focus, camera or visibility traces.
        box(None, (0,0,.57), (.135,.135,1.14))
    else:
        broken = state == "broken"
        for i in range(3):
            y = -.083+i*.041
            end = (.234, y-(.067*i if broken else 0), .026)
            rod("gunmetal", (-.226,y,.025), end, .036)
            rod("steel", (-.278,y,.026), (-.217,y,.025), .025)
        box("canvas", (-.138,.103,.057), (.189,.135,.114), 12 if broken else 0)
        box("black", (-.138,.103,.116), (.156,.111,.009), 12 if broken else 0)
        if broken:
            rod("steel", (-.22,-.08,.049), (.071,-.173,.204), .028)
            rod("gunmetal", (.066,-.17,.204), (.178,-.214,.069), .039)
            rod("rubber", (.178,-.214,.069), (.246,-.24,.043), .086)
            lead((-.16,.08,.12),(-.21,-.08,.063),(-.132,-.18,.009),(.09,-.233,.009))
        else:
            for x in (-.19,-.086):
                box("khaki", (x,.072,.063), (.019,.218,.126))
            rod("rubber", (-.086,.11,.14), (-.19,.11,.14), .021)
    return groups


class AnchorMesh:
    def __init__(self, world, x, y):
        self.world = world
        self.origin = u.Transform(location=[100*x, 100*y, 0])
        self.kind = u.load_class(None, "/Game/Expedition/BP_HallBatch.BP_HallBatch_C")
        self.groups = {}
        self.state = None
        self.show("packed")

    def remove(self):
        for component in self.groups.values():
            component.get_owner().destroy_actor()
        self.groups.clear()

    def _batch(self, shape, finish):
        # The reflected deferred spawn pair targets PIE, never the editor level.
        call = u.get_default_object(u.GameplayStatics).call_method
        scale = u.SpawnActorScaleMethod.MULTIPLY_WITH_ROOT
        actor = call("BeginDeferredActorSpawnFromClass", (
            self.world, self.kind, self.origin, u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN,
            None, scale))
        if not actor:
            raise RuntimeError("Could not spawn Anchor batch in the play world")
        call("FinishSpawningActor", (actor, self.origin, scale))
        comp = actor.get_component_by_class(u.InstancedStaticMeshComponent)
        comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        comp.set_static_mesh(u.load_asset("/Engine/BasicShapes/" + shape))
        if finish:
            comp.set_material(0, u.load_asset("/Game/Expedition/Models/M_Field_" + finish))
        else:
            actor.set_actor_hidden_in_game(True)
            comp.set_cast_shadow(False)
            comp.set_collision_response_to_all_channels(u.CollisionResponseType.ECR_IGNORE)
            comp.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,
                                                   u.CollisionResponseType.ECR_BLOCK)
        return comp

    def show(self, state):
        if state not in ("packed", "active", "broken"):
            raise ValueError(state)
        if self.state == state:
            return
        parts = _parts(state)
        for (_, finish), comp in self.groups.items():
            if not finish:
                comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
            comp.clear_instances()
        for key, transforms in parts.items():
            if key not in self.groups:
                self.groups[key] = self._batch(*key)
            comp = self.groups[key]
            if not key[1]:
                comp.set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
            comp.add_instances(transforms, False, False, False)
        self.state = state
