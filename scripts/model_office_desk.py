"""Abandoned office workstation. Metres, viewer at +X. py -3.13 -B scripts/model_office_desk.py"""

from math import cos, sin, pi, tau
from expedition_mesh import Model, Vector, bpy, rotate


def _shell(m, center, rings, finish, along_x=False, steps=4, shape=None):
    """Loft rounded rectangle sections, including rolled edges and inset lips."""
    points, faces = [], []
    n = 4*(steps+1)
    for level, a, b, radius in rings:
        start = len(points)
        for corner, (sx, sy) in enumerate(((1,1), (-1,1), (-1,-1), (1,-1))):
            for k in range(steps+1):
                angle = (corner+k/steps)*pi/2
                u = sx*(a-radius)+radius*cos(angle)
                v = sy*(b-radius)+radius*sin(angle)
                z = level if shape is None else level+shape(u, v)
                local = (z,u,v) if along_x else (u,v,z)
                points.append(Vector(center)+Vector(local))
        if start:
            for k in range(n):
                p, q = start+k, start+(k+1)%n
                faces.append((p-n,q-n,q,p))
    faces += [tuple(reversed(range(n))), tuple(range(start,start+n))]
    m._surface(finish, points, faces)


def _desk(m):
    # Bullnose laminate, two narrow reveals, steel frame and recessed modesty panel.
    _shell(m, (-.44,0,0), [(.704,.447,.987,.024), (.710,.459,.999,.036),
           (.729,.460,1,.037), (.739,.456,.996,.035), (.745,.447,.987,.029)], "leather")
    _shell(m, (-.44,0,0), [(.742,.450,.990,.030), (.748,.448,.988,.029),
           (.750,.443,.983,.025)], "khaki")
    _shell(m, (-.44,0,0), [(.716,.4597,.9997,.037), (.719,.4598,.9998,.037)], "sole")
    for x in (-.762,-.116):
        m.box((x,0,.673),(.061,1.81,.069),"trim",.007)
    m.box((-.798,0,.463),(.028,1.76,.372),"trim",.007)
    for z in (.289,.626):
        m.box((-.779,0,z),(.030,1.76,.024),"glove",.004)
    for y in (-.882,.882):
        for x in (-.757,-.129):
            m.rod((x,y,0),(x,y,.024),.036,"rubber",n=12)
            m.rod((x,y,.024),(x,y,.055),.016,"steel",n=12)
        m.box((-.442,y,.068),(.806,.078,.058),"trim",.015)
        m.box((-.457,y,.678),(.777,.081,.052),"trim",.009)
        for x in (-.732,-.16):
            m.box((x,y,.369),(.084,.062,.58),"trim",.013)
            m.box((x+.041,y,.376),(.005,.025,.54),"gunmetal")
    # Three drawers with folded pulls, card holders and a recessed toe kick.
    y = -.674
    m.box((-.46,y,.082),(.644,.422,.102),"glove",.008)
    m.box((-.436,y,.377),(.72,.45,.526),"trim",.012)
    m.box((-.076,y,.377),(.018,.431,.507),"sole",.005)
    for z, h in ((.234,.207),(.413,.14),(.558,.138)):
        m.box((-.054,y,z),(.044,.429,h),"canvas",.006)
        m.box((-.031,y-.129,z+.012),(.005,.099,.041),"steel",.002)
        m.box((-.028,y-.129,z+.012),(.002,.085,.027),"khaki")
        for dy in (-.064,.064):
            m.rod((-.033,y+dy,z+.018),(-.005,y+dy,z+.018),.009,"gunmetal",n=10)
        m.rod((-.005,y-.069,z+.018),(-.005,y+.069,z+.018),.009,"steel",n=12)
    m.rod((-.034,y+.157,.58),(-.026,y+.157,.58),.014,"steel")
    m.box((-.025,y+.157,.58),(.003,.003,.015),"black")
    # Tower sled, warm ivory case, drive bays, blanking plates and air intake.
    m.box((-.413,.725,.092),(.603,.322,.027),"trim",.005)
    m.box((-.413,.848,.121),(.566,.018,.049),"trim",.004)
    for x in (-.627,-.213):
        m.box((x,.68,.117),(.054,.169,.024),"rubber",.005)
    m.box((-.423,.68,.356),(.472,.217,.456),"khaki",.008)
    _shell(m,(0,.68,.356),[(-.194,.11,.229,.012),(-.148,.111,.228,.013),
           (-.137,.104,.221,.014)],"white",True)
    for i in range(3):
        z = .538-.046*i
        m.box((-.136,.68,z),(.007,.179,.043),"canvas",.002)
        m.box((-.132,.68,z),(.006,.174,.039),"khaki",.002)
        if i != 1:
            m.box((-.128,.68,z+.004),(.003,.152 if not i else .098,.006),"sole")
            m.box((-.127,.742,z-.010),(.005,.019,.008),"white",.001)
    for k in range(9):
        m.box((-.136,.68,.175+.012*k),(.003,.153,.005),"glove")
    m.rod((-.138,.628,.355),(-.128,.628,.355),.018,"trim")
    m.rod((-.128,.628,.355),(-.126,.628,.355),.014,"khaki")
    m.box((-.135,.738,.355),(.006,.031,.027),"fabric")
    for k in range(11):
        m.box((-.54+.013*k,.571,.26),(.006,.003,.094),"glove")


def _crt(m):
    y = -.157
    _shell(m,(-.543,y,0),[(.750,.138,.166,.038),(.765,.156,.177,.043),
           (.785,.142,.169,.041),(.796,.127,.147,.051)],"khaki")
    m.ell((-.543,y,.816),(.119,.121,.057),"canvas",n=22)
    # Deep tapered neck, mould separation band and a stepped inward bezel.
    c = (0,y,1.041)
    _shell(m,c,[(-.831,.136,.119,.028),(-.809,.153,.136,.034),
           (-.623,.169,.157,.027),(-.535,.208,.193,.031),
           (-.485,.224,.204,.032),(-.444,.224,.204,.031)],"khaki",True,6)
    _shell(m,c,[(-.448,.225,.205,.032),(-.441,.225,.205,.032)],"canvas",True)
    _shell(m,c,[(-.441,.226,.206,.031),(-.345,.227,.206,.031),
           (-.326,.224,.203,.030),(-.316,.216,.195,.027),
           (-.316,.192,.153,.025),(-.323,.186,.147,.022),
           (-.346,.179,.140,.021)],"white",True,7)
    _shell(m,c,[(-.348,.18,.141,.023),(-.341,.18,.141,.023),
           (-.339,.174,.134,.019)],"rubber",True)
    _shell(m,c,[(-.341,.175,.135,.019),(-.335,.173,.133,.018),
           (-.328,.15,.115,.025),(-.322,.116,.086,.041),
           (-.319,.069,.051,.038),(-.318,.028,.022,.015)],"glass",True,8)
    for side in (-1,1):
        for i in range(13):
            t = i/12
            m.box((-.779+.145*t,y+side*(.156+.0125*t),1.104),
                  (.005,.003,.076),"glove")
        for i in range(6):
            m.box((-.315,y+side*(.117+i*.010),1.214),(.003,.004,.015),"canvas")
    m.box((-.315,y-.131,.866),(.004,.074,.019),"canvas",.001)
    for k in range(5):
        m.box((-.314,y+.016+k*.021,.866),(.007,.014,.008),"khaki",.002)
    m.rod((-.318,y+.161,.866),(-.309,y+.161,.866),.013,"canvas")
    m.rod((-.309,y+.161,.866),(-.307,y+.161,.866),.010,"khaki")
    m.rod((-.317,y+.127,.866),(-.314,y+.127,.866),.0035,"glass",n=8)


def _desktop(m):
    _crt(m)
    _shell(m,(-.148,-.127,.75),[(0,.088,.249,.012),(.018,.090,.251,.013),
           (.026,.084,.246,.011)],"khaki")
    m.box((-.148,-.127,.776),(.148,.474,.003),"glove")
    # Individual tapered keycaps. Widths are keyboard units, not text decals.
    rows = ((1,)*14+(2,), (1.5,)+(1,)*13+(1.5,), (1.75,)+(1,)*12+(2.25,),
            (2.25,)+(1,)*11+(2.75,), (1.5,1.5,1.5,7,1.5,1.5,1.5))

    def key(x,y,width,color):
        w = width*.00925-.0008
        _shell(m,(x,y,.776),[(0,.0086,w,.0015),(.010,.0072,w-.001,.0015),
               (.013,.006,w-.002,.0015)],color,steps=1)

    for i,row in enumerate(rows):
        x = -.18+i*.019
        y = -.358
        for width in row:
            key(x,y+width*.00925,width,"white" if width == 1 else "khaki")
            y += width*.0185
        for k in range(8):
            if k < 3 and (i == 2 or (i == 3 and k != 1)):
                continue
            if k == 7 and i in (2,4):
                continue
            key(x,-.043+k*.019+(.006 if k>2 else 0),1,"khaki" if k < 3 else "white")
    for i in range(13):
        key(-.209,-.349+i*.019+((i+3)//4)*.009,1,"khaki")
    _shell(m,(-.196,.315,0),[(.750,.123,.109,.016),(.754,.123,.109,.016)],"fabric")
    m.loft([(-.179,.319,.754,.049,.029),(-.176,.319,.764,.058,.033),
            (-.170,.319,.781,.048,.030),(-.164,.319,.793,.024,.021)],"khaki",n=24)
    for s in (-1,1):
        m.ell((-.209,.319+s*.013,.779),(.025,.012,.009),"white",(0,-17,0),n=12)
    # Coffee dregs and a stack of old diskettes on loose stationery.
    _shell(m,(-.44,.635,.750),[(0,.151,.105,.002),(.019,.151,.105,.002)],"khaki")
    for i,angle in enumerate((-5,3,9)):
        m.box((-.44,.635,.76945+i*.00095),(.297,.210,.001),"white",rot=(0,0,angle))
    for i in range(2):
        x,y,z = -.389-.071*i,.598+.062*i,.7738+.00395*i
        m.box((x,y,z),(.094,.090,.004),"rubber",.001)
        m.box((x+.013,y,z+.0024),(.049,.070,.001),"khaki")
        m.box((x-.035,y,z+.0024),(.022,.052,.001),"steel")
        m.box((x-.035,y+.012,z+.003),(.019,.008,.001),"black")
    x,y = -.615,.356
    m.loft([(x,y,.750,.037,.037),(x,y,.757,.044,.044),(x,y,.848,.047,.047),
            (x,y,.851,.045,.045),(x,y,.850,.041,.041),(x,y,.77,.038,.038)],"canvas",n=24)
    m.rod((x,y,.769),(x,y,.779),.039,"leather",n=24)
    m.tube([(x,y+.04,.835),(x,y+.066,.836),(x,y+.078,.824),
            (x,y+.078,.799),(x,y+.062,.782),(x,y+.042,.78)],.006,"canvas")
    # Outgoing cables disappear through a rubber grommet and sag behind the case.
    m.rod((-.729,.175,.747),(-.729,.175,.754),.036,"rubber")
    m.tube([(-.232,.319,.768),(-.285,.319,.758),(-.356,.296,.756),(-.426,.230,.756),
            (-.57,.203,.756),(-.68,.183,.762),(-.729,.175,.75)],.003,"canvas")
    m.tube([(-.235,-.02,.763),(-.277,.034,.756),(-.325,.117,.755),(-.454,.144,.755),
            (-.6,.124,.755),(-.701,.151,.761),(-.732,.17,.75)],.0035,"khaki")
    for s in (-1,1):
        m.tube([(-.823,-.12+s*.034,1.018),(-.863,-.12+s*.034,1.018),
                (-.871,-.085+s*.034,.906),(-.855,.017+s*.034,.792),
                (-.814,.111+s*.016,.764),(-.731,.175+s*.011,.749),
                (-.731,.175+s*.011,.60),(-.703,.289,.401+s*.026),
                (-.704,.438,.263+s*.032),(-.711,.583,.279+s*.032),
                (-.697,.657,.384+s*.042),(-.652,.657,.407+s*.057)],.005,"black")


def _phone(m):
    x,y = -.366,-.682
    _shell(m,(x,y,.750),[(0,.102,.111,.018),(.013,.107,.116,.021),
           (.046,.104,.114,.018),(.056,.095,.105,.016)],"rubber")
    for i in range(4):
        for j in range(3):
            m.box((x-.016+i*.023,y+.006+j*.028,.809),(.018,.022,.009),"canvas",.002)
    m.box((x-.063,y+.032,.807),(.036,.094,.003),"khaki")
    for s in (-1,1):
        _shell(m,(x+s*.075,y-.062,.803),[(0,.033,.037,.018),
               (.032,.034,.036,.021),(.056,.028,.029,.017)],"sole")
    m.loft([(x+u,y-.063,h,w,d) for u,h,w,d in (
        (-.101,.841,.019,.011),(-.086,.848,.031,.019),(-.050,.865,.021,.015),
        (0,.872,.019,.013),(.050,.865,.021,.015),(.086,.848,.031,.019),
        (.101,.841,.019,.011))],"black",axis="x",n=14)
    coil = [(x+.103,y-.063,.833),(x+.145,y-.095,.798)]
    for k in range(161):
        a = k*tau/8
        t = k/160
        coil.append((x+.149-.283*t,y-.148-.031*sin(t*pi)+.009*cos(a),.763+.009*sin(a)))
    coil.extend([(x-.141,y-.084,.775),(x-.094,y-.073,.778)])
    m.tube(coil,.0025,"black",n=6)


def _chair(m):
    # Five swept spokes, each ending in a swivelling fork and two separate tyres.
    for i in range(5):
        a = tau*i/5
        out = Vector((cos(a),sin(a),0))
        side = Vector((-sin(a),cos(a),0))
        def p(r,z):
            return out*r + Vector((0,0,z))
        m._sweep([(p(r,z),side*w,Vector((0,0,h))) for r,z,w,h in (
            (.025,.146,.035,.029),(.084,.145,.031,.026),(.180,.126,.023,.020),
            (.285,.094,.020,.017),(.318,.087,.021,.016),(.332,.084,.011,.009))],12,"rubber")
        m.rod(p(.312,.054),p(.312,.093),.013,"steel",n=12)
        axle = Vector((-sin(a+.77*i),cos(a+.77*i),0))
        hub = p(.312,.030)+axle.cross(Vector((0,0,1)))*.017
        m.tube([p(.312,.065),p(.312,.048),hub],.013,"rubber",n=10)
        for s in (-1,1):
            m.rod(hub+axle*(s*.007),hub+axle*(s*.024),.030,"sole",n=16)
            m.rod(hub+axle*(s*.024),hub+axle*(s*.026),.017,"rubber",n=16)
            m.rod(hub+axle*(s*.026),hub+axle*(s*.027),.006,"steel",n=10)
    for z,top,r,finish in ((.071,.173,.052,"rubber"),(.173,.240,.043,"black"),
                           (.240,.310,.036,"rubber"),(.310,.382,.024,"steel")):
        m.rod((0,0,z),(0,0,top),r,finish,n=20)
    m.box((.027,0,.383),(.247,.179,.061),"gunmetal",.012)
    m.rod((-.018,-.04,.376),(-.05,-.231,.333),.006,"steel")
    m.ell((-.062,-.232,.33),(.049,.023,.013),"rubber",n=12)
    # Dished waterfall seat, piping, upholstered wings and moulded rear pan.
    def dish(x,y):
        return .030*(y/.239)**2 - .031*(max(-x,0)/.226)**3

    def curve(y,z):
        return .18*z - .056*(y/.222)**2 - .016*cos(z*13)

    for finish, sections in (
        ("rubber",[(.392,.185,.201,.063),(.422,.220,.226,.081),(.434,.224,.23,.083)]),
        ("fabric",[(.422,.208,.217,.074),(.442,.228,.239,.086),(.474,.226,.237,.085),
                   (.501,.214,.221,.086),(.516,.184,.191,.087),(.518,.127,.135,.072),
                   (.512,.065,.072,.038)]),
        ("trim",[(.452,.230,.240,.086),(.456,.230,.240,.086)])):
        _shell(m,(0,0,0),sections,finish,steps=7,shape=dish)
    for s in (-1,1):
        y = s*.255
        m.tube([(.040,s*.114,.407),(.040,s*.226,.408),(.038,y,.437),
                (.035,y,.588),(.008,y,.641),(-.042,y,.651)],.018,"rubber",n=14)
        _shell(m,(-.031,y,0),[(.644,.101,.023,.019),(.656,.123,.034,.029),
               (.676,.121,.034,.028),(.685,.107,.029,.025)],"rubber")
    m.tube([(.083,0,.371),(.212,0,.373),(.259,0,.411),(.276,0,.642),
            (.259,0,.783)],.026,"gunmetal",n=16)
    for z in (.494,.513,.532,.551,.57):
        m.rod((.269,0,z),(.27,0,z+.014),.035,"rubber")
    for finish, sections in (
        ("fabric",[(-.068,.079,.093,.052),(-.067,.148,.159,.092),
                   (-.052,.197,.213,.092),(-.026,.220,.238,.085),
                   (.011,.224,.241,.083),(.029,.219,.227,.084)]),
        ("trim",[(.005,.225,.242,.084),(.010,.225,.242,.084)]),
        ("rubber",[(.019,.220,.232,.083),(.044,.217,.224,.086),
                   (.054,.2,.208,.087),(.061,.14,.155,.073),(.063,.076,.09,.043)])):
        _shell(m,(.238,0,.816),sections,finish,True,7,curve)
    for s in (-1,1):
        for z in (-.133,.117):
            m.rod((.27+curve(.129,z),s*.129,.816+z),
                  (.304+curve(.129,z),s*.129,.816+z),.009,"black",n=10)
    m.ell((.303,0,.697),(.025,.049,.051),"rubber",n=16)
    m.rod((.319,0,.697),(.333,0,.697),.029,"gunmetal",n=16)


def workstation():
    m = Model()
    _chair(m)
    turn = rotate((0,0,28))
    for v in m.bm.verts:
        v.co = turn @ v.co
    shift = Vector((.9-max(v.co.x for v in m.bm.verts),.241,0))
    for v in m.bm.verts:
        v.co += shift
    _desk(m)
    _desktop(m)
    _phone(m)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    workstation().export("SM_LD_OfficeDesk")
