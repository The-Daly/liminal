"""Personal-room storage upgrades, in metres. Front +X, origin under footprint."""
from math import cos, pi, sin, tau

from expedition_mesh import Model, bpy


def plate(m, x, y, z, depth, width, height, cut, color):
    """Pressed octagonal plate with clipped corners and a rolled front edge."""
    bevel = min(depth*.33, cut*.45, .009)
    verts, faces = [], []
    for i,(u,inset) in enumerate([(x,0),(x+depth-bevel,0),(x+depth,bevel)]):
        w, h = width/2-inset, height/2-inset
        c = cut-inset*.5
        for j,(v,t) in enumerate([(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),
                                  (w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]):
            verts.append((u,y+v,z+t))
            if i:
                p, q = (i-1)*8+j, (i-1)*8+(j+1)%8
                faces.append((p,q,q+8,p+8))
    faces.extend([tuple(reversed(range(8))),tuple(range(16,24))])
    m._surface(color,verts,faces,smooth=False)


def disc(m, x, y, z, length, radius, finish, n=16):
    m.rod((x,y,z),(x+length,y,z),radius,finish,n=n)


def bolt(m, x, y, z, radius=.011):
    disc(m,x-.002,y,z,.005,radius*1.32,"black",10)
    disc(m,x+.002,y,z,radius*.55,radius,"steel",6)


def stamp(m, x, y, z, level):
    """A salvaged brass tag, punched once per upgrade, with a faded paper slip."""
    plate(m,x-.002,y,z,.009,.176,.066,.011,"brass")
    m.box((x+.008,y,z+.009),(.004,.128,.024),"khaki")
    for s in (-1,1):
        disc(m,x+.006,y+s*.074,z,.004,.005,"gunmetal",8)
    for i in range(level):
        disc(m,x+.006,y+.023*(i-(level-1)/2),z-.015,.004,.006,"black",10)


def padlock(m, x, y, z):
    path = [(x,y-.025,z)]
    path.extend((x,y-.025*cos(a),z+.045+.025*sin(a)) for a in
                (pi*i/12 for i in range(13)))
    m.tube(path+[(x,y+.025,z)],.0065,"steel")
    plate(m,x-.019,y,z,.038,.083,.063,.009,"brass")
    disc(m,x+.018,y,z,.004,.012,"gunmetal")
    m.box((x+.023,y,z-.004),(.004,.004,.014),"black")


def feet(m, dx, dy, h):
    for s in (-1,1):
        for t in (-1,1):
            x,y = s*dx,t*dy
            m.loft([(x,y,0,.047,.05),(x,y,.012,.051,.054),
                    (x,y,h,.044,.046)],"rubber",n=12)
            m.box((x,y,h),(.112,.113,.017),"steel",.004)


def footlocker(m):
    feet(m,.159,.366,.043)
    m.box((0,0,.217),(.434,.85,.344),"leather",.012)
    # Mismatched packing boards, a replacement lid and two bent strapping hoops.
    for s in (-1,1):
        for j,c in enumerate(("canvas","leather","neutral","leather")):
            m.box((s*.221,0,.095+j*.082),(.019,.848,.08),c,.003)
        m.box((0,s*.427,.217),(.438,.02,.329),"canvas",.005)
        for d in (-1,1):
            m.box((d*.218,s*.407,.217),(.038,.068,.348),"gunmetal",.005)
        for z in (.082,.35):
            bolt(m,.237,s*.407,z,.008)
    m.box((0,0,.389),(.456,.868,.024),"black",.005)
    m.box((0,0,.43),(.46,.879,.073),"neutral",.009)
    for j in range(5):
        m.box(((j-2)*.089,0,.467),(.086,.85,.017),"leather",.003)
    for s in (-1,1):
        y = s*.279
        m.box((0,y,.478),(.466,.054,.016),"rust",.004)
        for t in (-1,1):
            m.box((t*.232,y,.264),(.016,.054,.439),"rust",.004)
            m.rod((t*.169,y,.484),(t*.169,y,.492),.011,"steel",n=8)
        for z in (.091,.231,.447):
            bolt(m,.24,y,z,.008)
        m.rod((-.24,y-.062,.389),(-.24,y+.062,.389),.016,"steel",n=10)
        plate(m,.238,y,.368,.012,.076,.104,.009,"gunmetal")
        m.tube([(.248,y-.022,.397),(.263,y-.022,.349),
                (.265,y+.022,.349),(.248,y+.022,.397)],.006,"steel")
        m.box((.263,y,.338),(.015,.052,.033),"brass",.003)
        # Rope handles are tied back through the end boards.
        for d in (-1,1):
            m.rod((d*.103,s*.432,.272),(d*.103,s*.456,.272),.025,"steel",n=12)
        m.tube([(-.103*cos(a),s*(.451+.051*sin(a)),.272-.09*sin(a))
                for a in (pi*i/14 for i in range(15))],
               .013,"khaki",n=8)
        for j in range(-2,3):
            u = j*.012
            m.rod((u-.003,s*.501,.183),(u+.003,s*.501,.183),.015,"leather",n=10)
    # An old patch spanning the two lower boards, with stitch plates across a split.
    m.box((.233,-.152,.159),(.012,.157,.089),"neutral_trim",.003,rot=(9,0,0))
    for i in range(5):
        m.box((.241,-.203+i*.025,.157+i*.004),(.008,.008,.036),"steel",rot=(-19,0,0))
    stamp(m,.231,.14,.176,1)
    plate(m,.229,0,.378,.017,.078,.141,.011,"gunmetal")
    m.box((.255,0,.352),(.046,.018,.026),"steel",.004)
    padlock(m,.269,0,.298)


def pull(m, x, y, z, span):
    for s in (-1,1):
        disc(m,x-.002,y+s*span,z,.022,.025,"steel",12)
    m.tube([(x+.017,y-span,z),(x+.044,y-span,z-.025),
            (x+.054,y-span+.018,z-.043),(x+.054,y+span-.018,z-.043),
            (x+.044,y+span,z-.025),(x+.017,y+span,z)],.01,"steel")
    m.rod((x+.054,y-span+.021,z-.043),(x+.054,y+span-.021,z-.043),
          .015,"rubber",n=12)


def trunk(m):
    # Salvaged trolley frame on four castors, with brake tabs on the front pair.
    for s in (-1,1):
        for t in (-1,1):
            x,y = s*.211,t*.477
            disc(m,x-.027,y,.062,.054,.062,"rubber",24)
            disc(m,x-.03,y,.062,.06,.039,"steel")
            disc(m,x-.05,y,.062,.1,.015,"gunmetal",10)
            for d in (-1,1):
                m.box((x+d*.036,y-.012,.099),(.012,.062,.103),"steel",.005,
                      rot=(18,0,0))
            m.rod((x,y-.023,.134),(x,y-.023,.169),.041,"gunmetal")
            if s > 0:
                m.box((x,y+.039,.114),(.084,.102,.011),"rust",.003,rot=(-15,0,0))
    m.box((0,0,.184),(.6,1.164,.063),"gunmetal",.01)
    m.box((-.019,0,.545),(.538,1.133,.676),"neutral_trim",.014)
    m.box((.251,0,.542),(.022,1.085,.643),"black")
    # Split shallow drawers over deep drawers; each has a sprung label holder.
    for z,h,count in [(.347,.221,1),(.555,.177,1),(.703,.099,2),(.811,.099,2)]:
        for i in range(count):
            w = 1.067/count
            y = (i-(count-1)/2)*w
            plate(m,.258,y,z,.039,w-.011,h,.012,"trim" if count==2 else "neutral")
            m.box((.304,y,z+h/2-.013),(.026,w-.038,.015),"steel",.003)
            for d in (-1,1):
                bolt(m,.297,y+d*(w/2-.028),z-.009,.007)
            if count == 1:
                for d in (-1,1):
                    pull(m,.297,y+d*.279,z+.018,.109)
            else:
                pull(m,.297,y+.083,z+.018,.076)
            if z == .347:
                stamp(m,.297,0,z,2)
                continue
            u = y if count == 1 else y-.12
            m.box((.301,u,z),(.013,.137,.049),"gunmetal",.004)
            m.box((.308,u,z),(.005,.121,.033),"khaki")
            for d in (-1,1):
                m.box((.311,u+d*.061,z),(.006,.009,.04),"brass")
    for s in (-1,1):
        m.box((.274,s*.553,.549),(.05,.044,.652),"gunmetal",.007)
        m.box((0,s*.569,.662),(.361,.019,.159),"gunmetal",.006)
        m.tube([(-.137,s*.572,.69),(-.136,s*.623,.664),(-.114,s*.637,.646),
                (.114,s*.637,.646),(.136,s*.623,.664),(.137,s*.572,.69)],
               .013,"steel")
        for z in (.254,.487,.827):
            bolt(m,.299,s*.553,z)
    m.box((0,0,.885),(.603,1.17,.048),"leather",.011)
    m.box((0,0,.911),(.561,1.123,.015),"rubber",.005)
    for i in range(-8,9):
        m.box((0,i*.062,.919),(.51,.012,.006),"glove")
    for s in (-1,1):
        m.box((0,s*.576,.926),(.598,.021,.073),"steel",.006)
    m.box((-.291,0,.926),(.021,1.146,.073),"steel",.006)


def hinge(m, x, y, z, scale):
    for sign in (-1,1):
        plate(m,x-.038,y+sign*.063*scale,z,.041,.144*scale,
              .155*scale,.019,"gunmetal")
        for h in (-.046,.046):
            bolt(m,x+.003,y+sign*.095*scale,z+h*scale,.012*scale)
    for i in range(-1,2):
        h = z+i*.064*scale
        m.rod((x,y,h-.031*scale),(x,y,h+.031*scale),.036*scale,
              "gunmetal" if not i else "steel",n=14)
    m.rod((x,y,z-.104*scale),(x,y,z+.104*scale),.023*scale,"brass",n=12)


def louvers(m, x, y, z, w):
    plate(m,x-.002,y,z,.014,w,.262,.02,"gunmetal")
    for i in range(-2,3):
        h = z+i*.044
        m.box((x+.015,y,h),(.006,w-.062,.032),"black")
        m.box((x+.029,y,h+.007),(.037,w-.061,.01),"steel",rot=(26,0,0))


def locker(m):
    feet(m,.244,.565,.076)
    m.box((-.018,0,.972),(.607,1.321,1.782),"neutral_trim",.029)
    for z in (.107,1.841):
        m.box((0,0,z),(.664,1.381,.077),"gunmetal",.012)
    for s in (-1,1):
        for d in (-1,1):
            m.box((d*.279,s*.64,.973),(.084,.077,1.696),"steel",.009)
        # Pressed outer flutes and welded side reinforcing straps.
        for u in (-.155,0,.155):
            m.box((u,s*.66,.968),(.063,.033,1.515),"gunmetal",.012)
        for h in (.376,1.577):
            m.box((0,s*.685,h),(.646,.028,.091),"neutral",.006)
    plate(m,.281,0,.972,.027,1.22,1.652,.028,"rubber")
    plate(m,.302,0,.972,.032,1.182,1.615,.033,"trim")
    for z in (.402,1.547):
        louvers(m,.334,-.016,z,.613)
        hinge(m,.365,-.549,z,.87)
    for y in (-.427,.351):
        plate(m,.332,y,.963,.019,.062,1.493,.016,"neutral")
    for i,z in enumerate((.621,1.288)):
        plate(m,.333,-.017,z,.029,1.128,.09,.014,"gunmetal")
        for y in (-.493,-.219,.182,.448):
            bolt(m,.362,y,z,.013)
    # Crossed, mismatched salvage strips, riveted through the intersection.
    for s,c in [(-1,"rust"),(1,"neutral")]:
        m.box((.368+.007*s,-.038,.954),(.017,.997,.06),c,.004,rot=(s*41,0,0))
        for d in (-1,1):
            u,v = -.038+d*.365,.954+d*s*.317
            disc(m,.354,u,v,.031,.017,"gunmetal",12)
            bolt(m,.385,u,v,.012)
    disc(m,.382,-.038,.954,.015,.048,"gunmetal")
    bolt(m,.397,-.038,.954,.019)
    stamp(m,.334,-.263,1.708,3)
    # Exposed espagnolette rod and lock shackle on the right stile.
    y = .451
    m.rod((.384,y,.203),(.384,y,1.741),.017,"steel",n=12)
    for z in (.243,.623,1.289,1.708):
        m.box((.371,y,z),(.079,.081,.061),"gunmetal",.007)
        bolt(m,.41,y,z)
    plate(m,.333,y,.98,.076,.132,.235,.018,"neutral")
    disc(m,.406,y,1.016,.032,.046,"gunmetal")
    m.rod((.429,y,1.016),(.429,y,.841),.018,"steel")
    m.rod((.429,y,.978),(.429,y,.856),.023,"rubber")
    m.box((.414,y,.879),(.082,.029,.016),"steel")
    padlock(m,.453,y,.821)


def combination(m, x, y, z):
    disc(m,x-.002,y,z,.022,.119,"brass",36)
    disc(m,x+.019,y,z,.009,.106,"black",36)
    for i in range(40):
        a = tau*i/40
        m.box((x+.029,y+.092*sin(a),z+.092*cos(a)),
              (.004,.004,.021 if i%5==0 else .01),"white",rot=(-9*i,0,0))
    disc(m,x+.026,y,z,.061,.061,"steel",32)
    for i in range(24):
        a = tau*i/24
        disc(m,x+.038,y+.061*sin(a),z+.061*cos(a),.045,.004,"gunmetal",6)
    disc(m,x+.086,y,z,.006,.047,"black",24)
    m.box((x+.093,y,z+.027),(.005,.007,.033),"brass")


def wheel(m):
    z = 1.26
    # Concentric bolted clutch, six flared spokes and a continuous rolled rim.
    for x,d,r,c in [(.318,.022,.415,"black"),(.336,.027,.401,"steel"),
                    (.359,.016,.348,"gunmetal"),(.371,.015,.243,"neutral_trim"),
                    (.38,.058,.129,"black"),(.433,.062,.105,"steel")]:
        disc(m,x,0,z,d,r,c,48)
    for i in range(18):
        a = tau*i/18
        bolt(m,.363,.373*sin(a),z+.373*cos(a),.014)
    for i in range(6):
        a = tau*i/6+pi/12
        m.rod((.46,.081*sin(a),z+.081*cos(a)),(.475,.298*sin(a),z+.298*cos(a)),
              .027,"steel",r2=.018,n=12)
        m.ell((.475,.297*sin(a),z+.297*cos(a)),(.032,.034,.034),"brass",n=12)
    m.tube([(.475,.299*sin(i*pi/36),z+.299*cos(i*pi/36)) for i in range(73)],
           .025,"gunmetal",n=14)
    disc(m,.492,0,z,.017,.079,"brass",24)
    disc(m,.508,0,z,.01,.052,"gunmetal",8)
    bolt(m,.518,0,z,.025)


def vault(m):
    # Recessed forklift pockets in a stepped floor skid.
    m.box((-.027,0,.033),(.781,1.842,.066),"gunmetal",.011)
    m.box((-.031,0,.116),(.711,1.749,.106),"black",.009)
    for y,w in [(0,.65),(-.747,.299),(.747,.299)]:
        m.box((-.026,y,.114),(.774,w,.112),"neutral_trim",.009)
    m.box((-.027,0,.194),(.781,1.842,.073),"steel",.013)
    m.box((-.065,0,1.342),(.675,1.791,2.253),"gunmetal",.043)
    m.box((-.039,0,2.471),(.749,1.826,.079),"steel",.016)
    for s in (-1,1):
        for u in (-.288,.161):
            m.box((u,s*.897,1.34),(.101,.046,2.22),"neutral_trim",.009)
        for h in (.334,1.343,2.339):
            m.box((-.026,s*.917,h),(.736,.038,.105),"steel",.008)
            for u in (-.281,.158):
                m.rod((u,s*.929,h),(u,s*.951,h),.025,"gunmetal",n=6)
    plate(m,.252,0,1.34,.046,1.802,2.232,.117,"steel")
    plate(m,.291,0,1.34,.018,1.573,2.043,.106,"rubber")
    plate(m,.301,0,1.34,.023,1.521,1.997,.092,"neutral_trim")
    for s in (-1,1):
        for h in (.278,2.399):
            for v in (.15,.46,.736):
                bolt(m,.298,s*v,h,.017)
        for h in (.52,1.34,2.171):
            bolt(m,.298,s*.843,h,.016)
    for h in (.71,1.35,1.994):
        hinge(m,.335,-.736,h,1.32)
    # Exposed bolt rail with three sliding dogs, bearing blocks and a pull.
    for h in (.625,1.35,2.076):
        m.rod((.356,.525,h),(.356,.866,h),.038,"steel",n=16)
        for y in (.592,.818):
            plate(m,.296,y,h,.108,.113,.172,.021,"gunmetal")
            for dz in (-.055,.055):
                bolt(m,.404,y,h+dz,.012)
    m.rod((.357,.592,.496),(.357,.592,2.202),.021,"brass")
    m.tube([(.322,.483,.853),(.407,.483,.853),(.439,.483,.889),
            (.439,.483,1.206),(.407,.483,1.242),(.322,.483,1.242)],.022,"steel")
    m.rod((.439,.483,.90),(.439,.483,1.196),.028,"rubber")
    for z in (.507,2.192):
        plate(m,.322,-.032,z,.019,.897,.051,.018,"gunmetal")
        m.box((.342,-.032,z),(.006,.842,.011),"brass")
    stamp(m,.324,-.333,1.936,4)
    combination(m,.324,.135,1.927)
    wheel(m)


def center(m):
    verts = m.bm.verts
    low = [min(v.co[i] for v in verts) for i in range(3)]
    high = [max(v.co[i] for v in verts) for i in range(3)]
    size = tuple(b-a for a,b in zip(low,high))
    if abs(low[2]) > 1e-6 or any(d > cap for d,cap in zip(size,(1,2,2.65))):
        raise ValueError(f"Invalid storage bounds: {low}, {high}")
    for v in verts:
        v.co.x -= (low[0]+high[0])/2
        v.co.y -= (low[1]+high[1])/2
    return size


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for tier, build in enumerate((footlocker,trunk,locker,vault),1):
        model = Model()
        build(model)
        print("Depth, width, height (m):",center(model))
        model.export(f"SM_LD_Storage{tier}")
