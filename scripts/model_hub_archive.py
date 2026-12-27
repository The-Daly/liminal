"""M.E.G. survey bench. Metres, floor pivot, -Y front, +Y against the wall.

Run py -3.13 -B scripts/model_hub_archive.py. The task lamp is unpowered.
"""
import ast
from math import cos, sin, tau
from random import Random

from expedition_mesh import Model, ROOT, Vector, bmesh, bpy


NAME = "SM_LD_HubArchive"
TOP = .94
LAMP = (-1.024, -.159, 1.612)


def lettering(m, text, x, y, z, height, ink):
    """Weld and bake Blender's built-in face into the same mesh as the plate."""
    curve = bpy.data.curves.new("Letterpress", "FONT")
    curve.body, curve.resolution_u, curve.extrude = text, 3, .012
    obj = bpy.data.objects.new("Index", curve)
    bpy.context.collection.objects.link(obj)
    source = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    bm = bmesh.new()
    bm.from_mesh(source.to_mesh())
    source.to_mesh_clear()
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.00001)
    bm.verts.index_update()
    xs, zs, _ = zip(*(v.co for v in bm.verts))
    cx, cz = (min(xs)+max(xs))/2, (min(zs)+max(zs))/2
    scale = height/(max(zs)-min(zs))
    # Viewed from -Y in UE, screen right is local -X.
    points = [(x-(a-cx)*scale, y-.0006-b*.09, z+(c-cz)*scale)
              for a,c,b in (v.co for v in bm.verts)]
    m._surface(ink, points, [tuple(v.index for v in f.verts) for f in bm.faces], smooth=False)
    bm.free()
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve)


def stud(m, x, y, z, r=.007, finish="steel"):
    m.rod((x,y+.003,z), (x,y-.004,z), r, finish, r2=r*.84, n=8)


def handle(m, x, y, z, w):
    for side in (-1,1):
        m.rod((x+side*w,y+.002,z),(x+side*w,y-.013,z),.019,"gunmetal",n=10)
    m.tube([(x+u,y-v,z) for u,v in (
        (-w,0),(-w,.027),(-w+.005,.035),(-w+.014,.039),
        (w-.014,.039),(w-.005,.035),(w,.027),(w,0))],.009,"steel",n=8)


def tab(m, x, y, z, color, number=None):
    m.box((x,y-.005,z),(.165,.012,.064),"gunmetal",.002)
    m.box((x,y-.012,z),(.142,.004,.045),"reflect")
    m.box((x-.059,y-.015,z),(.021,.003,.043),color)
    if number:
        lettering(m,number,x+.011,y-.014,z,.027,"black")
    else:
        for k,w in enumerate((.085,.069,.035)):
            m.box((x-.035+w/2,y-.015,z+.011-.011*k),(w,.003,.003),"trim")


def files(m):
    # Two deep incident pedestals enclose a chest of shallow plan drawers.
    m.box((0,0,.052),(3.306,.935,.104),"rubber",.011)
    m.box((0,.018,.48),(3.394,.957,.796),"meg",.016)
    for x in (-1.296,0,1.296):
        width = 1.814 if x == 0 else .738
        m.box((x,-.46,.48),(width,.008,.747),"black")
        count = 5 if x == 0 else 3
        for j in range(count):
            h = .739/count
            z = .1105+h*(j+.5)
            m.box((x,-.469,z),(width-.012,.038,h-.01),"meg",.005)
            m.box((x,-.489,z+h*.5-.017),(width-.048,.004,.008),"meg_trim")
            code = ("red","meg_trim","khaki","neutral_trim","rust")[j]
            if x:
                side = "A" if x < 0 else "B"
                tab(m,x,-.488,z+.043,code,f"{side}-{3-j:02}")
                handle(m,x,-.488,z-.039,.105)
                stud(m,x+.283,-.49,z+.046,.015)
                m.box((x+.283,-.495,z+.046),(.004,.003,.015),"black")
            else:
                tab(m,x,-.488,z,code)
                for p in (-.53,.53):
                    handle(m,p,-.488,z,.091)
    for x in (-1.68,-.918,.918,1.68):
        m.box((x,-.461,.48),(.023,.034,.759),"gunmetal",.004)
    m.box((0,0,.871),(3.439,.999,.036),"gunmetal",.006)
    m.box((0,0,.91),(3.48,1.022,.06),"neutral_trim",.012)
    m.box((0,-.511,.91),(3.449,.008,.025),"leather",.003)
    for j in range(42):
        length = .011 if j%5 else .023
        m.box((-.849+.04*j,-.49+length/2,.9406),(.002,length,.0015),"gunmetal")
    for x in (-1.603,.677):
        m.box((x,.427,1.044),(.053,.076,.218),"gunmetal",.006)
        m.box((x,.397,.953),(.151,.167,.026),"steel",.003)
        for offset in (-.054,.054):
            m.rod((x+offset,.342,.962),(x+offset,.342,.975),.011,"gunmetal",n=6)


def _thread(m, path, y, color):
    for i,(x,z) in enumerate(path):
        m.rod((x,.389,z),(x,y-.008,z),.005,"steel",n=8)
        m.ell((x,y-.009,z),(.016,.013,.016),color,n=10)
        if i:
            a,b = path[i-1]
            sag = .014*abs(x-a)
            m.tube([(a+(x-a)*t,y,z*t+b*(1-t)-4*sag*t*(1-t))
                    for t in (k/8 for k in range(9))],.0044,color,n=6)


def survey(m):
    # Pinned sheet on a portable cork-backed drafting frame, not a HUD minimap.
    x, z = -.462, 1.833
    m.box((x,.472,z),(2.434,.128,1.562),"gunmetal",.015)
    m.box((x,.406,z),(2.385,.021,1.512),"khaki",.005)
    for s in (-1,1):
        m.box((x,.392,z+.756*s),(2.417,.032,.033),"steel",.004)
        m.box((x+1.192*s,.392,z),(.033,.032,1.477),"steel",.004)
        for d in (-1,1):
            stud(m,x+1.192*s,.375,z+.755*d,.008,"gunmetal")
    m.box((x,.391,z),(2.202,.013,1.331),"reflect")
    for j in range(21):
        m.box((x+(j-10)*.10,.384,z),(.002,.002,1.183),"neutral_trim")
    for j in range(13):
        m.box((x,.3835,z+(j-6)*.098),(2.025,.0036,.002),"neutral_trim")
    # Uneven wings, service cores and returns. The two strings are physical
    # samples spanning the plan, separated in depth at every crossing.
    rng = Random(802)
    wings = {}
    for row in range(5):
        for col in range(7):
            if (row==4 and col<3) or (row==0 and col>2) or (row,col) in (
                    (3,4),(1,2),(2,0),(1,4),(3,6)):
                continue
            cx = -1.359+.299*col+rng.uniform(-.017,.017)
            cz = 1.35+.239*row+rng.uniform(-.019,.019)
            a,b = rng.uniform(.082,.127),rng.uniform(.059,.092)
            wings[row,col] = cx,cz
            m.box((cx,.3825,cz),(a*2,.005,b*2),"neutral")
            m.box((cx,.379,cz),(a*2-.015,.004,b*2-.014),
                  "neutral_trim" if (row+col)%5==0 else "white")
            split = cx+rng.uniform(-.048,.044)
            m.box((split,.376,cz+.017),(.007,.004,b*2-.041),"trim")
            m.box(((cx+a+split)/2,.374,cz+.016),(cx+a-split,.004,.006),"trim")
            if col%2:
                m.box((cx-a+.023,.375,cz-.024),(.028,.006,.051),"neutral")
    for (r,c),(cx,cz) in wings.items():
        if (r,c-1) in wings:
            a,b = wings[r,c-1]
            m.box(((a+cx)/2,.376,(b+cz)/2),(cx-a-.091,.019,.027),"gunmetal")
            m.box(((a+cx)/2,.367,(b+cz)/2),(cx-a-.082,.004,.014),"reflect")
        if (r-1,c) in wings and (r+c)%3 != 1:
            a,b = wings[r-1,c]
            m.box(((a+cx)/2,.374,(b+cz)/2),(.027,.022,cz-b-.055),"gunmetal")
            m.box(((a+cx)/2,.365,(b+cz)/2),(.014,.006,cz-b-.041),"reflect")
    m.box((-1.059,.377,2.334),(.852,.017,.176),"meg")
    lettering(m,"FIELD SURVEY  /  07",-1.059,.3685,2.352,.049,"white")
    m.box((-1.059,.366,2.288),(.778,.006,.007),"meg_trim")
    m.box((.375,.377,1.34),(.457,.018,.16),"white")
    for i,color in enumerate(("red","clippers_trim")):
        h = 1.375-i*.066
        m.box((.222,.364,h),(.097,.009,.010),color)
        lettering(m,("A-06","B-12")[i],.417,.368,h,.03,"gunmetal")
    for a in (-1.515,.593):
        for b in (1.203,2.458):
            stud(m,a,.382,b,.014,"brass")
    _thread(m,[(-1.407,1.526),(-1.258,1.933),(-.864,2.055),(-.643,1.791),
               (-.363,1.806),(-.229,2.17),(.166,2.099),(.498,2.357)],.347,"red")
    _thread(m,[(-1.416,1.796),(-1.08,1.648),(-.927,1.408),(-.625,1.432),
               (-.292,1.961),(.036,1.63),(.352,1.623),(.514,1.945)],.317,"clippers_trim")
    # A couple of clipped incident cards at the foot of the board.
    for i,a in enumerate((-.302,-.047)):
        m.box((a,.381,1.216),(.216,.012,.262),"white")
        m.box((a,.37,1.292),(.178,.012,.037),("bntg","rust")[i])
        for j in range(5):
            w = rng.uniform(.076,.176)
            m.box((a-.087+w/2,.373,1.244-j*.024),(w,.006,.005),"neutral")
        m.box((a,.362,1.335),(.079,.029,.026),"gunmetal",.004)
        m.tube([(a+p,.366,1.335+b) for p,b in
                ((-.022,0),(-.029,.056),(-.021,.066),(.021,.066),(.029,.056),(.022,0))],
               .003,"steel",n=6)


def archive(m):
    # Shelf of returned reports. Upright tabs step up under the top label.
    m.box((1.248,.47,1.52),(.85,.069,1.16),"meg",.008)
    for s in (-1,1):
        m.box((1.248+s*.408,.302,1.52),(.034,.381,1.16),"meg",.005)
    for z in (.963,1.453,1.908,2.086):
        m.box((1.248,.294,z),(.842,.385,.034),"meg",.006)
    m.box((1.248,.121,1.997),(.804,.043,.147),"gunmetal",.004)
    lettering(m,"INCIDENTS",1.248,.0995,1.997,.055,"reflect")
    for i in range(7):
        x = .926+i*.102
        h = (.382,.374,.361,.366,.381,.382,.372)[i]
        y = .124 if i!=2 else .092
        m.box((x,y+.154,1.469+h/2),(.095,.308,h),("bntg","meg","fabric")[i//3],.005)
        m.box((x,y-.001,1.72),(.069,.005,.169),"reflect")
        m.box((x,y-.005,1.784),(.067,.004,.027),("rust","meg_trim","khaki")[i%3])
        for j in range(3):
            m.box((x,y-.005,1.739-j*.016),(.048,.004,.004),"neutral")
        stud(m,x,y-.001,1.56,.019)
        stud(m,x,y-.006,1.56,.014,"black")
    for i in range(3):
        z = 1.024+.128*i
        m.box((1.247,.294,z),(.728,.317,.08),"canvas",.008)
        m.box((1.247,.288,z+.05),(.737,.33,.027),"khaki",.003)
        tab(m,1.246,.135,z,"meg_trim")
    # Hollow plan rolls in the top trough, cinched with canvas straps.
    for i,(a,h) in enumerate(((1.032,2.203),(1.238,2.203),(1.444,2.203),
                              (1.135,2.374),(1.341,2.374))):
        front = .024+.022*i
        points, faces = [], []
        for k,(b,r) in enumerate(((front,.10),(.404,.10),(.404,.043),(front,.043))):
            for j in range(24):
                theta = j*tau/24
                points.append((a+r*cos(theta),b,h+r*sin(theta)))
                p,q = 24*k+j,24*k+(j+1)%24
                faces.append((p,q,(q+24)%96,(p+24)%96))
        m._surface("reflect" if i%2 else "khaki",points,faces)
        band = .201+.018*i
        m.rod((a,band,h),(a,band+.044,h),.103,"fabric",n=24)
        m.tube([(a+r*cos(t),front-.001,h+r*sin(t)) for r,t in
                ((.046+.05*j/68,3*tau*j/68) for j in range(69))],.002,"neutral_trim",n=5)
    for a in (.859,1.618):
        m.box((a,.263,2.177),(.053,.286,.151),"meg",.005)


def scanner(m):
    # Matching twins: one scanner in its boot and one empty contact cradle.
    m.box((.946,-.228,1.002),(.663,.366,.124),"gunmetal",.024)
    m.box((.946,-.412,1.006),(.548,.015,.065),"neutral",.006)
    lettering(m,"ES-9",.74,-.4195,1.005,.026,"reflect")
    for j in range(12):
        m.box((.88+j*.023,-.421,1.006),(.011,.006,.033),"black")
    for x in (.8,1.092):
        m.box((x,-.204,1.068),(.254,.225,.029),"rubber",.01)
        for s in (-1,1):
            m.box((x+s*.112,-.204,1.109),(.027,.169,.088),"meg",.012)
        for s in range(5):
            m.box((x-.046+.023*s,-.187,1.087),(.012,.054,.013),"brass",.003)
        m.box((x,-.119,1.13),(.202,.037,.123),"fabric",.009)
    x = .8
    m.box((x,-.211,1.238),(.166,.09,.31),"canvas",.019)
    for s in (-1,1):
        a = x+s*.085
        m.box((a,-.211,1.237),(.026,.102,.296),"rubber",.01)
        for i in range(6):
            m.box((a,-.212,1.16+.017*i),(.031,.108,.008),"gunmetal")
    m.box((x,-.262,1.302),(.151,.021,.122),"gunmetal",.007)
    m.box((x,-.274,1.307),(.131,.006,.086),"glass",.002)
    for j in range(12):
        h = .011+.028*abs(sin(1.7*j))*sin(j*.28)
        m.box((x-.051+.009*j,-.278,1.274+h/2),(.005,.003,h),"meg_trim")
    for j in range(3):
        a = x-.048+.048*j
        stud(m,a,-.258,1.207,.019)
        stud(m,a,-.264,1.207,.015,"red" if j==2 else "rubber")
        m.box((a,-.269,1.214),(.002,.003,.01),"white")
    for j in range(4):
        m.box((x,-.257,1.13+.012*j),(.086,.005,.005),"gunmetal")
    m.rod((.749,-.216,1.374),(.749,-.216,1.405),.018,"brass")
    m.rod((.749,-.216,1.402),(.749,-.216,1.545),.012,"rubber",r2=.005)
    m.rod((.842,-.21,1.389),(.842,-.21,1.42),.021,"gunmetal")
    # Cloth-covered lead wound across the bench to a mechanical test meter.
    m.box((1.472,-.163,1.091),(.308,.238,.302),"meg",.021)
    m.box((1.472,-.284,1.155),(.262,.024,.128),"black",.007)
    m.box((1.472,-.297,1.154),(.239,.004,.106),"reflect")
    for i in range(17):
        a = (i-8)*.104
        r = .115 if i%4 else .107
        m.rod((1.472+r*sin(a),-.300,1.066+r*cos(a)),
              (1.472+.125*sin(a),-.300,1.066+.125*cos(a)),.002,"black",n=5)
    m.rod((1.472,-.304,1.112),(1.521,-.304,1.17),.0025,"red",n=6)
    stud(m,1.472,-.301,1.114,.011,"gunmetal")
    for a in (1.38,1.47,1.56):
        stud(m,a,-.284,1.023,.024,"rubber")
    coil = [(1.25,-.36,.997),(1.304,-.414,.99)]
    coil.extend((1.316+i*.00146,-.415+.021*cos(tau*i/9),.97+.021*sin(tau*i/9))
                for i in range(109))
    m.tube(coil+[(1.518,-.405,.98),(1.56,-.352,1.015),(1.56,-.282,1.023)],
           .005,"rubber",n=6)


def drafting(m):
    m.box((-.224,-.086,.945),(1.173,.678,.01),"fabric",.004)
    m.box((-.239,-.092,.952),(.932,.559,.005),"reflect",.001,rot=(0,0,-4))
    for i in range(9):
        x = -.574+.081*i
        m.box((x,-.081,.955),(.003,.36,.0018),"neutral_trim")
    for i in range(5):
        m.box((-.25,-.239+.081*i,.9556),(.681,.003,.003),"neutral_trim")
    m.box((-.178,-.19,.959),(.859,.068,.010),"khaki",.002,rot=(0,0,-13))
    m.rod((-.589,.028,.959),(-.349,.091,.959),.006,"rust",n=6)
    m.rod((-.349,.091,.959),(-.334,.095,.959),.006,"khaki",r2=.001,n=8)
    # Weighted spring arm and pressed metal reflector.
    m.rod((-1.439,.115,TOP),(-1.439,.115,.984),.151,"fabric",r2=.127,n=32)
    m.rod((-1.439,.115,.978),(-1.439,.115,1.065),.046,"brass")
    joints = [Vector((-1.439,.115,1.059)),Vector((-1.551,.083,1.715)),
              Vector((-1.024,-.159,1.822))]
    for a,b in zip(joints,joints[1:]):
        d = (b-a).cross(Vector((0,1,0))).normalized()
        for s in (-1,1):
            m.rod(a+s*.029*d,b+s*.029*d,.012,"fabric",n=10)
        m.rod(a.lerp(b,.54)-d*.029,a.lerp(b,.54)+d*.029,.007,"steel",n=8)
        m.tube([a.lerp(b,.54*i/100)+d*(.009*cos(i))+
                Vector((0,.009*sin(i),0)) for i in range(101)],.002,"steel",n=5)
    for p in joints:
        d = Vector((0,.041,0))
        m.rod(p-d,p+d,.039,"gunmetal")
        m.rod(p-d*1.16,p+d*1.16,.019,"brass",n=6)
    x,y,z = LAMP
    m.rod((x,y,z+.072),(x,y,1.822),.038,"neutral")
    m.rod((x,y,1.778),(x,y,1.794),.055,"brass",n=24)
    m.ell((x,y,z+.064),(.048,.048,.062),"white",n=16)
    profile = [(1.786,.048),(1.782,.071),(1.759,.094),(1.684,.143),
               (1.651,.176),(1.633,.181),(1.626,.184),(1.62,.181),
               (1.62,.175),(1.645,.168),(1.678,.138),(1.759,.085),(1.78,.043)]
    n = 36
    points = [(x+r*cos(i*tau/n), y+r*sin(i*tau/n), a) for a,r in profile for i in range(n)]
    faces = []
    for k in range(len(profile)):
        for i in range(n):
            a,b = k*n+i,k*n+(i+1)%n
            faces.append((a,b,(b+n)%len(points),(a+n)%len(points)))
    m._surface("meg",points,faces)
    m.tube([(-1.461,.225,.947),(-1.492,.315,.947),(-1.527,.376,.95),
            (-1.6,.381,1.013),(-1.601,.403,1.077)],.006,"rubber",n=8)


def build():
    m = Model()
    for make in (files, survey, archive, scanner, drafting):
        make(m)
    # Drawer pulls lead the top edge slightly. Centre on the true footprint.
    cy = (min(v.co.y for v in m.bm.verts)+max(v.co.y for v in m.bm.verts))/2
    for v in m.bm.verts:
        v.co.y -= cy
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = build()
    axes = list(zip(*(v.co for v in model.bm.verts)))
    bounds = [(min(axis),max(axis)) for axis in axes]
    print("HubArchive UE bounds in metres",bounds)
    for (lo,hi),limit in zip(bounds[:2],(1.8,.56)):
        if max(abs(lo),abs(hi)) > limit:
            raise ValueError(bounds)
    if bounds[2][0] != 0 or bounds[2][1] > 3.75:
        raise ValueError(bounds)
    source = ast.parse((ROOT/"scripts/unreal_expedition_models.py").read_text(encoding="utf8"))
    finishes = next(ast.literal_eval(a.value) for a in source.body if isinstance(a,ast.Assign)
                    and any(getattr(t,"id",None) == "FINISHES" for t in a.targets))
    for slot in model.slots:
        if slot not in finishes or not (ROOT/f"Content/Expedition/Models/M_Field_{slot}.uasset").is_file():
            raise ValueError("Missing field finish: "+slot)
    model.export(NAME)
