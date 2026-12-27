"""Original editable inventory miniatures. py -3.13 -B scripts/model_pack_studies.py [keys...]"""
import math
from math import sin, cos, pi, tau
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Saved" / "PackStudies"
sys.path.insert(0, str(ROOT / "Saved" / "ModelTools"))
import bpy as b
from mathutils import Vector


def finish(name, rgb, metal=0, rough=.68, grain=100):
    mat = b.data.materials.new(name)
    if not mat.use_nodes:
        mat.use_nodes = True
    tree = mat.node_tree
    node = tree.nodes.new
    link = tree.links.new
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metal
    coord = node("ShaderNodeTexCoord")
    coord.location = (-1120, 60)
    def noise(scale, y):
        tex = node("ShaderNodeTexNoise")
        tex.location = (-890,y)
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 4.
        link(coord.outputs["Object"], tex.inputs["Vector"])
        return tex.outputs["Fac"]
    ramp = node("ShaderNodeValToRGB")
    ramp.location = (-530,300)
    for pin, pos, factor in zip(ramp.color_ramp.elements, (.26,.74), (.38,1.45)):
        pin.position = pos
        pin.color = (*[v*factor for v in rgb],1.)
    link(noise(4,300),ramp.inputs[0])
    link(ramp.outputs[0],shader.inputs["Base Color"])
    bump = node("ShaderNodeBump")
    bump.location = (-495,-130)
    bump.inputs["Strength"].default_value = .29 if metal else .52
    bump.inputs["Distance"].default_value = .002 if metal else .005
    link(noise(grain,-130),bump.inputs["Height"])
    link(bump.outputs[0],shader.inputs["Normal"])
    mat.diffuse_color = (*rgb,1)
    return mat


def palette():
    global black, rubber, iron, silver, brass, paper, leather, canvas, red, blue
    black = finish("Parkerized steel",(.036,.044,.044),.68,.36)
    rubber = finish("Charcoal rubber",(.018,.019,.016),0,.53)
    iron = finish("Blued steel",(.12,.14,.15),.88,.36)
    silver = finish("Nickel",(.46,.46,.41),.94,.24)
    brass = finish("Tarnished brass",(.57,.32,.092),.83,.32)
    paper = finish("Aged cream",(.79,.65,.40))
    leather = finish("Oiled hide",(.19,.076,.031),0,.47)
    canvas = finish("Khaki",(.32,.246,.129))
    red = finish("Oxblood lacquer",(.44,.044,.014),.15,.45)
    blue = finish("Petrol enamel",(.044,.175,.201),.19,.38)


def obj(data, mat, p=(0,0,0), rot=(0,0,0)):
    ob = b.data.objects.new(data.name, data)
    b.context.collection.objects.link(ob)
    ob.location = p
    ob.rotation_euler = rot
    if mat:
        data.materials.append(mat)
    return ob


def mesh(verts, faces, mat, p, name):
    data = b.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    return obj(data,mat,p)


def box(p, size, mat, r=.012, rot=(0,0,0)):
    verts = [tuple(s*(1 if i & bit else -1)/2 for bit,s in zip((1,2,4),size)) for i in range(8)]
    ob = mesh(verts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],mat,p,"Panel")
    ob.rotation_euler = rot
    if r:
        mod = ob.modifiers.new("Rolled edge","BEVEL")
        mod.width = min(r,min(size)*.47)
        mod.segments = 4
        mod.harden_normals = True
    return ob


def line(points, radius, mat, loop=False, smooth=True):
    data = b.data.curves.new("Binding","CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 2
    data.resolution_u = 5
    sp = data.splines.new("NURBS" if smooth else "POLY")
    sp.points.add(len(points)-1)
    for pt,v in zip(sp.points,points):
        pt.co = (*v,1.)
    sp.order_u = min(3,len(points))
    sp.use_cyclic_u = loop
    sp.use_endpoint_u = not loop
    return obj(data, mat)


def loft(p, rings, mat, power=1., crinkle=0., n=56):
    verts, faces = [], []
    def signed(x):
        return math.copysign(abs(x)**power,x)
    for i,(z,w,d) in enumerate(rings):
        for j in range(n):
            t = tau*j/n
            q = crinkle*(.008*sin(8*t+z*5)+.006*sin(47*z+3*sin(5*t))+.004*cos(t*19-z*3))
            verts.append(((w+q)*signed(cos(t)),(d+q)*signed(sin(t)),z+q*.35))
            if i:
                a = (i-1)*n+j
                c = (i-1)*n+(j+1)%n
                faces.append((a,c,c+n,a+n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
    ob = mesh(verts,faces,mat,p,"Tailored shell" if crinkle else "Turned body")
    for f in ob.data.polygons:
        f.use_smooth = len(f.vertices)==4
    return ob


def cyl(p,r,h,mat,rot=(0,0,0),n=48):
    e = min(.005,r*.1,h*.2)
    ob = loft(p,[(z,a,a) for z,a in ((-h/2,r-e),(-h/2+e,r),(h/2-e,r),(h/2,r-e))],mat,n=n)
    ob.rotation_euler = rot
    return ob


def text(p, words, size, mat, rot=(pi/2,0,0)):
    data = b.data.curves.new("Stamp","FONT")
    data.body = words
    data.align_x = data.align_y = "CENTER"
    data.size = size
    data.extrude = .00065
    obj(data,mat,p,rot)


def wrap(x, radius, z, word, size, ink):
    for i,ch in enumerate(word):
        a = .29+(i-(len(word)-1)/2)*size*.71/radius
        text((x+radius*sin(a),-radius*cos(a),z),ch,size,ink,(pi/2,0,a))


def pouch(p,w,d,h,mat,edging,scale=1):
    x,y,z = p
    rings = []
    for i in range(35):
        t = i/34
        taper = .69+.31*(sin(t*pi)**.28)
        rings.append(((t-.5)*h,w/2*taper,d/2*taper))
    loft(p,rings,mat,.42,scale)
    for side in (-1,1):
        path = [(x+side*rx*.83,y-ry*.90,z+a) for a,rx,ry in rings[1:-1:2]]
        line(path,.008,edging)
    for level in (-.405,.405):
        line([(x+w*t,y-d*(.45-.17*(2*t)**6),z+h*level) for t in (-.43,-.32,0,.32,.43)],.008,edging)


def pack(key):
    tactical, scout = key=="Patrol", key=="Scout"
    shell = finish("Stonewashed cotton",dict(Patrol=(.118,.15,.069), Worker=(.081,.14,.155),
                                              Scout=(.38,.268,.125))[key],grain=155)
    edge = finish("Webbing",dict(Patrol=(.061,.074,.042),Worker=(.043,.064,.064),
                                  Scout=(.116,.069,.032))[key],grain=135)
    h = 1.18 if tactical else .95 if scout else 1.06
    pouch((0,0,0),.85,.475,h,shell,edge,1.45)
    pouch((0,.198,-.03),.74,.24,h*.87,edge,rubber)
    for side in (-1,1):
        x = side*.235
        line([(x,.15,h*.39),(x,.4,h*.58),(x,.52,.09),(x,.47,-.26),(side*.36,.15,-.39)],.053,edge)
        if not scout:
            pouch((side*.413,-.024,-.175),.192,.34,.50,shell,edge,.64)
            box((side*.495,-.018,-.11),(.04,.32,.053),edge)
            box((side*.496,-.02,-.105),(.055,.077,.066),black)
        for level in (.17,.305):
            box((side*.417,0,level),(.027,.327,.038),edge)
            box((side*.43,-.07,level),(.018,.075,.054),black)
    line([(-.142,0,h*.43),(-.157,.03,h*.61),(0,.055,h*.655),(.157,.03,h*.61),(.142,0,h*.43)],.026,edge)
    pouch((0,-.238,-.132),.704,.252,.657 if tactical else .55,shell,edge,.78)
    pouch((0,-.144,h*.317),.794,.395,.32,shell if not scout else canvas,edge,.9)
    if scout:
        line([(-.36,-.18,.441),(-.26,-.187,.48),(0,-.22,.477),(.3,-.192,.472),
              (.43,-.196,.423),(.456,-.195,.17),(.465,-.19,.09)],.009,leather)
        cyl((.46,-.19,.097),.022,.057,brass)
    else:
        for x in (-.356,.356):
            line([(x,-.266,-.421),(x,-.33,-.36),(x,-.336,.12),(x,-.27,.169)],.014,edge)
            line([(x,-.324,.066),(x+.035,-.378,.045),(x+.016,-.39,-.032),
                  (x-.018,-.387,.049),(x,-.324,.066)],.007,brass)
    line([(-.32,-.304,.3),(-.235,-.354,.302),(.235,-.354,.302),(.32,-.304,.3)],.011,rubber)
    line([(.183,-.349,.303),(.212,-.37,.248),(.24,-.38,.226)],.008,brass)
    if tactical:
        for z in (-.32,-.217,-.114,.0):
            for j in range(6):
                x = (j-2.5)*.096
                box((x,-.363+.011*(abs(x)/.24)**4,z),(.093,.034,.054),edge,.009)
                box((x+.039,-.381+.011*(abs(x)/.24)**4,z),(.005,.003,.046),shell,.001)
    else:
        for x in (-.178,.178):
            box((x,-.345,-.219),(.3,.09,.268),shell,.04)
            box((x,-.396,-.142),(.297,.039,.119),edge)
            cyl((x,-.421,-.16),.019,.02,brass,(pi/2,0,0))
    for side in (-1,1):
        x = side*.247
        y = -.392 if tactical else -.37
        strap = leather if scout else edge
        box((x,y,.172),(.063,.027,.387),strap,rot=(.137,0,0))
        for i in range(14):
            box((x+.021,y-.016-i*.003,.052+i*.021),(.003,.003,.011),canvas,.001)
        box((x,y-.012,.088),(.092,.04,.115),black)
        box((x,y-.037,.088),(.057,.018,.093),iron)
        box((x,y-.049,.091),(.044,.012,.042),rubber)
        line([(x,y,.04),(x,y-.053,-.053),(x+side*.046,y-.034,-.093)],.012,strap)
    box((0,-.346,h*.317+.036),(.295,.024,.094),edge)
    text((0,-.361,h*.317+.036),dict(Patrol="M.E.G.   06",Worker="B N T G",Scout="C / 14")[key],.05,paper)
    if tactical:
        cyl((0,0,-.54),.121,.841,edge,(0,pi/2,0))
        for x in (-.253,.253):
            cyl((x,0,-.54),.127,.054,rubber,(0,pi/2,0))


def water():
    enamel = finish("Weathered bottle",(.25,.34,.292),.44,.36)
    rings = [(-.61,.219),(-.595,.249),(-.55,.252),(-.53,.239),(-.505,.242),
             (-.48,.251),(-.451,.244),(-.38,.239),(-.33,.238),(.244,.238),
             (.27,.245),(.285,.249),(.306,.239),(.348,.221),(.385,.186),
             (.424,.134),(.458,.113),(.492,.113),(.498,.129),(.512,.129)]
    loft((0,0,0),[(z,r,r) for z,r in rings],enamel)
    cyl((0,0,.573),.139,.139,blue)
    for i in range(36):
        a = i*tau/36
        cyl((.138*cos(a),.138*sin(a),.575),.006,.098,iron,n=10)
    for z in (.485,.642,-.578):
        cyl((0,0,z),.25 if z<0 else .14,.015,silver)
    cyl((0,0,-.061),.241,.567,paper)
    for z,h in ((.165,.093),(-.263,.118),(-.186,.01),(.095,.01)):
        cyl((0,0,z),.243,h,blue)
    for z,word,size,ink in ((.167,"RESERVE",.055,paper),(.039,"ALMOND",.072,blue),
                            (-.045,"WATER",.08,blue),(-.128,"PURIFIED",.037,leather),
                            (-.259,"500 ml",.05,paper)):
        wrap(0,.246,z,word,size,ink)
    line([(.1,0,.45),(.275,.005,.54),(.315,.03,.237),(.24,0,.175)],.013,leather)


def ticket():
    ochre = finish("Faded card",(.65,.28,.065))
    for i in range(6):
        box((-.017*i,.009*i,-.021*i),(1.54,.66,.019),ochre if i%2==0 else canvas,.005,
            (0,0,-.047*i))
    for y in (-.284,.284):
        box((0,y,.012),(1.44,.018,.004),leather)
    for x in (-.714,.714):
        box((x,0,.012),(.015,.58,.004),leather)
    for i in range(16):
        cyl((.433,-.305+i*.041,.011),.011,.005,leather,n=10)
    ink = finish("Ink",(.03,.012,.005),rough=.98)
    for y,word,size in ((.195,"ORPHEUM    /    CINEMA",.068),(.023,"ADMIT ONE",.171),
                         (-.181,"STALLS     07       034169",.072)):
        text((-.14,y,.014),word,size,ink,(0,0,0))
    text((.583,0,.014),"034169",.094,red,(0,0,pi/2))
    for i in range(23):
        cyl((random.uniform(-.7,.68),random.choice([-.31,.31]),.012),
            random.uniform(.004,.014),.003,canvas,n=7)
    cyl((.319,-.176,.014),.053,.006,leather)
    cyl((.319,-.176,.018),.043,.004,rubber)


def torch():
    # Turned shells share a slightly raised diagonal for the lens view.
    axis = Vector((.918,-.29,.272)).normalized()
    rot = axis.to_track_quat("Z","Y").to_euler()
    def ring(t,r,l,mat):
        cyl(axis*t,r,l,mat,rot)
    ring(-.13,.146,1.28,black)
    ring(-.29,.169,.724,rubber)
    for i in range(29):
        ring(-.63+.024*i,.174,.009,black)
    for t in (-.739,-.678,.094,.185,.261):
        ring(t,.181,.039,iron)
    for i in range(7):
        ring(.29+i*.034,.192+.013*i,.036,black if i%2 else iron)
    ring(.601,.271,.238,black)
    for i in range(5):
        ring(.49+i*.039,.281,.013,iron)
    ring(.719,.277,.044,leather)
    ring(.741,.269,.024,silver)
    ring(.753,.239,.025,black)
    ring(.767,.212,.01,silver)
    ring(.774,.146,.011,iron)
    ring(.785,.087,.015,brass)
    ring(.797,.041,.018,paper)
    cyl((.133,-.04,.206),.06,.067,red)
    line([axis*-.72,(-.92,.18,-.12),(-1.09,.12,-.43),(-.82,-.01,-.51),axis*-.72],.014,rubber)


def scanner():
    shell = finish("Olive instrument case",(.188,.208,.12),.22,.43)
    box((0,0,0),(.676,.324,1.065),shell,.074)
    for x in (-.303,.303):
        box((x,0,-.016),(.109,.355,1.015),rubber,.048)
        for i in range(8):
            box((x,0,-.442+i*.051),(.121,.366,.024),black)
    box((0,-.172,.137),(.556,.062,.663),black,.029)
    box((0,-.212,.218),(.473,.042,.304),iron)
    crt = finish("Phosphor",(.122,.296,.208),.25,.28)
    box((0,-.231,.223),(.431,.023,.254),crt)
    text((0,-.246,.302),"SIGNAL     03",.045,rubber)
    for i in range(19):
        h = .011+.121*math.exp(-((i-12)/2.3)**2)+random.random()*.043
        box((-.18+i*.02,-.247,.117+h/2),(.014,.005,h),black)
    text((0,-.206,.412),"M.E.G.    /    ES-9",.048,paper)
    for x in (-.174,0,.174):
        cyl((x,-.216,-.068),.065,.067,iron,(pi/2,0,0))
        cyl((x,-.261,-.068),.05,.036,red if x>0 else rubber,(pi/2,0,0))
        box((x,-.281,-.044),(.008,.005,.031),paper)
    for i in range(7):
        box((0,-.168,-.268-i*.029),(.302,.012,.014),rubber)
    for x in (-.246,.246):
        for z in (.428,-.152):
            cyl((x,-.208,z),.013,.012,silver,(pi/2,0,0))
    for z,r,h,mat in ((.559,.072,.073,brass),(.718,.034,.266,rubber),(.9,.014,.26,iron)):
        cyl((-.19,0,z),r,h,mat)
    cyl((.183,0,.552),.08,.104,black)
    line([(.29,0,.439),(.532,0,.424),(.512,0,-.518),(.365,0,-.645),(.24,0,-.451)],.018,leather)


def cartridge(p, copper, sideways=None):
    # Build in rim-local space so the same illustration can lie on its side.
    parts = []
    for mat, profile in (
        (brass, ((0,.088),(.005,.095),(.025,.095),(.031,.079),(.044,.079),
                 (.057,.093),(.374,.09),(.38,.087),(.38,.081))),
        (copper, ((.377,.081),(.435,.08),(.467,.074),(.499,.063),
                  (.529,.047),(.548,.029),(.553,.015),(.553,.002)))):
        parts.append(loft(p,[(z,r,r) for z,r in profile],mat,n=40))
    if sideways is not None:
        parts.append(loft(p,[(-.001,.044,.044),(0,.044,.044)],black))
        parts.append(loft(p,[(-.002,.036,.036),(-.001,.038,.038)],silver))
        for part in parts:
            part.rotation_euler = (0,pi/2,sideways)


def ammo():
    copper = finish("Aged copper",(.46,.147,.067),.78,.33)
    for x,y in ((-.29,.115),(-.078,.153),(.122,.083),(-.145,-.047)):
        cartridge((x,y,0),copper)
    cartridge((-.347,-.352,.095),copper,.29)
    cartridge((.567,-.224,.095),copper,2.07)


def ammo_carton():
    copper = finish("Copper",(.55,.185,.066),.78,.28)
    # Four by three paper tray pulled two columns out of its printed sleeve.
    box((.218,0,.015),(.887,.664,.03),canvas)
    for s in (-1,1):
        box((.218,s*.326,.157),(.89,.014,.311),paper,.004)
        box((.218+s*.438,0,.157),(.014,.644,.311),paper,.004)
    for i in range(4):
        x = .218+(i-1.5)*.214
        for j in range(3):
            cartridge((x,(j-1)*.21,.03),copper)
        if i:
            box((x-.107,0,.166),(.008,.641,.29),canvas,.002)
    for y in (-.105,.105):
        box((.218,y,.166),(.86,.008,.29),canvas,.002)
    for z in (-.011,.606):
        box((-.218,0,z),(.89,.704,.018),paper,.005)
        box((-.523,0,z+.01),(.265,.70,.004),red,.001)
    for y in (-.345,.345):
        box((-.218,y,.298),(.89,.016,.614),paper,.005)
    box((-.657,0,.298),(.013,.683,.606),canvas,.003)
    box((-.523,-.354,.298),(.265,.005,.613),red,.001)
    text((-.523,-.359,.347),"12",.201,paper)
    text((-.523,-.359,.19),"R D S",.066,paper)
    text((-.086,-.357,.341),"9 mm",.193,rubber)
    text((-.086,-.357,.146),"FACTORY   /   042",.052,rubber)
    for z in (.215,.48):
        box((-.085,-.355,z),(.515,.004,.011),red,.001)
    text((-.085,0,.618),"9 mm",.174,rubber,(0,0,0))
    for i in range(14):
        box((.291+i*.019,-.334,.156),(.006+.006*(i%3),.004,.15),rubber,.001)


def ammo_case():
    olive = finish("Field enamel",(.13,.16,.081),.37,.49)
    copper = finish("Copper",(.55,.185,.066),.78,.28)
    box((0,0,.163),(1.49,1.049,.326),olive,.061)
    box((0,0,.032),(1.512,1.069,.064),black,.026)
    box((0,0,.323),(1.517,1.078,.058),olive,.022)
    box((0,0,.359),(1.372,.926,.036),rubber,.017)
    for i in range(6):
        for j in range(4):
            x,y = (i-2.5)*.222,(j-1.5)*.222
            cyl((x,y,.379),.107,.012,black,n=32)
            cartridge((x,y,.087),copper)
    # Hinge the lined lid back, away from the tray, to expose all 24 crowns.
    hinge = b.data.objects.new("Case hinge",None)
    b.context.collection.objects.link(hinge)
    hinge.location = (0,.52,.36)
    hinge.rotation_euler.x = -.99
    for part in (box((0,0,.522),(1.51,.284,1.054),olive,.063),
                 box((0,-.136,.522),(1.47,.037,1.017),black,.018),
                 box((0,-.151,.522),(1.36,.042,.923),rubber,.017)):
        part.parent = hinge
    for i in range(9):
        box(((i-4)*.148,-.175,.522),(.093,.044,.804),black,.022).parent = hinge
    box((0,-.529,.178),(.748,.012,.189),canvas,.006)
    text((0,-.539,.178),"9 mm  /  24",.133,rubber)
    for s in (-1,1):
        x = s*.535
        cyl((x,.533,.366),.041,.27,iron,(0,pi/2,0))
        box((x,-.547,.212),(.185,.055,.234),black,.025)
        box((x,-.582,.221),(.132,.028,.142),iron,.012)
        cyl((x,-.603,.291),.019,.156,silver,(0,pi/2,0))
        box((x,-.598,.168),(.104,.014,.028),brass,.005)
        box((x,-.156,1.01),(.177,.064,.063),iron,.015).parent = hinge
        for y in (-.35,-.15,.15,.35):
            box((s*.742,y,.171),(.061,.084,.259),olive,.023)


def scrap():
    oxide = finish("Oxidised plate",(.297,.086,.022),.51,.61,35)
    for i in range(7):
        a = random.uniform(-.48,.43)
        p = (random.uniform(-.14,.1),random.uniform(-.18,.18),i*.072)
        box(p,(1.31-i*.053,.413,.071),(iron,oxide,silver)[i%3],.01,(0,0,a))
        for x in (-.387,.387):
            cx,cy = p[0]+x*cos(a),p[1]+x*sin(a)
            cyl((cx,cy,p[2]+.043),.072,.019,black)
            cyl((cx,cy,p[2]+.06),.05,.033,oxide,n=6)
    for x in (-.239,.154):
        line([(x,-.4,.013),(x,-.428,.403),(x,-.27,.501),(x,.33,.526),
              (x,.411,.389),(x,.405,.011),(x,.292,-.045),(x,-.33,-.045)],.021,brass,True)
    for i in range(3):
        x = .314+i*.123
        cyl((x,-.43,.046),.066,.312,iron,(pi/2,0,0))
        cyl((x,-.597,.046),.052,.019,rubber,(pi/2,0,0))
        cyl((x,-.61,.046),.037,.012,black,(pi/2,0,0))


def batteries():
    for i in range(3):
        x = (i-1)*.323
        cyl((x,0,0),.16,1.03,black)
        cyl((x,0,.334),.162,.26,red)
        cyl((x,0,.195),.163,.02,paper)
        for z in (.489,-.489):
            cyl((x,0,z),.163,.049,silver)
        cyl((x,0,.536),.063,.054,silver)
        wrap(x,.164,.328,"+",.117,paper)
        wrap(x,.162,-.12,"VOLT",.083,paper)
        wrap(x,.162,.057,"DRY",.055,paper)
    box((0,0,-.309),(.984,.349,.124),rubber,.055)
    box((0,-.177,-.308),(.364,.009,.077),canvas)
    text((0,-.185,-.308),"LD    03",.064,rubber)


def chalk():
    chalk_white = finish("Powder",(.76,.73,.59),rough=.98)
    for i in range(7):
        a = tau*i/6
        x,y = (.185*cos(a),.185*sin(a)) if i<6 else (0,0)
        cyl((x,y,.022*cos(5*i)),.093,.89+.113*sin(i*8),chalk_white if i!=3 else canvas)
    cyl((0,0,0),.284,.49,blue)
    for z in (-.212,.211):
        cyl((0,0,z),.287,.022,canvas)
    wrap(0,.286,.063,"CHALK",.102,paper)
    wrap(0,.286,-.078,"SURVEY",.066,paper)


def spool():
    cyl((0,0,0),.26,1.05,canvas)
    for z in (-.427,.427):
        cyl((0,0,z),.415,.086,leather)
    cyl((0,0,.526),.178,.005,rubber)
    for i in range(44):
        cyl((0,0,-.37+i*.017),random.uniform(.35,.371),.025,red)
    for i in range(5):
        cyl((0,0,(i-2)*.046),.377,.013,red,(.12,-.26,0))
    line([(.04,-.37,.108),(.397,-.366,.019),(.54,-.386,-.4),(.706,-.221,-.426),
          (.74,.045,-.487)],.013,red)


def station_prop(pistol=False):
    """Relight our existing display meshes in the same studio as the field kit."""
    from expedition_mesh import Model
    from model_display_carbine import carbine
    from model_pistol import build

    model = Model()
    (build if pistol else carbine)(model)
    if not pistol:
        # Short magazine variant for the two-row silhouette. Keep the grip,
        # frame and stock proportions of the display prop.
        for vertex in model.bm.verts:
            v = vertex.co
            if -25 < v.x < 115 and v.z < -80:
                v.z = -80 + (v.z+80)*.56
    prop = model.to_object("Service Pistol" if pistol else "Survey Rifle")
    # Undo the export convention and present the detailed side, nose to the left.
    prop.scale = (-4, -4, 4) if pistol else (-.0026, -.0026, .0026)
    palette = {"black": black, "rubber": rubber, "leather": leather, "brass": brass,
               "gunmetal": finish("Graphite",(.071,.082,.09),.74,.39,290),
               "steel": iron, "reflect": silver, "canvas": canvas, "rust": leather,
               "red": red, "patch": paper, "glove": leather, "sole": rubber,
               "mint": paper, "glass": blue}
    for key, slot in model.slots.items():
        prop.data.materials[slot] = palette[key]


def pipe_shotgun(short=False):
    """Two original display silhouettes, built for six and four cells."""
    walnut = finish("Worn walnut", (.35,.121,.035), rough=.46, grain=64)
    tape = finish("Faded binding", (.39,.34,.21), grain=126)
    stock = [(-1.06,-.135),(-1.06,.023),(-.91,.036),(-.62,.069),
             (-.46,.053),(-.43,-.046),(-.53,-.046),(-.72,-.061)]
    if short:
        stock = [(-.755,-.13),(-.716,-.046),(-.588,.047),(-.553,.069),
                 (-.46,.053),(-.43,-.046),(-.535,-.046),(-.673,-.148)]
    verts = [(x,y,z) for y in (-.048,.048) for x,z in stock]
    sides = [(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
    shell = mesh(verts,[tuple(reversed(range(8))),tuple(range(8,16)),*sides],walnut,
                 (0,0,0),"Walnut cheek piece")
    bevel = shell.modifiers.new("Worn edges","BEVEL")
    bevel.width, bevel.segments = .015, 4
    if not short:
        box((-1.064,0,-.056),(.04,.11,.167),rubber)
        for i in range(4):
            box((-.625+i*.031,0,.004),(.031,.102,.13),tape if i!=2 else leather,.004,(0,-.12,0))
    for i in range(60):
        x = random.uniform(-.68,-.565) if short else random.uniform(-1.028,-.71)
        z = (x+.59)*.72-.017 if short else random.uniform(-.053,.024)
        line([(x,-.0483,z),(x+.024,-.0483,z+.002),(x+.049,-.0483,z+.006)],
             random.uniform(.0004,.0012),leather)
    for x,z in ((-.646 if short else -.94,-.024),(-.49,.016),(-.143,.016)):
        cyl((x,-.059,z),.011,.009,brass,(pi/2,0,0))
    for z,length in ((.075,.87 if short else 1.32),(.009,.805 if short else .94)):
        cyl((-.214+length/2,0,z),.034,length,iron,(0,pi/2,0))
    box((-.316,0,.032),(.419,.112,.15),black,.024)
    box((-.30,-.056,.052),(.271,.007,.052),iron,.002)
    for x in (-.498,-.411,-.215,-.148):
        cyl((x,-.057,-.008),.012,.008,iron,(pi/2,0,0))
        box((x,-.062,-.008),(.016,.003,.003),rubber,.001,(0,x*4,0))
    for i in range(90):
        x = random.uniform(-.47,.48 if short else .97)
        z = random.choice((.105,.103,.043)) + random.uniform(-.004,.003)
        box((x,-.023,z),(random.uniform(.002,.022),.001,.001),silver,0)
    line([(-.462,0,-.04),(-.431,0,-.125),(-.28,0,-.12),(-.265,0,-.031)],.012,black)
    box((.182,0,-.005),(.456,.124,.107),black if short else walnut,.03)
    for i in range(13):
        box((.012+i*.029,-.06,-.005),(.012,.008,.076),rubber if short else leather,.003)
    for x in (-.094,.44,.56 if short else .695):
        box((x,0,.04),(.039,.091,.16),black,.009)
    end = .63 if short else 1.07
    for x in (.586 if short else .731,end):
        cyl((x,0,.075),.04,.042,black if x==end else iron,(0,pi/2,0))
    box((end-.022,0,.118),(.042,.015,.023),brass,.003)
    for part in b.context.scene.objects:
        part.location.x *= -1
        part.scale.x *= -1
        part.rotation_euler.y *= -1
    text((.302,-.061,.052),"QUAY   /   02" if short else "STATION   /   07",.027,paper)


def render(key):
    b.ops.wm.read_factory_settings(use_empty=True)
    random.seed(key)
    scene = b.context.scene
    palette()
    if key in ("Patrol","Worker","Scout"):
        pack(key)
    else:
        ITEMS[key]()
    b.context.view_layer.update()
    cam = obj(b.data.cameras.new("Inventory ortho"),None)
    scene.camera = cam
    cam.data.type = "ORTHO"
    direction = Vector((-.37,-.46,1) if key=="currency_old_movie_ticket" else (.53,-1,.38)).normalized()
    if key == "ammo_box_9mm_large":
        direction = Vector((.39,-1,.83)).normalized()
    if key.startswith("weapon_"):
        direction = Vector((-.075,-1,.094)).normalized()
    cam.rotation_euler = (-direction).to_track_quat("-Z","Y").to_euler()
    basis = cam.rotation_euler.to_matrix()
    points = [basis.transposed() @ (o.matrix_world @ Vector(p))
              for o in scene.objects if o!=cam and o.type!="EMPTY" for p in o.bound_box]
    low, high = (Vector([fn(v[i] for v in points) for i in range(3)]) for fn in (min,max))
    center = basis @ ((low+high)/2)
    cam.location = center+direction*6
    cam.data.ortho_scale = max(high.x-low.x,(high.y-low.y)*512/360)*1.07
    for name,p,power,size,rgb in (("Softbox",(-2,-3,3),310,2.25,(1,.897,.76)),
                                    ("Fill",(2,-2,1),92,1.75,(.77,.88,1)),
                                    ("Rim",(1,2,2.4),390,1.65,(.85,.94,1))):
        data = b.data.lights.new(name,"AREA")
        data.energy, data.size, data.color = power,size,rgb
        light = obj(data,None,p)
        light.rotation_euler = (center-Vector(p)).to_track_quat("-Z","Y").to_euler()
    scene.world = b.data.worlds.new("Studio")
    scene.world.color = (.19,.205,.22)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48 if key.startswith("weapon_") else 16
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 14
    scene.render.film_transparent = True
    scene.render.resolution_x,scene.render.resolution_y = 512,360
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(OUT/(key+".png"))
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(filepath=str(OUT/(key+".blend")),compress=True)
    b.ops.render.render(write_still=True)
    print("STUDY",key,flush=True)


ITEMS = {"consumable_almond_water":water, "currency_old_movie_ticket":ticket,
         "item_flashlight":torch, "tool_meg_entity_scanner":scanner,
         "ammo_9mm_crude":ammo, "ammo_box_9mm_small":ammo_carton, "ammo_box_9mm_large":ammo_case,
         "item_scrap_metal":scrap, "item_battery_pack":batteries,
         "item_chalk_bundle":chalk, "item_trail_string_spool":spool,
         "weapon_pipe_shotgun":pipe_shotgun, "weapon_sawed_off":lambda:pipe_shotgun(True),
         "weapon_survey_rifle":station_prop, "weapon_service_pistol":lambda:station_prop(True)}
if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    for name in sys.argv[1:] or ["Patrol","Worker","Scout",*ITEMS]:
        render(name)
