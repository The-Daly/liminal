"""Original nonfunctional store-display art. +X nose, hero side -Y.

Run py -3.13 -B scripts/model_display_carbine.py. All four meshes use one
illustration origin. Use either optic, with or without the side light.
"""

from math import copysign, cos, sin, tau
from random import Random

from expedition_mesh import Model, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _cut_shell(m, shell, vents, finish, count, shape):
    """Transfer an isolated Blender cut only if each opening survives as a tunnel."""
    import bmesh
    objects = []
    try:
        for source in (shell, vents):
            data = bpy.data.meshes.new("VentPreview")
            bmesh.ops.recalc_face_normals(source.bm,faces=list(source.bm.faces))
            source.bm.to_mesh(data)
            obj = bpy.data.objects.new("VentPreview",data)
            objects.append(obj)
            bpy.context.collection.objects.link(obj)
        cut = objects[0].modifiers.new("Recesses","BOOLEAN")
        cut.operation, cut.solver, cut.object = "DIFFERENCE","EXACT",objects[1]
        evaluated = objects[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = evaluated.data
        if len(mesh.vertices) - len(mesh.edges) + len(mesh.polygons) != 2 - 2*count:
            raise ValueError(f"Expected {count} open vents on {shape}")
        m._surface(finish,[v.co.copy() for v in mesh.vertices],
                   [tuple(p.vertices) for p in mesh.polygons],smooth=False)
    finally:
        for obj in objects:
            data = obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.meshes.remove(data)


def _profile(m, outline, y, width, color, bevel=0):
    """Rolled edge on a closed side silhouette."""
    n = len(outline)
    verts = [(x, v, z) for v in (y-width/2, y+width/2) for x,z in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i,j,j+n,i+n))
    m._surface(color, verts, faces, bevel, False)


def _skin(m, sections, color, upright=False, power=.57, n=28):
    """Vary the squareness of each cast or moulded silhouette."""
    verts, faces = [], []
    for x,y,z,a,b in sections:
        start = len(verts)
        for i in range(n):
            t = tau*i/n
            u = a*copysign(abs(cos(t))**power, cos(t))
            v = b*copysign(abs(sin(t))**power, sin(t))
            verts.append((x+u,y+v,z) if upright else (x,y+u,z+v))
            if start:
                p, q = start+i, start+(i+1)%n
                faces.append((p-n,q-n,q,p))
    faces.extend([tuple(reversed(range(n))),tuple(range(start,start+n))])
    m._surface(color, verts, faces)


def _round(m, xz, finish, y=0, z=0, n=28):
    m.loft([(x,y,z,r,r) for x,r in xz], finish, axis="x", n=n)


def _stud(m,x,y,z,r=3):
    s = 1 if y > 0 else -1
    m.rod((x,y-s,z),(x,y+s,z),r,"black",n=16)
    m.rod((x,y+.9*s,z),(x,y+1.6*s,z),r*.78,"steel",r2=r*.67,n=12)
    m.rod((x,y+1.5*s,z),(x,y+1.72*s,z),r*.38,"black",n=6)


def _stamp(m, x,y,z):
    for i in range(3):
        m.box((x+4*i,y,z),(2.5,.4,8),"patch" if i!=2 else "reflect",rot=(0,22,0))


def _stock(m):
    _round(m,[(-313,15),(-304,17),(-162,17),(-156,20),(-141,20)],"gunmetal")
    for x in (-174,-165):
        _round(m,[(x,17),(x+1,20),(x+6,20),(x+7,17)],"black")
    _skin(m,[(-432,0,-2,18,23),(-422,0,-1,24,25),(-386,0,0,28,25),
             (-317,0,0,26,23),(-278,0,-2,24,22),(-267,0,-3,20,19)],"rubber")
    _skin(m,[(-425,0,11,14,12),(-410,0,13,22,14),(-334,0,13,24,13),
             (-289,0,12,20,11),(-277,0,9,18,9)],"glove")
    _profile(m,[(-432,19),(-404,19),(-382,-26),(-402,-79),(-383,-95),
                (-386,-111),(-417,-114)],0,34,"rubber",4)
    _profile(m,[(-447,13),(-439,23),(-427,20),(-412,-114),(-425,-117),
                (-433,-111)],0,40,"sole",3.5)
    # Slim braces leave the background visible through the triangular cutout.
    _profile(m,[(-411,-100),(-314,-37),(-303,-16),(-265,-12),(-277,-39),
                (-389,-111),(-410,-111)],0,27,"rubber",3)
    _profile(m,[(-349,-21),(-324,-29),(-286,-25),(-294,-36),(-328,-41),
                (-353,-30)],0,22,"gunmetal",2)
    for s in (-1,1):
        _profile(m,[(-420,-9),(-397,-5),(-385,-19),(-405,-72),(-414,-69)],
                 s*17,3,"glove",1)
        _profile(m,[(-404,-102),(-305,-38),(-285,-39),(-390,-105)],
                 s*13.4,2,"glove",.75)
        m.box((-403,s*18.6,-37),(9,2,30),"black",.86,rot=(0,12,0))
        for i in range(9):
            m.box((-438+1.27*i,s*19.7,6-i*13),(9,1.9,3),"rubber",.6,rot=(0,6,0))
        for x in (-396,-370,-344,-318):
            m.box((x,s*26.8,-4),(18,3,3.6),"black",.88)
        _stud(m,-411,s*18,-14,4)
        _stud(m,-294,s*14,-33,4)
        _stud(m,-387,s*14,-94,5)


def _grip(m):
    _skin(m,[(-139,0,-183,20,15),(-139,0,-179,24,19),(-137,0,-171,24,20),
             (-128,0,-146,23,19),(-116,0,-113,25,19),(-108,0,-91,24,18),
             (-107,0,-76,27,16),(-115,0,-64,34,17),(-118,0,-51,33,17)],
          "rubber", True, .69)
    _skin(m,[(-140,0,-186,19,14),(-140,0,-184,24,18),(-139,0,-178,24,18)],
          "black",True)
    for s in (-1,1):
        _profile(m,[(-153,-170),(-120,-85),(-96,-93),(-123,-172)],
                 18*s,2.1,"glove",.75)
        for i in range(12):
            m.box((-111-i*2.35,s*19,-96-i*6.25),(18,1.6,2.1),"rubber",.6,
                  rot=(0,-16,0))
        _stud(m,-140,s*19,-164)
    # Broad continuous profile rather than a rectangular loop.
    _profile(m,[(-96,-55),(-81,-78),(-69,-83),(-29,-83),(-15,-78),(-7,-55),
                (1,-54),(-7,-81),(-22,-90),(-71,-90),(-90,-83),(-105,-59)],
             0,13,"gunmetal",2)
    _profile(m,[(-60,-50),(-49,-58),(-50,-67),(-44,-74),(-38,-77),(-47,-78),
                (-57,-70),(-62,-58)],0,9,"black",1.5)


def magazine(m):
    """Sealed cosmetic insert. All contours follow the same curved centreline."""
    def arc(t, across=0, side=0):
        angle = .34*t
        return (22+23*t*t+across*cos(angle), side, -74-142*t+across*sin(angle))

    def band(start, end, x, y, width, depth, finish, radius):
        # Rounded end caps, fine sampling on the long edges. The base follows
        # the tangent of the shell rather than a flat horizontal extrusion.
        outline = []
        steps = max(1, round((end-start)*9))
        for edge, indices in ((-1,range(steps+1)), (1,range(steps,-1,-1))):
            for i in indices:
                px, _, pz = arc(start+(end-start)*i/steps,x+edge*width/2)
                outline.append((px,pz))
        _profile(m,outline,y,depth,finish,radius if depth >= 3 else 0)

    band(.02,1,0,0,69,31,"gunmetal",2.3)
    band(.14,.965,0,0,71,33,"rubber",1.3)
    band(.955,.988,0,0,73,34,"steel",.5)
    band(.977,1.038,0,0,77,37,"black",1.3)
    band(1.028,1.049,0,0,74,34,"rubber",.7)
    rng = Random(623)
    for side in (-1,1):
        for x in (-31,31):
            band(.155,.95,x,side*16,4,3,"gunmetal",.82)
        for x in (-20,-7,7,20):
            band(.197,.90,x,side*16.6,9,1.4,"black",.55)
            band(.218,.88,x-1,side*17.2,5,1.5,"gunmetal",.62)
        for t in (.18,.455,.72,.923):
            band(t,t+.022,0,side*17.6,60,1.6,"rubber",.48)
        band(.47,.704,17,side*18,12,1.2,"black",.45)
        for k in range(5):
            t = .501 + k*.04
            band(t,t+.012,16,side*18.9,5 if k%2 else 8,.6,"canvas",.14)
        band(.75,.862,-10,side*18.4,30,1.4,"canvas",.5)
        for k in range(8):
            band(.769,.823 if k!=5 else .84,-21+k*3,side*19.2,
                 1.1 if k%2 else 2,.42,"rubber",.09)
        for k in range(18):
            x,y,z = arc(rng.uniform(.977,1.025),rng.uniform(-34,34),side*18.52)
            m.box((x,y,z),(rng.uniform(.5,2.8),.22,.34),"steel",rot=(0,-19,0))
        for x in (-32,32):
            for k in range(6):
                x0,y,z = arc(.22+.115*k,x,side*17.5)
                m.box((x0,y,z),(.64,.35,2.5),"steel",rot=(0,-2-2*k,0))


def _receiver(m):
    _skin(m,[(-159,0,0,18,20),(-151,0,-1,23,24),(-116,0,0,24,24),
             (-58,0,1,23,25),(51,0,1,23,25),(76,0,0,22,24),(83,0,0,19,21)],
          "gunmetal",power=.69,n=36)
    _profile(m,[(-154,3),(-131,-9),(75,-9),(68,-47),(61,-55),(60,-83),
                (-16,-91),(-24,-61),(-98,-59),(-118,-67),(-148,-52)],0,38,
             "gunmetal",3.3)
    _skin(m,[(22,0,-94,42,21),(22,0,-91,44,23),(22,0,-86,44,23),
             (24,0,-79,40,21),(28,0,-55,37,20),(30,0,-34,35,20)],
          "rubber",True,.36)
    _profile(m,[(-169,17),(-157,23),(-127,22),(-127,14),(-166,10)],
             0,58,"black",2)
    for s in (-1,1):
        m.box((-39,s*20,-20),(217,5,5),"black",1.3)
        _profile(m,[(-145,-24),(-119,-24),(-109,-31),(-91,-34),
                    (-92,-53),(-128,-52),(-145,-41)],s*19.5,4,"rubber",1.3)
        m.rod((-111,s*20,-36),(-111,s*25,-36),8,"black")
        m.box((-119,s*25,-39),(22,4,7),"gunmetal",1.85,rot=(0,-19,0))
        _stud(m,-111,s*26,-36,3.4)
        _stud(m,-138,s*22,-32,4)
        _stud(m,-74,s*19,-41,3.6)
        _stud(m,54,s*19.5,-33,4.5)
        m.box((-18,s*21,-29),(24,5,9),"rubber",2)
        for k in range(4):
            m.box((-25+k*4.6,s*24,-29),(1.6,1.4,6),"gunmetal",.4)
        _profile(m,[(-14,-46),(49,-41),(55,-74),(-9,-80)],s*20,3.7,"gunmetal",1.4)
        _stamp(m,2,s*21.9,-59)
        for i in range(3):
            m.box((20,s*21.96,-66-i*3),(32-i*6,.45,.94),"steel")
    # A sealed shadow panel and a worn, off-centre survey inventory strip.
    m.box((-27,-23,2),(108,4,22),"black",1.9)
    m.box((-27,-25,2),(99,2.5,16),"rubber",1)
    m.box((-27,-26.3,3),(84,.8,8),"gunmetal",.35)
    m.box((-106,-24,1),(30,1.6,13),"canvas",.7)
    for k in (0,2,3,5,6,8,10,11,14):
        m.box((-118+1.6*k,-25,1),(.65+.36*(k%2),.5,9),"black")
    for x in (-121,-101):
        m.rod((x,-18,-27),(x,-22,-27),1.75,"red" if x==-101 else "reflect",n=12)


def _top(m):
    m.box((62,0,26.8),(469,22,7),"rubber",1.5)
    for k in range(40):
        x = -166+k*11.67
        _profile(m,[(x-4,29),(x-4,33),(x-2,35),(x+3,35),(x+4,34),(x+4,29)],
                 0,27,"gunmetal",.55)
    for x in (-151,278):
        m.box((x,0,37),(32,34,9),"black",2)
        m.box((x-4,0,44),(33,18,7),"rubber",2)
        _stud(m,x,-16.8,38,3.7)


def _forend(m):
    _round(m,[(71,23),(80,27),(88,28),(101,28),(106,24)],"black")
    for x in (81,87,94):
        _round(m,[(x,27),(x+1,29),(x+3,29),(x+4,27)],"gunmetal")
    _skin(m,[(97,0,-2,24,25),(103,0,-2,29,28),(118,0,-2,29,28),
             (125,0,-2,27,27),(279,0,-2,27,27),(292,0,-2,28,28),
             (298,0,-2,25,25)],"glove",power=.65)
    for s in (-1,1):
        m.box((199,s*26,-2),(193,4,18),"gunmetal",1.8)
        for k in range(6):
            x = 133+k*27
            # Inlaid slot shadows with a thin upper catchlight.
            m.box((x,s*28,-2),(22,2.1,9),"black",1)
            m.box((x,s*29,1.6),(17,.5,.8),"steel",.23)
            for z in (-19,15):
                m.box((x,s*21.6,z),(20,5,9),"sole",2.2,rot=(-s*27*(1 if z>0 else -1),0,0))
        for x in (110,287):
            _stud(m,x,s*28,-2,4.2)
        m.box((200,s*17.5,-25),(183,4,5),"rubber",1.5)
    m.box((199,0,-30),(177,19,5),"black",1.25)
    for x in range(120,282,12):
        m.box((x,0,-33),(8,24,5),"rubber",.8)
    _round(m,[(294,18),(302,19),(307,14),(315,12),(380,12),(386,10),
              (397,10),(399,14),(404,14)],"gunmetal")
    _round(m,[(398,13),(402,16),(441,16),(446,14)],"rubber")
    for x in (312,320,374,404,413):
        r = 17 if x>400 else 13
        _round(m,[(x,r-1),(x+1,r),(x+3,r),(x+4,r-1)],"black")
    # Opaque end cap and painted flutes. There is no bore or interior.
    _round(m,[(445,12),(446.6,12)],"black")
    for k in range(8):
        a = k*tau/8
        m.box((430,15.7*cos(a),15.7*sin(a)),(22,1.4,5),"black",.61,rot=(45*k,0,0))


def carbine(m):
    _stock(m)
    _receiver(m)
    _grip(m)
    _forend(m)
    _top(m)
    # Project fine chips onto the visible skin rather than a flat decal plane.
    surface = BVHTree.FromBMesh(m.bm)
    rng = Random(817)
    for a,b,z in ((-151,66,-19),(-60,13,9),(-12,58,-89),
                  (118,278,-9),(-396,-387,-101)):
        for _ in range(12):
            x = rng.uniform(a,b)
            hit, _, _, _ = surface.ray_cast((x,-45,z+rng.uniform(-.68,.68)),(0,1,0))
            if hit is not None and hit.y < 0:
                m.box(hit,(rng.uniform(.8,4),.38,.43),"steel",rot=(0,rng.uniform(-24,24),0))


def _plinth(m, x, width):
    m.box((x,0,38),(width,37,11),"rubber",2)
    m.box((x,0,45),(width-4,31,7),"gunmetal",1.5)
    for s in (-1,1):
        m.box((x,s*17,35),(width-2,7,11),"gunmetal",1.5)
        _stud(m,x,s*20.5,36,4.4)


def reflex(m):
    from model_field_optics import reflex as housing
    housing(m)
    # The field version stays open. Only the display prop needs a lens face.
    _skin(m,[(-48,0,76,20.3,20.3),(-46,0,76,20.3,20.3)],"glass",power=.54,n=48)


def scope(m):
    # The world prop shares the open sight housing but has visible lens faces.
    from model_field_optics import scope as housing
    housing(m)
    _round(m,[(-172,20.3),(-170,20.3)],"glass",z=76,n=48)
    _round(m,[(82,20.3),(84,20.3)],"glass",z=76,n=48)


def field_light(m, lens="glass"):
    m.box((223,-32,-3),(68,14,23),"gunmetal",2.5)
    for x in (202,245):
        m.box((x,-40,-7),(15,20,31),"rubber",2.5)
        _stud(m,x,-49,3,3.8)
    y,z = -50,-18
    _round(m,[(159,10),(164,13),(264,13),(276,19),(305,19),
              (310,17)],"gunmetal",y,z)
    _round(m,[(153,8),(161,13),(177,14),(183,13)],"rubber",y,z)
    for x,r in ((176,14),(200,15),(244,15),(269,16),(277,19),(284,19),(300,19)):
        _round(m,[(x,r-1),(x+1,r+1),(x+4,r+1),(x+5,r-1)],"black",y,z)
    _round(m,[(308,16),(311,16),(312,15)],"steel",y,z)
    _round(m,[(311,14),(312.4,14)],"black",y,z)
    _round(m,[(312,13),(313,11),(313.7,6)],lens,y,z,n=48)
    m.rod((313.5,y,z),(313.9,y,z),3.7,"patch",n=24)
    m.box((314,y,z),(.4,4.6,4.6),"reflect",.15)
    for j in range(12):
        a = tau*j/12
        m.rod((312.45,y+13*cos(a),z+13*sin(a)),
              (313.45,y+10*cos(a),z+10*sin(a)),.38,"steel",n=6)
    # Longitudinal grip ribs follow the head and the narrower rear cap.
    for x,r,length,count in ((293.5,19,10,32),(169,13.5,10,24)):
        for j in range(count):
            a = tau*j/count
            m.box((x,y+r*cos(a),z+r*sin(a)),(length,1.2,1.65),
                  "black",rot=(360*j/count,0,0))
    _round(m,[(184,13),(185,13.6),(187,13.6),(188,13)],"steel",y,z)
    _round(m,[(146,3),(149,5),(155,6)],"rubber",y,z)
    for x in (148,151,154):
        _round(m,[(x,5),(x+.5,5.7),(x+1,5)],"black",y,z,n=16)
    _stamp(m,217,-63,-18)
    m.box((136,-30,0),(43,7,15),"rubber",2.6)
    for i in range(6):
        m.box((121+i*5,-34,0),(2,2,9),"gunmetal",.7)
    for x in (118,154):
        _stud(m,x,-33,0,2)
    cable = [Vector(p) for p in [(155,y,z),(145,-50,-18),(137,-48,-22),
             (129,-45,-27),(118,-42,-27),(109,-40,-22),(107,-37,-13),
             (110,-33,-5),(118,-31,0)]]
    # Corner cutting preserves the plug endpoints and removes faceted bends.
    for _ in range(2):
        cable = [cable[0], *(a.lerp(b,t) for a,b in zip(cable,cable[1:])
                             for t in (.25,.75)), cable[-1]]
    m.tube(cable,2.3,"sole",n=12)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, draw in (("DisplayCarbine", carbine), ("SurveyMagazine", magazine), ("Reflex", reflex),
                       ("Scope", scope), ("FieldLight", field_light)):
        mesh = Model()
        draw(mesh)
        for vertex in mesh.bm.verts:
            vertex.co *= .001
        mesh.export("SM_LD_"+name)
