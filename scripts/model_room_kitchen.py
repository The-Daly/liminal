"""Four personal-room cookers. Metres, front +X, floor-centred pivots.

Run py -3.13 scripts/model_room_kitchen.py with Saved/ModelTools.
"""

from math import cos, pi, sin, tau
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True

from model_service_props import export_assets


SIDES = (-1, 1)
TEAL = "clippers_trim"


def _turn(m, x, y, z, profile, color, n=32, closed=False):
    """Lathe a radius/elevation profile, including the inside of open cookware."""
    points = [(x+r*cos(tau*i/n), y+r*sin(tau*i/n), z+h)
              for r, h in profile for i in range(n)]
    faces = []
    for row in range(len(profile) if closed else len(profile)-1):
        a, b = row*n, ((row+1) % len(profile))*n
        for i in range(n):
            j = (i+1) % n
            faces.append((a+i, a+j, b+j, b+i))
    if not closed:
        faces.extend((tuple(reversed(range(n))), tuple(range(len(points)-n, len(points)))))
    m._surface(color, points, faces)


def _rim(m, x, y, z, radius, wire, color="steel", n=32):
    _turn(m, x, y, z, [(radius+wire*cos(i*pi/3), wire*sin(i*pi/3))
                       for i in range(6)], color, n, closed=True)


def _bolt(m, x, y, z, r=.005):
    m.rod((x-.001,y,z), (x+.003,y,z), r, "steel", r2=r*.84, n=10)
    m.box((x+.003,y,z), (.0007,1.2*r,.25*r), "gunmetal", rot=(32,0,0))


def _dial(m, x, y, z, r, angle, color="black"):
    """Knurled knob, raised indicator and a graduated arc on the fascia."""
    m.rod((x-.002,y,z), (x+.006,y,z), r*1.15, "gunmetal", n=24)
    m.rod((x+.005,y,z), (x+.010,y,z), r*1.07, "steel", n=24)
    m.rod((x+.009,y,z), (x+r,y,z), r, color, r2=.85*r, n=24)
    for i in range(12):
        a = i*tau/12
        m.rod((x+.011,y+r*cos(a)*.971,z+r*sin(a)*.971),
              (x+r*.92,y+r*cos(a)*.842,z+r*sin(a)*.842), r*.057, color, n=6)
    for i in range(-4, 5):
        a = i*.52
        m.box((x+.0008,y+1.355*r*sin(a),z+1.355*r*cos(a)),
              (.002,.0025,r*(.25 if not i%2 else .14)), "black", rot=(-i*29.79,0,0))
    m.box((x+r,y-.37*r*sin(angle),z+.37*r*cos(angle)),
          (.004,.005,r*.78), "white", .001, rot=(angle*180/pi,0,0))


def _tin(m, x, y, z, r, h, band):
    m.rod((x,y,z), (x,y,z+h), r, "steel", n=28)
    for level in (.04, .96):
        _rim(m, x,y,z+level*h, r, .003, n=24)
    m.rod((x,y,z+h*.19), (x,y,z+h*.81), r+.001, band, n=28)
    for level in (.25, .75):
        m.rod((x,y,z+level*h), (x,y,z+level*h+.004), r+.002, "white", n=28)
    for i in range(3):
        m.box((x+r+.001,y,z+h*(.6-.1*i)), (.002,r*(.76-.15*i),.004), "white")


def _camp_pan(m):
    x, y, z = 0, -.096, .390
    _turn(m, x,y,z, [(.124,0), (.137,.003), (.147,.010), (.156,.022),
                     (.181,.076), (.184,.082), (.181,.085), (.177,.082),
                     (.150,.027), (.138,.014), (.124,.009)], "gunmetal", n=48)
    _rim(m, x,y,z+.083,.181,.0035, "steel", n=48)
    m.rod((x,y,z+.008), (x,y,z+.010), .126, "black", n=40)
    # Stamped tang, two flush rivets, heat sleeve and hanging eye.
    m.box((0,.108,.461), (.060,.083,.014), "steel", .005, rot=(11,0,0))
    for s in SIDES:
        m.rod((s*.017,.058,.449), (s*.017,.090,.449), .006, "steel", n=12)
    m.loft([(0,a,b,w,h) for a,b,w,h in (
        (.132,.466,.025,.012), (.145,.470,.029,.016), (.164,.474,.028,.016),
        (.242,.489,.022,.015), (.282,.496,.025,.016), (.294,.498,.017,.012),
        (.298,.499,.009,.007))], "black", axis="y", n=20)
    _rim(m, 0,.305,.499,.015,.003, n=16)


def build_cooker1(m):
    """Salvaged wire stand with a raised, open fuel can below a blackened pan."""
    for s in SIDES:
        for t in SIDES:
            x, y = s*.212, t*.302
            m.box((x,y,.012), (.052,.060,.024), "rubber", .009)
            m.tube([(x,y,.014), (x,y,.048), (s*.161,t*.199,.323),
                    (s*.154,t*.184,.362), (s*.138,t*.169,.371)], .012, "steel")
            m.rod((s*.148,t*.195,.336), (s*.175,t*.195,.336), .010, "rust", n=8)
        m.rod((-.212,s*.302,.034), (.212,s*.302,.034), .010, "gunmetal")
        m.rod((-.156,s*.174,.371), (.156,s*.174,.371), .012, "rust")
        m.rod((s*.144,-.187,.373), (s*.144,.187,.373), .012, "gunmetal")
        m.rod((s*.085,-.182,.383), (s*.085,.181,.383), .008, "steel")
        m.rod((s*.188,-.249,.176), (s*.188,.248,.176), .010, "gunmetal")
        m.rod((s*.205,-.286,.066), (s*.166,.207,.300), .006, "rust")

    m.box((0,-.069,.189), (.387,.291,.014), "steel", .005)
    for s in SIDES:
        m.box((0,-.069+s*.141,.200), (.384,.008,.027), "gunmetal", .003)
        for i in range(-3, 4):
            m.box((s*.143,-.069+i*.032,.196), (.057,.012,.002), "black")
    # Bent wind shield with burnt seams, riveted only on the rear side.
    m.box((-.163,-.031,.284), (.008,.347,.181), "rust", .003)
    for s in SIDES:
        m.box((-.130,-.031+s*.181,.284), (.070,.007,.181), "gunmetal",
              .002, rot=(0,0,s*14))
        for h in (.217,.346):
            _bolt(m,-.159,-.031+s*.151,h)
    _tin(m,0,-.071,.196,.079,.119,"bntg_trim")
    _rim(m,0,-.071,.318,.052,.006,"brass")
    m.rod((0,-.071,.315), (0,-.071,.319), .049, "black", n=32)
    m.rod((0,-.071,.319), (0,-.071,.334), .011, "khaki", r2=.008)
    _camp_pan(m)


def _coil(m, x, y, z, r):
    m.rod((x,y,z), (x,y,z+.010), r, "black", n=36)
    _rim(m,x,y,z+.010,r,.004)
    points = []
    for i in range(113):
        a = i*tau/28
        rad = r*(.9-.78*i/112)
        points.append((x+rad*cos(a), y+rad*sin(a), z+.014))
    m.tube(points,.006,"gunmetal",n=8)


def _pot(m, x, y, z):
    _turn(m,x,y,z,[(.108,0),(.123,.004),(.134,.015),(.138,.032),
                   (.138,.177),(.141,.187)], TEAL, n=36)
    _rim(m,x,y,z+.184,.140,.005)
    _rim(m,x,y,z+.021,.135,.003,"gunmetal")
    for s in SIDES:
        for dx in (-.049,.049):
            m.rod((x+dx,y+s*.120,z+.137), (x+dx,y+s*.152,z+.137), .013, "steel")
        m.tube([(x+a,y+s*b,z+.137+h) for a,b,h in (
            (-.049,.143,0),(-.049,.172,.012),(-.043,.185,.015),(-.033,.191,.016),
            (.033,.191,.016),(.043,.185,.015),(.049,.172,.012),(.049,.143,0))],
            .010, "black", n=12)
    _turn(m,x,y,z,[(.140,.187),(.142,.193),(.133,.199),(.121,.213),
                   (.097,.227),(.069,.234),(.029,.238)], "steel", n=36)
    _turn(m,x,y,z,[(.023,.237),(.016,.248),(.030,.258),(.029,.268),(.021,.273)], "black")
    m.rod((x+.071,y,z+.228), (x+.071,y,z+.235), .007, "gunmetal")


def build_cooker2(m):
    """A salvaged enamel kitchen table, single electric ring and stockpot."""
    m.box((0,0,.761), (.618,.856,.052), "white", .020)
    m.box((0,0,.750), (.620,.858,.013), TEAL, .006)
    for s in SIDES:
        for t in SIDES:
            x, y = s*.241, t*.360
            m.rod((x,y,0), (x,y,.045), .032, "rubber", r2=.025)
            m.rod((x,y,.036), (x,y,.742), .021, "steel")
            for z in (.064,.211,.658):
                m.rod((x,y,z), (x,y,z+.028), .025, "gunmetal")
            m.box((s*.233,t*.309,.687), (.019,.131,.103), TEAL, .006)
        m.box((0,s*.354,.690), (.479,.028,.103), TEAL, .005)
        m.rod((-.241,s*.360,.222), (.241,s*.360,.222), .014, "steel")
        m.rod((s*.241,-.360,.222), (s*.241,.360,.222), .014, "steel")
    for i in range(-4,5):
        m.box((i*.049,0,.237), (.043,.717,.012), "neutral", .004)
    m.box((0,0,.688), (.466,.691,.095), "neutral", .006)
    m.box((.245,0,.688), (.022,.475,.084), "white", .008)
    m.tube([(.250,-.075,.690),(.276,-.075,.690),(.283,-.066,.690),
            (.283,.066,.690),(.276,.075,.690),(.250,.075,.690)], .007, "steel")

    x, y = .024, -.101
    for s in SIDES:
        for t in SIDES:
            m.rod((x+s*.141,y+t*.139,.787), (x+s*.141,y+t*.139,.811), .019, "rubber")
        for j in range(7):
            m.box((x-.105+j*.025,y+s*.182,.839), (.012,.004,.023), "black")
    m.box((x,y,.843), (.410,.361,.079), "bntg_trim", .017)
    m.box((x,y,.882), (.405,.357,.013), "steel", .006)
    _dial(m,.229,y,.844,.023,-.9)
    m.ell((.229,y+.110,.844), (.005,.012,.012), "red", n=14)
    _coil(m,0,y,.888,.142)
    _pot(m,0,y,.908)
    m.tube([(-.178,y,.841),(-.228,y,.837),(-.246,.039,.800),
            (-.246,.242,.793),(-.214,.314,.793),(-.161,.322,.788)], .006, "black")
    m.rod((-.161,.322,.787),(-.161,.322,.795), .022, "rubber")
    # Chipped enamel cup and a spoon on the remaining strip of worktop.
    _turn(m,.011,.247,.787,[(.041,0),(.049,.006),(.052,.112),(.047,.112),
                           (.044,.010),(.038,.006)],"white")
    _rim(m,.011,.247,.898,.051,.003,TEAL)
    m.tube([(.011,.296,.877),(.011,.332,.877),(.011,.345,.862),
            (.011,.345,.832),(.011,.333,.818),(.011,.296,.818)],.006,"steel")
    m.ell((.144,.162,.794), (.032,.022,.007), "steel", n=16)
    m.rod((.132,.162,.794),(-.062,.162,.793),.005,"steel")


def _oven_door(m, x, y, z, width, height, finish):
    """Inset smoked window, rolled door seal, hinge pivots and bowed pull."""
    w, h = width/2, height/2
    m.box((x,y,z), (.029,width,height), "rubber", .012)
    m.box((x+.021,y,z), (.026,width-.014,height-.014), finish, .012)
    m.box((x+.035,y,z-.020), (.009,width-.081,height-.122), "black", .004)
    m.box((x+.040,y,z-.020), (.006,width-.104,height-.145), "glass", .003)
    for s in SIDES:
        m.box((x+.039,y+s*(w-.041),z-.020), (.010,.007,height-.118), "steel", .003)
        m.box((x+.035,y+s*w*.72,z-h+.019), (.038,.080,.026), "gunmetal", .005)
        a = y+s*w*.72
        m.rod((x+.053,a-.044,z-h+.013),(x+.053,a+.044,z-h+.013), .011,"steel")
        _bolt(m,x+.034,y+s*(w-.025),z+h-.036)
    top = z+h-.046
    m.tube([(x+d,y+u*w,top) for d,u in (
        (.028,-.75),(.065,-.75),(.079,-.73),(.086,-.68),(.086,-.60),
        (.086,.60),(.086,.68),(.079,.73),(.065,.75),(.028,.75))],
        .012,"steel",n=14)
    m.rod((x+.086,y-w*.60,top), (x+.086,y+w*.60,top), .016,"black",n=16)


def build_cooker3(m):
    """Twin-coil countertop oven on an upright pantry rack."""
    for s in SIDES:
        for t in SIDES:
            x, y = s*.290, t*.455
            m.rod((x,y,0),(x,y,.045),.040,"rubber",r2=.033)
            m.box((x,y,.384),(.041,.041,.709),"neutral_trim",.007)
            for z in (.140,.454,.681):
                m.box((x,y,z),(.052,.052,.054),"steel",.006)
                _bolt(m,x+.026,y,z)
        m.box((-.290,s*.455,1.175), (.041,.041,.876), "neutral_trim", .006)
        m.rod((-.287,s*.455,1.382),(-.102,s*.455,1.557),.013,"steel")
        m.rod((-.290,s*.455,.169),(-.290,-s*.455,.675),.008,"steel")
    for z in (.143,.457):
        m.box((0,0,z), (.615,.947,.027), "steel", .009)
        m.box((.300,0,z+.014),(.025,.942,.046),"neutral_trim",.006)
        for i in range(-5,6):
            m.box((.314,i*.079,z+.013),(.004,.048,.011),"black")
    for i in range(3):
        m.box((.012,.140,.181+i*.042),(.454,.511,.051),"gunmetal",.016)
        m.box((.012,.140,.203+i*.042),(.464,.522,.013),"steel",.005)
    for i in range(5):
        _turn(m,.046,-.160,.471+i*.023,[(.082,0),(.130,.035),(.134,.042),
              (.127,.045),(.081,.012)],"white",n=24)
    m.box((0,0,.742),(.774,1.065,.056),"khaki",.013)
    m.box((0,0,.755),(.780,1.070,.012),"steel",.005)
    m.box((-.135,0,1.571),(.464,1.002,.035),"neutral_trim",.011)
    m.box((.095,0,1.571),(.014,.996,.034),"steel",.005)
    for s in SIDES:
        m.rod((-.295,s*.455,1.586),(-.295,s*.455,1.681),.012,"steel")
    m.rod((-.295,-.455,1.673),(-.295,.455,1.673),.011,"steel")
    for i, color in enumerate((TEAL, "rust", "khaki", TEAL, "bntg_trim")):
        _tin(m,-.103,-.367+i*.141,1.5885,.057,.143+.031*(i%2),color)

    # A compact appliance rather than another full-width range.
    for s in SIDES:
        for t in SIDES:
            m.rod((s*.196,t*.345,.770),(s*.196,t*.345,.811),.024,"rubber")
    m.box((-.018,0,1.012),(.530,.879,.421),"white",.028)
    m.box((-.017,0,.831),(.547,.888,.031),"gunmetal",.011)
    m.box((-.018,0,1.217),(.539,.887,.032),"steel",.012)
    _oven_door(m,.250,-.094,1.026,.656,.326,"neutral_trim")
    m.box((.249,.325,1.025),(.024,.171,.348),"bntg_trim",.011)
    for z,angle in ((.931,-.6),(1.025,1.4),(1.119,0)):
        _dial(m,.261,.325,z,.030,angle,"white")
    m.ell((.262,.325,.875),(.006,.019,.007),"amber",n=12)
    for s in SIDES:
        _coil(m,-.021,s*.216,1.233,.158 if s < 0 else .127)
        for j in range(8):
            m.box((-.079,s*.440,.935+j*.029),(.252,.004,.011),"black")
            m.box((-.079,s*.442,.942+j*.029),(.260,.010,.008),"steel",.003)
    for i in range(-5,6):
        m.box((.248,-.10+i*.052,.871),(.006,.034,.009),"gunmetal")


def _burner(m, x, y, r):
    """Cast star trivet with a recessed brass jet ring and central cap."""
    m.rod((x,y,.906),(x,y,.917),r,"black",n=32)
    _rim(m,x,y,.920,r,.008,"gunmetal")
    m.rod((x,y,.916),(x,y,.939),r*.49,"brass",n=28)
    for i in range(16):
        a = tau*i/16
        m.rod((x+.46*r*cos(a),y+.46*r*sin(a),.927),
              (x+.50*r*cos(a),y+.50*r*sin(a),.927),.004,"black",n=6)
    m.rod((x,y,.936),(x,y,.947),r*.53,"gunmetal",r2=r*.48,n=28)
    for i in range(6):
        a = tau*i/6
        def at(d, h):
            return x+d*r*cos(a), y+d*r*sin(a), h

        m.tube([at(1.03,.911),at(.99,.946),at(.93,.957),at(.82,.961),at(.49,.961)],
               .011,"gunmetal",n=8)


def _hood(m):
    # Bracketed backsplash, warming shelf and a tapered extractor canopy.
    m.box((-.413,0,1.408),(.056,1.297,1.097),"steel",.014)
    m.box((-.380,0,1.314),(.014,1.222,.610),"gunmetal",.006)
    for s in SIDES:
        y = s*.619
        m.box((-.389,y,1.421),(.106,.060,1.134),"steel",.013)
        m.rod((-.335,y,1.374),(-.172,y,1.559),.016,"gunmetal")
        for z in (1.034,1.345,1.767):
            _bolt(m,-.336,y,z,.008)
    m.box((-.238,0,1.573),(.266,1.276,.034),"steel",.008)
    m.box((-.108,0,1.579),(.017,1.278,.044),"gunmetal",.006)
    for y in (-.436,-.145,.145,.436):
        m.box((-.255,y,1.553),(.132,.216,.016),"black",.005)
        m.box((-.255,y,1.542),(.104,.190,.009),"amber",.004)
    for i in range(3):
        x, y = -.237, -.457+i*.216
        _turn(m,x,y,1.590,[(.079,0),(.085,.012),(.091,.126),(.092,.135)],"steel",n=24)
        _rim(m,x,y,1.723,.091,.004,"gunmetal",n=24)
        m.rod((x,y,1.725),(x,y,1.743),.023,"black")

    m.box((0,0,1.983),(.924,1.354,.094),"steel",.017)
    m.box((0,0,1.941),(.930,1.360,.023),"gunmetal",.009)
    m.box((-.115,0,2.064),(.675,1.268,.120),"steel",.012)
    m.box((.315,0,2.073),(.272,1.266,.020),"steel",.009,rot=(0,24,0))
    m.box((-.108,0,2.143),(.576,1.165,.056),"gunmetal",.014)
    for s in SIDES:
        m.box((.350,s*.372,1.922),(.084,.365,.022),"white",.009)
        m.box((-.060,s*.302,1.919),(.598,.570,.026),"black",.009)
        for i in range(12):
            m.box((-.320+i*.047,s*.302,1.901),(.036,.553,.020),
                  "steel",.005,rot=(0,31,0))
    for i in range(9):
        m.box((.462,-.561+i*.030,1.991),(.005,.014,.039),"black")
    for i,c in enumerate(("red","black","black","white")):
        m.box((.462,.355+i*.049,1.991),(.006,.031,.037),c,.002)


def build_cooker4(m):
    """Brushed commercial double oven with four hobs, char plate and pass."""
    for s in SIDES:
        for t in SIDES:
            x,y = s*.316,t*.553
            m.rod((x,y,0),(x,y,.024),.052,"rubber")
            m.rod((x,y,.021),(x,y,.166),.030,"steel",r2=.045)
            m.rod((x,y,.061),(x,y,.082),.040,"gunmetal",n=8)
        for z in (.313,.348,.383,.418,.453):
            m.box((-.145,s*.644,z),(.348,.006,.016),"black")
            m.box((-.145,s*.647,z+.008),(.360,.014,.012),"steel",.005)
    m.box((-.042,0,.511),(.793,1.286,.714),"steel",.025)
    m.box((-.034,0,.173),(.809,1.294,.058),"gunmetal",.012)
    for s in SIDES:
        y = s*.314
        _oven_door(m,.355,y,.466,.611,.458,"steel")
        for i in range(-5,6):
            m.box((.357,y+i*.048,.215),(.008,.033,.017),"black")
    m.box((.361,0,.789),(.060,1.288,.153),"gunmetal",.012)
    m.box((.392,0,.793),(.012,1.247,.115),"reflect",.005)
    for i,angle in enumerate((0,-.45,.93,-1.3,.55,0)):
        y = -.520+i*.208
        _dial(m,.398,y,.793,.034,angle,"red" if i<4 else "black")
        m.ell((.399,y+.066,.812),(.006,.009,.009),"amber" if i==2 else "black",n=12)
        m.box((.400,y+.066,.782),(.005,.034,.009),"gunmetal")
    m.box((-.005,0,.881),(.878,1.328,.056),"steel",.015)
    for x in (-.165,.190):
        for y in (-.427,-.018):
            _burner(m,x,y,.144 if x>0 else .131)
    m.box((.016,.412,.919),(.694,.405,.026),"gunmetal",.010)
    for i in range(18):
        m.box((.004,.242+i*.020,.939),(.640,.012,.020),"black",.005)
    for s in SIDES:
        m.box((.012,.412+s*.205,.942),(.724,.019,.072),"steel",.006)
    m.box((.365,.412,.920),(.055,.408,.020),"black",.005)
    for i in range(12):
        m.box((.365,.247+i*.030,.931),(.047,.009,.007),"steel",.002)
    _hood(m)


LIMITS = (.95, 1.38, 2.25)
ASSETS = (
    ("SM_LD_Cooker1", build_cooker1, LIMITS),
    ("SM_LD_Cooker2", build_cooker2, LIMITS),
    ("SM_LD_Cooker3", build_cooker3, LIMITS),
    ("SM_LD_Cooker4", build_cooker4, LIMITS),
)


if __name__ == "__main__":
    export_assets(ASSETS)
