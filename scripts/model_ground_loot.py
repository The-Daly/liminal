"""Loose pickups in metres. Centre the footprint, with the bottom at z=0."""
from expedition_mesh import Model, Vector, bpy
from model_office_spill import flask, rounds


def battery(m):
    for index in range(4):
        x = (index-1.5)*.034
        m.rod((x,-.046,.017), (x,.046,.017), .016, "gunmetal", n=24)
        m.rod((x,.018,.017), (x,.045,.017), .0163, "brass", n=24)
        m.rod((x,.045,.017), (x,.049,.017), .007, "steel", n=16)
        m.rod((x,-.046,.017), (x,-.047,.017), .012, "steel", n=16)
    m.box((0,-.008,.018), (.138,.039,.036), "bntg", .008)
    m.box((0,-.008,.036), (.075,.023,.001), "khaki")
    for j in range(11):
        m.box((-.028+j*.005,-.008,.037), (.001+j%3*.0006,.018,.001), "black")


def parcel(m):
    m.box((0,0,.052),(.255,.182,.104),"canvas",.027)
    m.box((0,0,.084),(.256,.183,.05),"khaki",.021)
    for x in (-.075,.075):
        m.box((x,0,.055),(.016,.188,.113),"leather",.007)
        m.box((x,0,.112),(.023,.033,.006),"steel",.002)
        m.box((x,0,.116),(.014,.022,.004),"leather")
    m.box((0,.01,.11),(.074,.046,.003),"reflect",.001)
    for j in range(6):
        m.box((-.007,.025-.006*j,.112),(.034+j%3*.009,.002,.001),"gunmetal")


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for author in (flask, rounds, battery, parcel):
        m = Model()
        author(m)
        low = Vector([min(v.co[i] for v in m.bm.verts) for i in range(3)])
        high = Vector([max(v.co[i] for v in m.bm.verts) for i in range(3)])
        origin = (low+high)*.5
        origin.z = low.z
        for v in m.bm.verts:
            v.co -= origin
        m.export("SM_LD_Loose"+author.__name__.title())
