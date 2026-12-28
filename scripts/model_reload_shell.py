"""Closed first-person prop. Run with py -3.13 -B scripts/model_reload_shell.py."""
from expedition_mesh import Model, bpy
from model_display_carbine import _round


def build(m):
    _round(m, [(-24,10),(28,10),(31,9.6),(32,8)], "red", n=36)
    _round(m, [(-33,10),(-32,11),(-30,11),(-29,10),(-19,10.3),(-18,10)], "brass")
    _round(m, [(-33.4,4),(-33,4.5)], "steel")
    for x in (19,23):
        _round(m, [(x,10.1),(x+1.6,10.1)], "patch")
    for x in (-10,-6,-2,5):
        m.box((x,-10,0),(2,.42,7 if x<0 else 4),"black")
    for vertex in m.bm.verts:
        vertex.co *= .001


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    shell = Model()
    build(shell)
    shell.export("SM_LD_ReloadShell")
