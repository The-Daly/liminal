"""Shared range-only ammo prop. Origin is the center of the inboard face."""
from expedition_mesh import Model, bpy
from model_armory_support import _badge, _stud


def build():
    m = Model()
    m.box((0,-36,0),(146,72,108),"canvas",7)
    m.box((0,-36,-49),(149,74,13),"gunmetal",4)
    m.box((0,-36,43),(149,75,8),"rubber",2)
    m.box((0,-36,51),(152,77,13),"gunmetal",3)
    m.box((0,-36,58),(140,66,5),"canvas",2)
    for side in (-1,1):
        x = 55*side
        m.box((x,-72,-3),(10,5,76),"trim",2)
        m.box((x,-75,40),(18,6,26),"gunmetal",2)
        m.rod((x-11,-79,48),(x+11,-79,48),3,"steel",n=12)
        _stud(m,x,-79,34,3)
        m.box((x,-35,61),(6,51,3),"trim",1)
        for y in (-20,-52):
            m.box((side*73,y,-1),(4,6,62),"trim",1.5)
    for x in (-32,32):
        m.box((x,-36,63),(13,23,6),"gunmetal",1.5)
    m.box((0,-36,66),(73,17,5),"fabric",1.8)
    for x in range(-30,31,5):
        m.box((x,-42,68.5),(3,.7,.4),"khaki")
    _badge(m,0,-72,-12,5)
    for i in range(3):
        m.box((-22+i*11,-72,18),(6,1,14),"khaki",.4,rot=(0,19,0))
    for x in (-65,-60,-23,12,15,42,64):
        m.box((x,-74,57),(4,.8,1.4),"steel",.3)
    for v in m.bm.verts:
        v.co *= .001
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build().export("SM_LD_TrainingCase")
