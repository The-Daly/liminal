"""M.E.G. archive wall. Local metres, centred floor pivot, aisle on -X."""
from functools import lru_cache
from math import cos, radians, sin
from random import Random

from expedition_mesh import Model, bmesh, bpy


RANGES = ("A-D", "E-H", "I-L", "M-R", "S-V", "W-Z")
PITCH = 1.05
SHELVES = tuple(.15 + i*.433 for i in range(6))
INDEX = ("bntg", "bntg", "meg", "meg", "patch", "patch")

# Two slots per bay, bottom to top. A vacant slot reveals the reserve stock.
LOAD = (
    "CC CF CC CP FC CC",
    "BF PC CB FB CP BC",
    "FB BB F* BF -P FB",
    "PF BF BP FB BB FC",
    "BC C- FB PF CB BF",
    "-C CC CP CB FC CC",
)


@lru_cache(maxsize=None)
def _type(text):
    """Bake Blender's built-in typeface to closed geometry, without font assets."""
    font = bpy.data.curves.new("ArchiveIndex", "FONT")
    font.body, font.resolution_u, font.extrude = text, 3, .018
    obj = bpy.data.objects.new("Index", font)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    try:
        bpy.context.view_layer.update()
        bm.from_mesh(obj.to_mesh())
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
        bm.verts.index_update()
        coords = [tuple(v.co) for v in bm.verts]
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        x, y, _ = zip(*coords)
        mid, base = (max(x)+min(x))/2, (max(y)+min(y))/2
        return [(u-mid, v-base, d) for u,v,d in coords], faces
    finally:
        bm.free()
        obj.to_mesh_clear()
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.curves.remove(font)


def _print(m, text, x, y, z, size, ink="gunmetal"):
    # With the aisle looking along +X, glyphs advance along UE +Y.
    verts, faces = _type(text)
    m._surface(ink, [(x-d*size, y+u*size, z+v*size) for u,v,d in verts],
               faces, smooth=False)


def _rack(m):
    m.box((.612,0,1.505),(.046,6.34,2.838),"gunmetal",.005)
    m.box((0,0,.064),(1.1,6.27,.113),"gunmetal",.012)
    for i in range(7):
        y = (i-3)*PITCH
        m.box((0,y,.012),(1.299,.099,.024),"gunmetal",.005)
        for x in (-.521,.59):
            m.box((x,y,1.473),(.078,.066,2.914),"bntg",.006)
        m.box((.035,y,1.494),(1.098,.021,2.827),"neutral")
        # Paired punched slots, zinc fasteners and folded upright returns.
        for side in (-1,1):
            m.box((-.557,y+.029*side,1.475),(.016,.009,2.884),"steel")
        for z in SHELVES:
            for j in range(4):
                m.box((-.561,y,z+.054+.094*j),(.003,.013,.032),"black")
            m.rod((-.56,y,z-.022),(-.57,y,z-.022),.013,"steel",n=6)
        for x in (-.612,.615):
            m.rod((x,y,.024),(x,y,.034),.015,"steel",n=6)
    for level,z in enumerate(SHELVES):
        m.box((.043,0,z-.015),(1.116,6.35,.03),"neutral",.003)
        m.box((-.513,0,z-.031),(.034,6.357,.06),"bntg",.003)
        m.box((-.531,0,z-.006),(.007,6.354,.009),"steel")
        for bay in range(6):
            y = (bay-2.5)*PITCH
            m.box((-.534,y,z-.034),(.01,.94,.037),INDEX[level])
            m.box((-.54,y-.344,z-.034),(.005,.174,.033),"white")
            _print(m, RANGES[bay]+" "+str(level+1), -.5426,y-.344,z-.034,.031)
    m.box((.025,0,2.843),(1.17,6.38,.168),"bntg",.008)
    m.box((0,0,2.929),(1.242,6.398,.036),"steel",.006)
    for bay, code in enumerate(RANGES):
        y = (bay-2.5)*PITCH
        m.box((-.569,y,2.838),(.025,.79,.144),"gunmetal",.006)
        m.box((-.582,y,2.838),(.006,.745,.12),"white",.002)
        _print(m, code, -.586,y,2.838,.132)
        for side in (-1,1):
            m.rod((-.585,y+side*.347,2.838),(-.592,y+side*.347,2.838),.009,"steel",n=8)
            m.box((-.584,y+side*.274,2.838),(.006,.021,.12),INDEX[bay])


def _label(m, x, y, z, code, band):
    m.box((x-.002,y,z),(.005,.214,.083),"white")
    m.box((x-.005,y,z+.032),(.002,.214,.016),band)
    _print(m,code,x-.0047,y-.055,z-.006,.046)
    for i,w in enumerate((.092,.071,.082)):
        m.box((x-.005,y+.001+w/2,z+.009-i*.014),(.002,w,.003),"gunmetal")


def _carton(m, x, y, z, code, band, rng):
    card = rng.choice(("khaki","khaki","canvas"))
    m.box((x+.215,y,z+.145),(.43,.416,.29),card,.006)
    m.box((x+.215,y,z+.292),(.448,.435,.046),"khaki",.004)
    m.box((x-.011,y,z+.287),(.006,.431,.016),band)
    # Folded finger slot with a recessed black liner and short staple legs.
    for d,w,h,color in ((.002,.144,.05,"canvas"),(.005,.13,.037,"black")):
        m.box((x-d,y,z+.207),(.006,w,h),color,.003)
    m.box((x-.009,y,z+.224),(.005,.131,.006),"khaki")
    for side in (-1,1):
        for h in (.056,.188):
            m.box((x-.001,y+side*.185,z+h),(.003,.012,.002),"steel")
    _label(m,x,y,z+.108,code,band)


def _folders(m, x, y, z, code, band, rng):
    # Open-topped transfer tray with tall side cheeks and a low label apron.
    m.box((x+.207,y,z+.01),(.414,.421,.02),"canvas")
    for side in (-1,1):
        m.box((x+.206,y+side*.204,z+.116),(.412,.014,.232),"khaki")
    m.box((x,y,z+.071),(.014,.419,.142),"khaki",.003)
    m.box((x+.405,y,z+.125),(.015,.405,.25),"canvas")
    _label(m,x-.007,y,z+.073,code,band)
    for j in range(10):
        a = x+.019+j*.038
        h = .208+j*.009+rng.uniform(-.006,.006)
        tab = y+((j+1)%4-1.5)*.091
        card = rng.choice(("khaki","khaki","canvas","patch"))
        m.box((a,y,z+.02+h/2),(.007,.385,h),card)
        m.box((a+.015,y,z+.021+h/2),(.023,.369,h-.009),"white")
        m.box((a+.03,y,z+.025+h/2),(.006,.386,h+.01),card)
        m.box((a+.03,tab,z+.04+h),(.007,.079,.028),band if j%3 == 0 else card)
        m.box((a+.026,tab,z+.043+h),(.002,.061,.014),"white")
        m.box((a+.024,tab-.006,z+.043+h),(.002,.038,.003),"gunmetal")


def _binders(m, x, y, z, code, band, rng):
    count = rng.choice((4,5,6))
    spacing = .436/6
    collection = rng.choice(("bntg","meg","gunmetal","leather"))
    for i in range(count):
        color = collection if rng.random() < .72 else rng.choice(("rust","canvas","bntg"))
        front = x+rng.uniform(-.023,.025)
        edge = y-.218+(i+.5)*spacing
        h = rng.uniform(.308,.352)
        tilt = -9 if count < 6 and i == count-1 else 0
        angle = radians(tilt)

        def place(d,u,v):
            return (front+d,edge+u*cos(angle)-v*sin(angle),
                    z+.034*abs(sin(angle))+v*cos(angle)+u*sin(angle))

        def piece(d,u,v,depth,width,height,finish):
            m.box(place(d,u,v),(depth,width,height),finish,rot=(tilt,0,0))

        # Paper block set inside overhanging cloth boards and a rolled spine.
        piece(.149,0,h/2,.247,.053,h-.019,"white")
        for side in (-1,1):
            piece(.146,side*.031,h/2,.288,.005,h,color)
        piece(.013,0,h/2,.026,.064,h,color)
        piece(-.001,0,h-.104,.003,.049,.138,"white")
        piece(-.003,0,h-.054,.002,.05,.022,band)
        for j,w in enumerate((.035,.027,.032)):
            piece(-.003,(w-.035)/2,h-.127-.009*j,.002,w,.003,"gunmetal")
        if i == 0:
            _print(m,code[0],front-.0028,edge,z+h-.094,.049)
        m.rod(place(-.004,0,.064),place(.002,0,.064),.015,"steel",n=12)
        m.rod(place(-.005,0,.064),place(-.003,0,.064),.011,"black",n=12)


def _packets(m, x, y, z, rng):
    for j in range(rng.randint(3,5)):
        h = rng.uniform(.042,.063)
        a, b = x+rng.uniform(-.036,.036), y+rng.uniform(-.018,.018)
        m.box((a+.156,b,z+h/2),(.302,.373,h),"white")
        for t in (.28,.52,.81):
            m.box((a+.005,b,z+h*t),(.003,.37,.0016),"khaki")
        for t in (.002,h-.002):
            m.box((a+.154,b,z+t),(.312,.391,.004),"khaki")
        for side in (-1,1):
            m.box((a+.154,b+side*.102,z+h/2),(.317,.012,h+.004),"canvas")
        z += h+.004


def build(m):
    rng = Random(317)
    _rack(m)
    for level,(z,layout) in enumerate(zip(SHELVES,LOAD)):
        for slot,kind in enumerate(layout.replace(" ","")):
            bay = slot//2
            y = (bay-2.5)*PITCH+(.237 if slot%2 else -.237)
            x = -.454+rng.uniform(-.026,.027)
            code = RANGES[bay][-1 if slot%2 else 0]+str(level+1)
            band = INDEX[level]
            if kind in ("C","*","-"):
                _carton(m, -.621 if kind=="*" else .078 if kind=="-" else x,
                        y,z,code,band,rng)
            elif kind == "B":
                _binders(m,x,y,z,code,band,rng)
            elif kind == "F":
                _folders(m,x,y,z,code,band,rng)
            elif kind == "P":
                _packets(m,x,y,z,rng)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model()
    build(model)
    model.export("SM_LD_Archive")
