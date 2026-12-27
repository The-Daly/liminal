"""Bake original RGB skin multipliers from the Tailored FBX bind pose.

py -3.13 -B scripts/model_complexion.py
UE: sample raw (sRGB off) at UV0 once, scale RGB by two before multiplying
the existing diffuse. Neither the diffuse nor the tiled pore maps are inputs.
"""

from struct import pack
import zlib

from expedition_mesh import OUT, bpy
import numpy as np


SIZE = 4096
ROLES = ("Patrol", "Worker", "Scout")
# Measurements in HM08 rig cm: lip split, mouth half-width, upper/lower lip
# heights, nose tip, lateral eye center, lower/upper lid margin, ear center X.
LANDMARKS = (
    (157.90, 2.45, .66, .85, 161.05, 3.06, 164.60, 165.39, 3.15),
    (157.80, 2.70, .99, 1.24, 160.86, 3.10, 164.63, 165.41, 3.58),
    (158.95, 2.45, .78, .91, 162.38, 2.94, 164.67, 165.58, 2.14),
)


def head(index):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = OUT / "Tailored" / f"SK_LD_{ROLES[index]}.fbx"
    bpy.ops.import_scene.fbx(filepath=str(path), use_anim=False)
    slot = f"Face{index}"
    obj, = [o for o in bpy.context.scene.objects if o.type == "MESH" and slot in o.data.materials]
    mesh = obj.data
    mat = mesh.materials.find(slot)

    def get(seq, key, width, dtype=np.float32):
        values = np.empty(len(seq)*width, dtype=dtype)
        seq.foreach_get(key, values)
        return values.reshape(len(seq), width)

    verts = get(mesh.vertices, "co", 3)
    world = np.asarray(obj.matrix_world, dtype=np.float32)
    verts = (verts @ world[:3, :3].T + world[:3, 3])*100
    loops = get(mesh.loop_triangles, "loops", 3, np.int32)
    ids = get(mesh.loop_triangles, "material_index", 1, np.int32).ravel()
    loops = loops[ids == mat]
    xyz = verts[get(mesh.loops, "vertex_index", 1, np.int32).ravel()[loops]]
    uv = get(mesh.uv_layers[0].data, "uv", 2)[loops]
    keep = (xyz[:, :, 2].max(1) > 151) & (xyz[:, :, 0].min(1) < 7)
    if not keep.any() or abs(xyz[:, :, 2].max()-176) > 2:
        raise ValueError(f"{slot}: unexpected bind pose or scale")
    return xyz[keep], uv[keep]


def samples(xyz, uv):
    """Batch rasterize actual loop UVs, including disconnected ears and seams."""
    pixel = uv.copy()
    pixel[:, :, 1] = 1 - pixel[:, :, 1]  # PNG rows run downward.
    pixel = pixel*SIZE - .5
    lo = np.maximum(0, np.ceil(pixel.min(1)).astype(np.int32))
    hi = np.minimum(SIZE-1, np.floor(pixel.max(1)).astype(np.int32))
    dims = np.maximum(0, hi-lo+1)
    area = dims[:, 0]*dims[:, 1]
    for start in range(0, len(xyz), 1024):
        subset = slice(start, start+1024)
        n = area[subset]
        k = np.repeat(np.arange(start, start+len(n)), n)
        offset = np.arange(len(k)) - np.repeat(np.cumsum(n)-n, n)
        y, x = np.divmod(offset, dims[k, 0])
        col, row = x+lo[k, 0], y+lo[k, 1]
        a, b, c = pixel[subset].transpose(1, 0, 2)
        u, v = b-a, c-a
        det = u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]
        dx, dy = col-a[k-start, 0], row-a[k-start, 1]
        j = k-start
        with np.errstate(divide="ignore", invalid="ignore"):
            s = (dx*v[j, 1]-dy*v[j, 0])/det[j]
            t = (dy*u[j, 0]-dx*u[j, 1])/det[j]
        ok = (s >= 0) & (t >= 0) & (s+t <= 1)
        p, q, r = xyz[k[ok]].transpose(1, 0, 2)
        yield row[ok], col[ok], p + (q-p)*s[ok,None] + (r-p)*t[ok,None]


def fade(t):
    t = np.clip(t, 0., 1.)
    return t*t*(3-2*t)


def complexion(index, points, random):
    """Continuous 3D fields: a UV seam must not change a follicle's position."""
    x, y, z = points.astype(np.float32).T
    a = abs(y)
    lip, width, upper, lower, nose, eye, lid, top, ear = LANDMARKS[index]
    out = np.zeros((len(x), 3), np.float32)

    def tint(mask, red, green, blue):
        out[:, 0] += mask*red
        out[:, 1] += mask*green
        out[:, 2] += mask*blue

    def bell(u):
        return np.exp(-u*u)

    def oval(center, height, w, h):
        return bell((a-center)/w)*bell((z-height)/h)

    def flecks(scale, chance, radius, seed):
        # A jittered follicle per selected 3D cell. Keep it off the cell edges.
        u, v, w = (points.T*scale).astype(np.float32)
        i, j, k = [np.floor(q).astype(np.int32) for q in (u,v,w)]
        key = (i*73856093 ^ j*19349663 ^ k*83492791 ^ seed) & 65535
        ox, oy, oz, strength = random[key].T
        dist = ((u-i-.26-.48*ox)**2 + (v-j-.26-.48*oy)**2 + (w-k-.26-.48*oz)**2)
        return fade(1-dist/(radius*radius)) * (strength < chance)

    front = fade((-x-1.0)/4.3)
    face = fade((z-151.6)/2.8)*fade((174.8-z)/3.4)*fade((6.7-x)/4.5)
    # Low contrast variations in capillary color, independent of lighting.
    phase = index*3.71
    variation = np.sin(2.3*y+1.7*z+phase)*np.cos(3.2*x-1.45*z)
    fine = np.sin(x*9.2+y*11.5)*np.cos(y*9.5-z*8.7+phase)
    tint(variation+.54*fine, 1.5, -.9, -.6)
    cheeks = oval(4.15, nose+.4, 2.1, 1.95)*front
    bridge = oval(0, nose+1.55, .87, 2.3)*front
    tip = oval(0, nose-.18, 1.55, 1.14)*fade((-x-7.9)/1.7)
    tint(cheeks*(1+.16*variation), (8,6,10)[index], -5, -3)
    tint(tip+.43*bridge, 9, -7, -5)
    tint(oval(1.18, nose-.86, .58, .55)*front, 5, -8, -6)
    tint(bell((x-ear)/1.83)*bell((z-163.4)/2.86)*fade((a-6.45)/1.25), 13, -10, -7)
    tint(oval(0, 169, 4.8, 1.9)*front, 1, 2, -2)

    # Follow the palpebral opening, tapering into each canthus. The wet rim
    # stays on the lower lid rather than drawing a second line on a blink.
    d = (a-eye)/1.47
    opening = fade((1.08-abs(d))/.31)*front
    margin = lid + .32*d*d + .12*d
    tint(oval(eye, lid-.72, 1.47, .66)*front, -6, -9, -3)
    tint(oval(eye, top+.35, 1.62, .58)*front, 1, -6, -4)
    tint(opening*bell((z-margin)/.115), 9, -14, -10)
    tint(oval(eye-1.34, lid+.17, .24, .23)*front, 7, -12, -8)
    crease = margin-.52-.06*np.sin(4*d+phase)
    tint(opening*bell((z-crease)/.083), -6, -8, -6)
    tint(opening*bell((z-crease+.32)/.075), -3, -4, -3)

    u = a/width
    line = lip+.115*bell((u-.38)/.25)-.14*u**3
    arch = 1+.15*bell((u-.29)/.16)
    dist = (z-line)/np.where(z > line, upper*arch, lower)
    vermilion = fade((1.16-u*u-dist*dist)/.42)*front
    tint(vermilion, 6, -15, -9)
    tint(vermilion*bell((z-line)/.118), -13, -10, -9)
    tint(oval(width, lip-.07, .27, .20)*front, -7, -10, -8)

    freckles = flecks(2.35, (.32,.17,.57)[index], .25, 543)
    tint(freckles*(cheeks+bridge+.36*tip), -26, -33, -31)
    if index != 2:
        # Connected sideburns, jaw, chin and moustache, with bare lip margins.
        jaw = fade((lip+.35+.77*(a-3)-z+.19*variation)/1.64)*fade((1.55-x)/2.7)
        chin = oval(0, lip-2.81, 2.88, 1.79)*front
        sides = bell((x+.49)/1.36)*oval(6.6, 160.6, 1.5, 3.5)
        moustache = oval(1.19, lip+upper+.32, 1.24, .55)*front
        beard = np.maximum.reduce([jaw, chin, sides, moustache])
        beard *= (1-vermilion)*fade((z-151.9)/2.9)
        roots = flecks(5.5, .83, .26, 899)
        strength = (1., .78)[index]
        tint(beard*strength*(1+.17*variation+.15*fine), -21, -17, -12)
        tint(beard*roots*strength, -56, -57, -55)
    return np.rint(128 + out*face[:,None]).clip(0,255).astype(np.uint8)


def png(path, rgb):
    def chunk(tag, data):
        return pack(">I", len(data))+tag+data+pack(">I", zlib.crc32(data,zlib.crc32(tag)))

    rows = np.zeros((SIZE, 1+SIZE*3), dtype=np.uint8)
    rows[:,1:] = rgb.reshape(SIZE,-1)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" +
                     chunk(b"IHDR", pack(">IIBBBBB",SIZE,SIZE,8,2,0,0,0)) +
                     chunk(b"IDAT", zlib.compress(rows, 5)) + chunk(b"IEND", b""))


def bake(index):
    xyz, uv = head(index)
    rgb = np.full((SIZE,SIZE,3),128,np.uint8)
    filled = np.zeros((SIZE,SIZE), bool)
    random = np.random.default_rng(8642+index).random((65536,4), dtype=np.float32)
    for row, col, points in samples(xyz, uv):
        rgb[row,col] = complexion(index,points,random)
        filled[row,col] = True

    # Spread into the UV gutter for filtered sampling, never overwrite an island.
    row,col = np.nonzero(filled & (rgb != 128).any(2))
    for _ in range(8):
        edges = []
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            y,x = row+dy,col+dx
            ok = ~filled[y,x]
            y,x = y[ok],x[ok]
            rgb[y,x] = rgb[y-dy,x-dx]
            filled[y,x] = True
            edges.append((y,x))
        row,col = [np.concatenate(group) for group in zip(*edges)]
    path = OUT / f"T_LD_Complexion{index}.png"
    png(path,rgb)
    print(path.name, "range", rgb.min(), rgb.max(), "pixels", (rgb != 128).any(2).sum(), flush=True)


if __name__ == "__main__":
    for profile in range(len(ROLES)):
        bake(profile)
