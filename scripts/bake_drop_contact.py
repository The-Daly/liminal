"""Project field meshes onto their rest plane. Use --check to audit without saving."""
import argparse
import json
from expedition_mesh import bpy, ROOT
from PIL import Image, ImageChops, ImageDraw, ImageFilter
from drop_contact import KEYS, COLS, ROWS, PAD, sources, contact_inputs

W, H = 256, 128


def silhouette(item):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for path in sources(ROOT / "Saved", item):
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("items", nargs="*", help="Atlas keys; omit for a full bake")
    args = parser.parse_args()
    unknown = set(args.items) - set(KEYS)
    if unknown:
        parser.error(f"Unknown contact keys: {sorted(unknown)}")
    path = ROOT/"Saved"/"T_LD_DropContact.png"
    size = W*COLS, H*ROWS
    if args.items or args.check:
        if not path.is_file():
            parser.error("Run a full bake first")
        with Image.open(path) as source:
            if source.size != size:
                parser.error("Atlas layout changed; run a full bake")
            atlas = source.convert("L")
    else:
        atlas = Image.new("L", size)
    before = contact_inputs(path.parent, include_atlas=args.check) if not args.items else None
    changed = []
    for item in args.items or KEYS:
        row, col = divmod(KEYS.index(item), COLS)
        bounds = col*W, row*H, (col+1)*W, (row+1)*H
        cell = silhouette(item)
        if ImageChops.difference(cell, atlas.crop(bounds)).getbbox():
            changed.append(item)
            atlas.paste(cell, bounds)
    if args.check and changed:
        raise SystemExit("Stale contact shadows: " + ", ".join(changed))
    if changed:
        atlas.convert("RGB").save(path)
    if not args.items:
        inputs = contact_inputs(path.parent)
        # A full bake replaces the PNG itself. A check must leave it untouched.
        if not args.check:
            before["atlas"] = inputs["atlas"]
        if before != inputs:
            raise SystemExit("Contact inputs changed during verification; retry")
        stamp = path.parent / "DropContact.checked.json"
        stamp.write_text(json.dumps(inputs, indent=2), encoding="ascii")
    print(f"Contact shadows: {len(changed)} changed, {len(args.items or KEYS)} inspected")


if __name__ == "__main__":
    main()
