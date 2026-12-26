"""Original paint relief and salvaged pry bar. Run py -3.13 scripts/model_room_tags.py.

The wall is X=0; the paint stands proud toward +X. The pry pivot is at the
middle of the taped grip, not at the foot of the mesh. All dimensions in metres.
"""

import ast
from collections import defaultdict
from math import cos, pi, radians, sin, tau
from pathlib import Path
from random import Random
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Saved/ThresholdDeps"))


def _paint():
    """A temporary monochrome stencil, traced into real geometry, not a texture."""
    from PIL import Image, ImageDraw, ImageFilter

    rng = Random(85203)
    mask = Image.new("L", (1200, 1120))
    pen = ImageDraw.Draw(mask)
    edges = []
    drops = []

    def dot(x, y, r, aspect=1, color=255):
        pen.ellipse((x-r, y-r*aspect, x+r, y+r*aspect), fill=color)

    def brush(samples):
        left, right = [], []
        for x, y, a, width in samples:
            for bank, sign in ((left, 1), (right, -1)):
                d = sign*(width+rng.uniform(-4, 4))
                p = (x+d*cos(a), y+d*sin(a))
                bank.append(p)
                edges.append(p)
            drops.append((x, y))
        pen.polygon(left+right[::-1], fill=255)

    def ring(a):
        return (598+401*cos(a)+8*sin(5*a)+6*cos(9*a),
                454+360*sin(a)+13*cos(3*a)-9*sin(6*a))

    # Unequal gaps, a heavier first pass and a dry brush lifting off at the tips.
    for start, stop in ((-53, 7), (28, 147), (152, 232), (254, 299)):
        arc = []
        for i in range(2*(stop-start)+1):
            a = radians(start+i*.5)
            pressure = min(1, .36+i/16, .12+(2*(stop-start)-i)/24)
            width = (39+8*sin(4*a)+5*sin(13*a)+3*sin(26*a))*pressure
            arc.append((*ring(a), a, width))
        brush(arc)
        for _ in range(4):
            a = radians(rng.uniform(start, stop-10))
            d = rng.choice((-1, 1))*rng.uniform(37, 52)
            pen.line([(ring(b)[0]+d*cos(b),ring(b)[1]+d*sin(b))
                      for b in (a+j*.006 for j in range(28))], 255, rng.randint(2, 5))

    # A fast diagonal gesture, with bristles trailing off at the high end.
    def slash(t):
        return 89+1022*t, 902-777*t-29*sin(pi*t)+7*sin(11*t)

    brush([(*slash(i/340), .918, min(1, .10+i/68, .05+(340-i)/37)
             * (40+9*sin(i*.041)+4*cos(i*.114))) for i in range(341)])
    for i in range(13):
        t = rng.uniform(.03,.91)
        d = rng.choice((-1, 1))*rng.uniform(28, 53)
        pen.line([(slash(a)[0]+.61*d, slash(a)[1]+.79*d)
                  for a in (min(1,t+j*.006) for j in range(27))], 255, rng.randint(2,5))

    for _ in range(760):
        x, y = rng.choice(edges)
        r = 1.3+5.2*rng.random()**5
        dot(x+rng.gauss(0,24), y+rng.gauss(0,24), r, rng.uniform(.75,1.5))
    for _ in range(135):
        x, y = rng.choice(drops)
        dot(x+rng.gauss(0,54), y+rng.gauss(0,52), rng.uniform(1.3,3.6))
    for _ in range(160):
        x, y = rng.choice(edges if rng.random() < .75 else drops)
        for j in range(rng.randint(1,5)):
            dot(x+rng.gauss(0,6), y+rng.gauss(0,7), rng.uniform(2,8), rng.uniform(.45,1.3), 0)
    for _ in range(24):
        x,y = rng.choice(edges)
        pen.line((x-17,y+15,x+22,y-14),0,rng.randint(2,5))

    def run(x, y, length, radius):
        drift = rng.uniform(-6, 6)
        path = [(x+drift*t+1.5*sin(8*t), y+length*t) for t in (i/30 for i in range(31))]
        for i, (p,q) in enumerate(zip(path,path[1:])):
            pen.line((p,q), 255, max(3, round(radius*(.85+1.4*max(0,1-i/5)))))
        dot(*path[-1], radius*.92, 1.72)

    for angle, length, r in ((33,130,5), (58,205,6), (63,112,4), (82,259,8),
                             (84,158,4), (99,109,5), (116,239,7), (132,101,4),
                             (176,135,6), (222,87,4), (335,153,6)):
        run(*ring(radians(angle)), length, r)
    for t, length in ((.103,114), (.255,218), (.433,92), (.685,159), (.703,86)):
        run(*slash(t), length, 5)
    return mask.filter(ImageFilter.GaussianBlur(1.15))


def _simplify(chain, tolerance):
    x, y = chain[0]
    dx, dy = chain[-1][0]-x, chain[-1][1]-y
    distance, i = max((abs(dx*(b-y)-dy*(a-x)), i) for i,(a,b) in enumerate(chain))
    if distance**2 <= tolerance**2*(dx*dx+dy*dy):
        return [chain[0]]
    return _simplify(chain[:i+1], tolerance) + _simplify(chain[i:], tolerance)


def _contours(mask):
    """March around wet pixels on a half-pixel grid. Split corner contacts."""
    import numpy as np

    p = np.pad((np.asarray(mask) >= 128).astype(np.uint8), 1)
    cells = p[:-1,:-1] + 2*p[:-1,1:] + 4*p[1:,1:] + 8*p[1:,:-1]
    links = defaultdict(list)
    for j, i in zip(*np.nonzero((cells != 0) & (cells != 15))):
        code = int(cells[j,i])
        x, y = 2*int(i), 2*int(j)
        mid = ((x+1,y), (x+2,y+1), (x+1,y+2), (x,y+1))
        cuts = [a for a in range(4) if ((code >> a) ^ (code >> ((a+1)%4))) & 1]
        if code == 5:
            cuts = [3,0,1,2]
        for a,b in zip(cuts[::2], cuts[1::2]):
            links[mid[a]].append(mid[b])
            links[mid[b]].append(mid[a])
    while links:
        start = next(iter(links))
        path = [start]
        last, here = start, links.pop(start)[0]
        while here != start:
            path.append(here)
            a,b = links.pop(here)
            last, here = here, a if a != last else b
        if len(path) < 8:
            continue
        mid = len(path)//2
        tol = 1.3 if len(path)<32 else 2.7
        outline = _simplify(path[:mid+1],tol) + _simplify(path[mid:]+[start],tol)
        area = sum(a*d-b*c for (a,b),(c,d) in zip(outline,outline[1:]+outline[:1]))
        if area:
            yield outline if area > 0 else outline[::-1]


def build_tag(m):
    from mathutils import Vector, geometry

    coords, loops = [], []
    for outline in _contours(_paint()):
        loops.append(tuple(range(len(coords),len(coords)+len(outline))))
        coords.extend(Vector(p) for p in outline)
    # Odd nesting is paint. Even nesting is a chip or the open ring centre.
    verts, _, tris, _, _, owners = geometry.delaunay_2d_cdt(coords, [], loops, 1, 1e-5, True)
    front = [tuple(t) for t,ids in zip(tris,owners) if len(ids)%2]
    edges = set()
    for t in front:
        for a,b in zip(t,t[1:]+t[:1]):
            if (b,a) in edges:
                edges.remove((b,a))
            else:
                edges.add((a,b))
    n = len(verts)
    ys, zs = zip(*verts)
    cy, cz = (min(ys)+max(ys))/2, (min(zs)+max(zs))/2
    scale = min(.598/(max(ys)-min(ys)), .558/(max(zs)-min(zs)))
    points = [(x,(cy-y)*scale,(cz-z)*scale) for x in (.002,0) for y,z in verts]
    faces = front + [tuple(n+i for i in reversed(t)) for t in front]
    faces.extend((b,a,a+n,b+n) for a,b in sorted(edges))
    m._surface("red", points, faces, smooth=False)


def _forging(m, rows, color):
    """Sweep chamfered rectangular sections along the bent shaft."""
    points, faces = [], []
    for i,(x,y,z,angle,r,w) in enumerate(rows):
        a = radians(angle)
        for u,v in ((1,.62),(.62,1),(-.62,1),(-1,.62),(-1,-.62),(-.62,-1),(.62,-1),(1,-.62)):
            points.append((x+r*u*cos(a),y+w*v,z+r*u*sin(a)))
        if i:
            for j in range(8):
                p = (i-1)*8+j
                q = (i-1)*8+(j+1)%8
                faces.append((p,q,q+8,p+8))
    faces.extend((tuple(reversed(range(8))),tuple(range(len(points)-8,len(points)))))
    m._surface(color,points,faces,smooth=False)


def build_pry(m):
    # Rolled heel at the base, octagonal bar and a forged gooseneck.
    rows = [(.018,0,-.120,0,.0015,.017), (.014,0,-.108,14,.005,.017),
            (.004,0,-.087,18,.010,.013), (0,0,-.070,0,.012,.012),
            (0,0,.330,0,.012,.012), (0,0,.363,0,.014,.014)]
    for angle in range(0,151,10):
        a = radians(angle)
        rows.append((.055*(cos(a)-1),0,.381+.055*sin(a),angle,.014,.014))
    _forging(m, rows, "gunmetal")
    for s in (-1,1):
        _forging(m, [(-.102,s*.007,.409,150,.013,.007),
                     (-.109,s*.008,.394,164,.010,.008),
                     (-.112,s*.011,.375,174,.006,.008),
                     (-.113,s*.013,.360,179,.002,.007)], "steel")
    _forging(m, [(.018,0,-.120,0,.0017,.0172),(.014,0,-.108,14,.0052,.0172)], "steel")
    for z in (.095,.105,.346):
        m.rod((0,0,z),(0,0,z+.006),.0144,"rust",n=16)
    rng = Random(9173)
    for i in range(46):
        y = rng.uniform(-.006,.006)
        m.box((rng.choice((-1,1))*.012,y,rng.uniform(.122,.313)),
              (.00028,rng.uniform(.0004,.002),rng.uniform(.002,.015)),
              "rust" if i%3 else "steel",rot=(rng.uniform(-12,12),0,0))
    m.rod((0,0,-.068),(0,0,.081),.015,"rubber",n=24)
    # Raised overlapping tape edges and double wraps at both ends.
    m.tube([(.015*cos(a),.015*sin(a),-.066+.145*i/288)
            for i in range(289) for a in [tau*i/24]],.0012,"black",n=6)
    for z in (-.071,.073):
        m.rod((0,0,z),(0,0,z+.011),.0167,"black",n=24)


def _preview(bpy, out):
    """Render the +X side of the exported decal, never bake the wall into the FBX."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(out/"SM_LD_PaintTag.fbx"))
    tag, = bpy.context.scene.objects
    paint = tag.data.materials[0]
    paint.use_nodes = True
    shader = next(n for n in paint.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (.48,.042,.014,1)
    shader.inputs["Roughness"].default_value = .61
    bpy.ops.mesh.primitive_plane_add(size=2, location=(-.0001,0,0), rotation=(0,pi/2,0))
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Backdrop")
    scene.world.color = (.35,.35,.35)
    bpy.ops.object.camera_add(location=(1,0,0), rotation=(pi/2,0,pi/2))
    scene.camera = bpy.context.object
    scene.camera.data.type = "ORTHO"
    scene.camera.data.ortho_scale = .66
    bpy.ops.object.light_add(type="AREA",location=(.55,-.52,.66))
    light = bpy.context.object
    light.rotation_euler = (-light.location).to_track_quat("-Z","Y").to_euler()
    light.data.energy = 48
    light.data.size = .62
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = False
    scene.render.resolution_x, scene.render.resolution_y = 1152,1080
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out/"SM_LD_PaintTag.png")
    bpy.ops.render.render(write_still=True)


def main():
    from expedition_mesh import Model, OUT, bpy

    source = Path(__file__).with_name("unreal_expedition_models.py")
    finishes = next(ast.literal_eval(n.value) for n in ast.parse(source.read_text(encoding="utf-8-sig")).body
                    if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","") == "FINISHES")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, build in (("SM_LD_PaintTag",build_tag), ("SM_LD_Pry",build_pry)):
        m = Model()
        build(m)
        bounds = [(min(axis),max(axis)) for axis in zip(*(v.co for v in m.bm.verts))]
        if m.slots.keys()-finishes.keys() or any(not v.is_manifold for v in m.bm.verts):
            raise ValueError(name)
        if build is build_tag:
            for (lo,hi),(a,b) in zip(bounds,[(0,.002),(-.300,.300),(-.280,.280)]):
                if lo < a-1e-6 or hi > b+1e-6 or set(m.slots) != {"red"}:
                    raise ValueError(bounds)
        elif any(abs(a-b)>1e-6 for a,b in zip(bounds[2],(-.12,.45))):
            raise ValueError(bounds)
        print(name,bounds,flush=True)
        m.export(name)
    _preview(bpy,OUT)


if __name__ == "__main__":
    main()
