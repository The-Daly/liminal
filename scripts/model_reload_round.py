"""Original sealed Blender prop for the four fixed-feed field animations."""
from expedition_mesh import Model, bpy
from model_display_carbine import _round


def build():
    model = Model()
    _round(model, [(-36,6),(-35,6.6),(-33,6.6),(-32,5.5),(-31,5.5),
                   (-30,6.4),(6,6),(12,4.4),(18,4.4)], "brass", n=36)
    _round(model, [(17,4),(23,4),(28,3.5),(32,2.5),(36,.75),(36.3,.35)], "rust")
    _round(model, [(-36.3,2.6),(-35.9,2.9)], "steel")
    for x in (-27, -24):
        _round(model, [(x,6.45),(x+1,6.45)], "black")
    for vertex in model.bm.verts:
        vertex.co *= .001
    return model


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build().export("SM_LD_ReloadRound")
