"""Blender finish pass on room-scale industrial assemblies. Run with py -3.13."""
import sys

from expedition_mesh import Model, bpy
from expedition_sets import SETS, plans


def customized(zone, x, y, z):
    # Dedicated, higher-resolution pieces occupy these bays instead.
    if zone == "hub":
        return (y < 0 and x >= 9.4 and z < 3) or (y > 0 and z < 3 and
                (y < 3.3 or z < 1))
    if zone == "meg_archive_office":
        return y < 0 and x < 8.3 and z < 3
    if zone == "utility_room_cluster":
        return x*y > 0
    if zone == "abandoned_theater_corner":
        return x > 0 and y < 0
    return False


def build_part(m, x, y, z, w, d, h, key):
    dims = (w,d,h)
    center = (x,y,z)
    axis = max(range(3), key=dims.__getitem__)
    a,b = (dims[(axis+1)%3],dims[(axis+2)%3])
    if key in ("metal","rust","cement","teal") and abs(a-b)<.021 and .07<=a<=.56 and dims[axis]>2*a:
        def along(t):
            p = list(center)
            p[axis] += dims[axis]*t
            return p
        m.rod(along(-.5),along(.5),a*.48,key,n=20)
        for end in (-.45,.45):
            m.rod(along(end-.022),along(end+.022),a*.56,"gunmetal",n=20)
            m.rod(along(end-.007),along(end+.007),a*.58,"steel",n=20)
        return

    # Broad radii on foam and folded fabric, small rolled edges on sheet stock.
    cloth = key in ("white","bone","blue") and z<.95 and w>.6 and d>.6
    m.box(center,dims,key,min(.09 if cloth else .034, min(dims)*.27))
    if key in ("metal","blue","rust","olive","cement") and h>.6 and max(w,d)>.6:
        # Recessed panels, flush bolts and a turned latch on the aisle side.
        face_x = w < d
        depth,width,sign = (w,d,-1 if x>0 else 1) if face_x else (d,w,-1 if y>0 else 1)

        def at(distance,u,v):
            side = sign*(depth*.5+distance)
            return (x+side,y+u,z+v) if face_x else (x+u,y+side,z+v)

        def panel(distance,u,v,t,length,height,color):
            size = (t,length,height) if face_x else (length,t,height)
            m.box(at(distance,u,v),size,color,.004)

        if h>1.3 and depth>.32 and width<2.5:
            panel(.004,0,0,.011,width-.12,h-.17,"gunmetal")
            panel(.012,0,0,.012,width-.14,h-.19,key)
            for j in range(5):
                panel(.024,0,.5*h-.21-.046*j,.014,width*.58,.023,"black")
                panel(.032,0,.5*h-.20-.046*j,.018,width*.62,.014,"steel")
            u = width*.31
            panel(.021,u,0,.017,.12,.33,"gunmetal")
            m.tube([at(.022,u,-.12),at(.075,u,-.12),at(.09,u,-.095),
                    at(.09,u,.095),at(.075,u,.12),at(.022,u,.12)],.014,"steel")
        for u in (-1,1):
            for v in (-1,1):
                args = (u*(width*.5-.06),v*(h*.5-.06))
                m.rod(at(0,*args),at(.012,*args),.018,"steel",n=8)
                m.rod(at(.012,*args),at(.017,*args),.008,"gunmetal",n=6)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for zone,name in SETS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        model = Model()
        for part in plans(zone):
            if not customized(zone,*part[:3]):
                build_part(model,*part)
        model.export("SM_LD_"+name)
