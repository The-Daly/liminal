"""Run py -3.13 -B scripts/model_office_radiator.py, or add --cooler for the hub.

Wallpaper Y=0, front -Y. Origin on the carpet below the centre of the heater.
"""
from math import cos, pi, sin, tau
from random import Random
import sys

from expedition_mesh import Model, bpy
from radiator_sites import BLOCK, MODEL


PAINT = "reflect"
PIPE = "neutral_trim"
PITCH = .074
LOW, HIGH = .246, .758
Y = -.128


def _section(m, x, rng):
    # Two hollow-looking columns curve into one casting at the headers. Leave
    # air between the columns, between sections and behind the whole bank.
    for sign in (-1, 1):
        m.loft([(x, Y+sign*shift, z, w, d) for z, shift, w, d in (
            (.203,.010,.016,.034), (.207,.018,.024,.040),
            (.219,.028,.030,.039), (.242,.034,.033,.037),
            (.269,.041,.032,.032), (.310,.045,.029,.027),
            (.376,.045,.027,.025), (.625,.045,.027,.025),
            (.701,.044,.030,.027), (.735,.040,.032,.032),
            (.762,.034,.033,.037), (.782,.028,.031,.039),
            (.799,.018,.026,.041), (.804,.011,.019,.034))], PAINT, n=14)
        # Subtle raised parting line, ending on the cast shoulders.
        m.loft([(x,Y+sign*d,z,r,r*.76) for z,d,r in (
            (.218,.064,.0018),(.250,.071,.0031),(.302,.071,.0038),
            (.391,.069,.0036),(.621,.069,.0036),(.704,.070,.0038),
            (.752,.071,.0031),(.789,.062,.0017))], PAINT, n=8)
    for z in (LOW,HIGH):
        m.loft([(x+dx,Y,z,r,r) for dx,r in (
            (-.037,.025),(-.032,.033),(-.023,.044),(-.011,.048),
            (.011,.048),(.023,.044),(.032,.033),(.037,.025))], PAINT, axis="x",n=16)
        m.rod((x+.032,Y,z),(x+.037,Y,z),.028,PIPE,n=14)
    # Worn enamel is confined to a few lower seams, not repeated on every fin.
    if rng.random() < .48:
        for i in range(rng.randint(2,4)):
            m.ell((x+rng.uniform(-.006,.006),-.199,.25+rng.uniform(-.008,.023)),
                  (.0028,.0013,rng.uniform(.002,.007)), rng.choice(("rust","neutral")),n=8)


def _screw(m, x, y, z, angle=0):
    m.rod((x,y+.003,z),(x,y-.001,z),.005,"steel",n=10)
    m.box((x,y-.0013,z),(.007,.0008,.0013),"gunmetal",rot=(0,angle,0))


def _supports(m):
    for x in (-.222,.222):
        m.box((x,-.006,.504),(.047,.013,.582),PIPE,.004)
        for z in (LOW,HIGH):
            m.box((x,-.075,z-.037),(.024,.146,.015),"steel",.003)
            m.box((x,-.143,z-.021),(.024,.011,.032),"steel",.003)
            _screw(m,x,-.014,z+.043 if z==LOW else z-.065)


def _valve(m):
    # Brass union, worn square spindle and a five-spoked handwheel.
    x = -.444
    m.ell((x,Y,HIGH),(.038,.029,.032),"brass",n=16)
    for z1,z2,r,key,n in ((.776,.799,.016,"brass",16),(.791,.804,.021,"steel",6),
                          (.803,.837,.008,"gunmetal",8),(.823,.846,.012,"leather",14)):
        m.rod((x,Y,z1),(x,Y,z2),r,key,n=n)
    rim = []
    for i in range(51):
        a = tau*i/50
        r = .045+.003*cos(5*a)
        rim.append((x+r*cos(a),Y+r*sin(a),.838))
    m.tube(rim,.0068,"leather",n=8)
    for i in range(5):
        m.rod((x,Y,.828),rim[10*i],.0055,"leather",r2=.004,n=8)
    m.rod((x,Y,.846),(x,Y,.851),.007,"brass",n=6)


def _pipes(m):
    for side, z in ((-1,HIGH),(1,LOW)):
        # Supply and return turn twice, back towards the paper, then up.
        x = side*.515
        m.rod((side*.345,Y,z),(side*.476,Y,z),.0155,PIPE,n=16)
        for d, w, r, k, n in ((.370,.013,.032,PAINT,16),(.383,.018,.029,"steel",6),
                               (.401,.012,.022,"brass",12),(.464,.018,.022,"steel",8)):
            m.rod((d*side,Y,z),((d+w)*side,Y,z),r,k,n=n)
        path = []
        for i in range(7):
            a = pi*i/12
            path.append((side*(.476+.039*sin(a)),Y+.039*(1-cos(a)),z))
        for i in range(7):
            a = pi*i/12
            path.append((x,-.080+.033*sin(a),z+.033*(1-cos(a))))
        path.append((x,-.047,z+.086))
        m.tube(path,.014,PIPE,n=12)
        m.rod((x,-.047,z+.069),(x,-.047,2.777),.013,PIPE,n=12)
        for base in (z+.072,1.478,2.693):
            m.rod((x,-.047,base),(x,-.047,base+.034),.017,PIPE,n=12)
            m.rod((x,-.047,base),(x,-.047,base+.003),.0176,"neutral",n=12)
        for base in (.951,1.739,2.483):
            m.box((x,-.008,base),(.064,.017,.028),PIPE,.004)
            m.rod((x,-.008,base),(x,-.049,base),.010,"steel",n=10)
            m.rod((x,-.047,base-.009),(x,-.047,base+.009),.0178,"steel",n=12)
            for s in (-1,1):
                _screw(m,x+s*.024,-.017,base,21*side)
        # Capped unused header with a small recessed bleeder.
        h = LOW if side < 0 else HIGH
        m.rod((side*.360,Y,h),(side*.387,Y,h),.030,PAINT,n=16)
        m.rod((side*.387,Y,h),(side*.399,Y,h),.022,"steel",n=6)
        m.rod((side*.399,Y,h),(side*.405,Y,h),.010,"brass",n=6)
    _valve(m)


def _wall_drop(m):
    # An independent dead cable drop, not a switch or a search prompt.
    x, z = -.676, .355
    m.box((x,-.015,z),(.088,.031,.114),"neutral",.006)
    m.box((x,-.034,z),(.084,.012,.109),PIPE,.005)
    m.box((x,-.041,z),(.051,.006,.063),"khaki",.003)
    for side in (-1,1):
        _screw(m,x,-.040,z+side*.042,side*32)
        m.box((x+.011*side,-.045,z+.003),(.004,.004,.017),"sole",.001)
    m.rod((x,-.044,z-.013),(x,-.046,z-.013),.0045,"sole",n=10)
    m.rod((x,-.017,z+.052),(x,-.017,z+.080),.014,"steel",n=10)
    m.tube([(x,-.017,z+.068),(x,-.017,.569),(x-.004,-.014,1.04),
            (x,-.016,1.57),(x+.002,-.017,2.12),(x,-.016,2.57),
            (x,-.026,2.70),(x,-.026,2.776)],.0075,PIPE,n=10)
    for a in (.592,1.105,1.573,2.10,2.586):
        m.box((x,-.012,a),(.031,.025,.013),"neutral",.003)
        _screw(m,x+.010,-.025,a,38)


def build():
    m = Model()
    rng = Random(1317)
    for i in range(10):
        _section(m, (i-4.5)*PITCH, rng)
    _supports(m)
    _pipes(m)
    _wall_drop(m)
    bounds = [(min(v.co[k] for v in m.bm.verts),max(v.co[k] for v in m.bm.verts))
              for k in range(3)]
    print("Office radiator UE bounds (metres)", bounds)
    (x0,x1),(y0,y1),(z0,z1) = bounds
    if not (-.75 <= x0 < x1 <= .75 and -BLOCK[3] <= y0 < y1 < .002
            and .12 < z0 < z1 <= 2.78):
        raise ValueError(bounds)
    return m


def _bottle(m):
    # Inverted returnable jug. The ribs are part of the mould, not separate bands.
    profile = [(1.010,.051), (1.064,.052), (1.073,.058), (1.088,.084),
               (1.111,.124), (1.136,.143), (1.151,.148)]
    for z in (1.157,1.199,1.377,1.419):
        profile.extend(((z,.148),(z+.005,.153),(z+.011,.157),
                        (z+.021,.157),(z+.027,.152),(z+.031,.148)))
    profile.extend(((1.465,.148),(1.478,.142),(1.487,.131),
                    (1.490,.117),(1.487,.105),(1.478,.092),(1.476,.062),
                    (1.483,.030),(1.484,.012)))
    m.loft([(-.033,0,z,r,r) for z,r in profile], "refill_blue", n=48)
    for lo,hi,r,key in ((1.003,1.018,.120,"neutral"), (1.016,1.028,.097,"reflect"),
                        (1.027,1.041,.069,"rubber"), (1.037,1.054,.060,"refill_blue")):
        m.rod((-.033,0,lo),(-.033,0,hi),r,key,n=32)


def _tap(m, y, ink):
    for x1,x2,r,finish,n in ((.044,.066,.033,"rubber",20), (.065,.079,.030,"steel",8),
                              (.074,.138,.017,"reflect",16), (.126,.146,.020,"neutral",16)):
        m.rod((x1,y,.831),(x2,y,.831),r,finish,n=n)
    m.loft([(.147,y,z,r,r) for z,r in ((.774,.012),(.796,.013),(.805,.019),
            (.813,.024),(.844,.024),(.851,.021),(.856,.019))], "reflect", n=20)
    m.rod((.147,y,.773),(.147,y,.781),.014,"steel")
    m.rod((.147,y,.772),(.147,y,.775),.010,"black")
    m.rod((.147,y,.854),(.147,y,.875),.010,"steel")
    m.box((.153,y,.878),(.042,.038,.024),ink,.007)
    m.box((.183,y,.887),(.065,.041,.012),ink,.005,rot=(0,-11,0))
    for i in range(4):
        m.rod((.189+.006*i,y-.014,.894+.0012*i),
              (.189+.006*i,y+.014,.894+.0012*i),.0012,ink,n=6)
    m.rod((.147,y-.021,.876),(.147,y+.021,.876),.004,"steel",n=10)


def cooler():
    """Floor centred, +X tap face, Y width. The tray defines the front edge."""
    m = Model()
    for x in (-.183,.111):
        for y in (-.165,.165):
            m.rod((x,y,0),(x,y,.036),.024,"rubber",n=12)
    for z,w,d,h,key,r in ((.055,.368,.396,.064,"rubber",.012),
                          (.101,.382,.404,.045,"neutral",.011),
                          (.362,.386,.414,.509,"reflect",.026),
                          (.611,.392,.418,.028,"neutral",.009),
                          (.929,.392,.418,.040,"neutral",.010),
                          (.974,.394,.420,.077,"reflect",.019)):
        m.box((-.033,0,z),(w,d,h),key,r)
    m.box((-.083,0,.768),(.284,.402,.322),"neutral_trim",.016)
    m.box((.056,0,.765),(.015,.304,.294),"neutral",.007)
    for s in (-1,1):
        m.box((.096,s*.178,.77),(.124,.056,.318),"reflect",.019)
        m.box((-.031,s*.205,.471),(.168,.008,.055),"neutral",.003)
        m.box((-.031,s*.208,.471),(.138,.004,.034),"gunmetal",.0015)
        for i in range(8):
            z = .157+.023*i
            m.box((-.037,s*.206,z),(.222,.004,.011),"gunmetal",.0015)
            m.box((-.037,s*.207,z+.005),(.229,.006,.005),"neutral_trim",.002)
    # Enamel service panel with stamped vents and paired screw heads.
    m.box((.158,0,.364),(.008,.318,.405),"neutral_trim",.003)
    m.box((.162,0,.364),(.007,.31,.396),"reflect",.003)
    for i in range(6):
        m.box((.166,0,.208+.018*i),(.004,.223,.007),"neutral",.0017)
    for y in (-.135,.135):
        for z in (.18,.548):
            m.rod((.164,y,z),(.168,y,z),.005,"steel",n=10)
    # Removable-looking recessed catch pan and slatted cover.
    m.box((.145,0,.629),(.170,.319,.038),"neutral",.011)
    m.box((.143,0,.648),(.142,.286,.006),"rubber",.002)
    for i in range(-8,9):
        m.box((.143,.016*i,.652),(.142,.008,.005),"steel",.002)
    for y,ink in ((-.076,"red"),(.076,"refill_blue")):
        _tap(m,y,ink)
        m.rod((.161,y,.973),(.166,y,.973),.012,ink,n=16)
    for i in range(9):
        m.box((-.227,0,.191+.039*i),(.006,.302,.016),"gunmetal",.002)
    _bottle(m)
    bounds = [(min(v.co[k] for v in m.bm.verts),max(v.co[k] for v in m.bm.verts))
              for k in range(3)]
    print("Refill cooler UE bounds (metres)", bounds)
    (x0,x1),(y0,y1),(z0,z1) = bounds
    if not (-.23001 <= x0 < x1 <= .23001 and -.21001 <= y0 < y1 <= .21001
            and z0 == 0 and z1 < 1.5):
        raise ValueError(bounds)
    return m


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "--cooler" in sys.argv:
        cooler().export("SM_LD_RefillCooler")
    else:
        build().export("SM_LD_" + MODEL)
