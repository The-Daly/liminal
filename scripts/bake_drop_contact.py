"""Blender Python + Pillow: project the actual field meshes onto their rest plane."""
from expedition_mesh import bpy, OUT, ROOT
from PIL import Image, ImageDraw, ImageFilter
from drop_contact import KEYS, COLS, ROWS, PAD
from armory_models import MESHES, PARTS

W, H = 256, 128


def silhouette(item):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for mesh in MESHES.get(item) or (PARTS.get(item, "Study_"+item),):
        path = OUT / ("SM_LD_"+mesh+".fbx")
        if not path.exists():
            path = ROOT / "Saved/FieldGuns" / path.name
        bpy.ops.import_scene.fbx(filepath=str(path),use_anim=False,use_image_search=False)
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    points = [[o.matrix_world @ v.co for v in o.data.vertices] for o in objects]
    def span(axis):
        values = [p[axis] for group in points for p in group]
        return min(values), max(values)-min(values)
    x, width = span(0)
    z, depth = span(2)
    mask = Image.new("L",(W,H))
    draw = ImageDraw.Draw(mask)
    for obj, group in zip(objects,points):
        uv = [((PAD+(p.x-x)/width)/(1+2*PAD)*W,
               (PAD+(p.z-z)/depth)/(1+2*PAD)*H) for p in group]
        for face in obj.data.polygons:
            draw.polygon([uv[i] for i in face.vertices],fill=255)
    # Blur in physical space rather than stretching a circular penumbra.
    size = (W,max(16,round(W*depth/width)))
    plane = mask.resize(size)
    radius = min(size[1]*.044, max(2., .019*W/width))
    soft = plane.filter(ImageFilter.GaussianBlur(radius))
    core = plane.filter(ImageFilter.GaussianBlur(radius*.34))
    tile = Image.blend(soft,core,.4).resize((W,H))
    # Ignore the faint blur tail, but keep the visible shadow off neighbouring cells.
    if tile.getextrema()[1] <= 100:
        raise ValueError(f"Missing or faint contact silhouette: {item}")
    left,top,right,bottom = tile.point(lambda p: 255 if p > 40 else 0).getbbox()
    if left == 0 or top == 0 or right == W or bottom == H:
        raise ValueError(f"Clipped contact silhouette: {item}")
    return tile


if __name__ == "__main__":
    atlas = Image.new("L",(W*COLS,H*ROWS))
    for index,item in enumerate(KEYS):
        atlas.paste(silhouette(item),(index%COLS*W,index//COLS*H))
    atlas.convert("RGB").save(ROOT/"Saved"/"T_LD_DropContact.png")
