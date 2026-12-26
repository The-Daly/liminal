"""Double-sided archive returns trolley. Metres, floor pivot, push bar at -Y."""
from math import cos, pi, radians, sin
from random import Random

from expedition_mesh import Model, bpy
from model_archive import _binders, _carton, _folders, _label, _packets, _print, _type


DECK = .298
TRAY = .744


def _caster(m, x, y):
    # Offset spindle and dished wheel. The two highest tyre lands touch the floor.
    pivot = y+.043
    m.box((x,pivot,.238),(.169,.172,.018),"steel",.004)
    for dx in (-.065,.065):
        for dy in (-.064,.064):
            m.rod((x+dx,pivot+dy,.222),(x+dx,pivot+dy,.231),.01,"gunmetal",n=6)
    for bottom, top, radius, finish in ((.214,.23,.066,"gunmetal"),
                                        (.204,.216,.061,"steel"),
                                        (.191,.205,.054,"gunmetal")):
        m.rod((x,pivot,bottom),(x,pivot,top),radius,finish,n=20)
    m.box((x,pivot,.19),(.108,.091,.015),"steel",.005)

    def turn(profile, finish, n=24):
        m.loft([(x+offset,y,.084,r,r) for offset,r in profile],finish,axis="x",n=n)

    turn([(-.031,.065),(-.03,.074),(-.023,.082),(-.017,.084),
          (-.005,.084),(-.004,.081),(.004,.081),(.005,.084),
          (.017,.084),(.023,.082),(.03,.074),(.031,.065)],"rubber",32)
    turn([(-.037,.029),(-.034,.041),(-.034,.055),(-.03,.058),
          (.03,.058),(.034,.055),(.034,.041),(.037,.029)],"neutral")
    for side in (-1,1):
        xx = x+.046*side
        m.box((xx,y+.021,.136),(.013,.072,.13),"steel",.005,rot=(-21,0,0))
        m.rod((x,y,.084),(x+.059*side,y,.084),.025,"gunmetal",n=16)
        m.rod((xx,y,.084),(x+.067*side,y,.084),.014,"steel",n=6)
        for j in range(6):
            a = pi*j/3
            cy, cz = y+.043*cos(a), .084+.043*sin(a)
            m.rod((x+.033*side,cy,cz),(x+.035*side,cy,cz),.006,"gunmetal",n=8)
    if y < 0:
        m.box((x,y-.026,.183),(.058,.107,.01),"gunmetal",.003,rot=(11,0,0))
        m.box((x,y-.088,.173),(.084,.046,.012),"rust",.003,rot=(11,0,0))
        for j in range(4):
            m.box((x,y-.103+j*.01,.177+j*.002),(.066,.003,.003),"rubber")


def _shelf(m, rear, end, top):
    length = end-rear
    center = (rear+end)/2
    m.box((0,center,top-.026),(1.014,length,.05),"bntg",.012)
    m.box((0,center,top-.003),(.978,length-.033,.006),"rubber",.002)
    for s in (-1,1):
        x = s*.494
        m.box((x,center,top+.008),(.019,length-.035,.054),"bntg",.005)
        m.rod((x,rear+.012,top+.032),(x,end-.012,top+.032),.007,"steel",n=12)
        m.box((s*.507,center,top-.032),(.012,length-.051,.021),"steel",.003)
        for y in (rear+.082,center,end-.082):
            m.rod((s*.508,y,top-.03),(s*.518,y,top-.03),.009,"gunmetal",n=6)
        for y in (rear+.034,end-.034):
            m.ell((s*.483,y,top-.022),(.046,.043,.033),"rubber",n=16)
    for y in (rear+.014,end-.014):
        m.box((0,y,top+.011),(.971,.023,.052),"bntg",.005)


def _frame(m):
    _shelf(m,-.99,1.006,DECK)
    _shelf(m,-.964,.048,TRAY)
    for s in (-1,1):
        for y in (-.821,.799):
            _caster(m,s*.382,y)
        for y in (-.933,.021):
            x = s*.446
            m.rod((x,y,DECK),(x,y,TRAY),.021,"steel",n=16)
            for z in (DECK,TRAY-.092):
                m.rod((x,y,z),(x,y,z+.044),.027,"gunmetal",n=16)
                m.rod((x,y,z+.035),(x,y,z+.041),.028,"steel",n=16)
        m.rod((s*.446,.968,DECK),(s*.446,.968,.625),.017,"steel")
        m.box((s*.51,-.455,.706),(.013,.366,.068),"gunmetal",.005)
        m.box((s*.518,-.455,.706),(.006,.331,.054),"white",.002)
        for y in (-.592,-.318):
            m.rod((s*.52,y,.706),(s*.526,y,.706),.006,"steel",n=8)
    for z in (.458,.625):
        m.rod((-.45,.968,z),(.45,.968,z),.018,"bntg")

    # A single bent handle, with a short kick out from the loaded shelf for knuckles.
    path = []
    for s in (-1,1):
        side = [(s*.446,-.933,.732),(s*.446,-.933,.871),
                (s*.446,-.943,.922),(s*.446,-.982,1.013)]
        for j in range(7):
            a = j*pi/12
            side.append((s*(.367+.079*cos(a)),-.982,1.074+.079*sin(a)))
        path.extend(side if s < 0 else reversed(side))
    m.tube(path,.021,"steel",n=20)
    m.rod((-.356,-.982,1.153),(.356,-.982,1.153),.032,"rubber",n=24)
    for s in (-1,1):
        for j in range(7):
            x = s*(.232+.018*j)
            m.rod((x-.003,-.982,1.153),(x+.003,-.982,1.153),.0335,"black",n=20)
        m.rod((s*.351,-.982,1.153),(s*.367,-.982,1.153),.033,"gunmetal",n=20)
    m.rod((-.446,-.933,.853),(.446,-.933,.853),.012,"steel")


def _binder_bin(m, x, y, z, code, band, rng):
    # Shallow opening at the spine side, high cheek boards towards the back.
    m.box((x+.187,y,z+.008),(.374,.437,.016),"canvas")
    m.box((x+.366,y,z+.146),(.014,.438,.292),"khaki",.003)
    for s in (-1,1):
        edge = y+s*.224
        profile = [(0,0),(.374,0),(.374,.295),(.269,.295),
                   (.112,.132),(.017,.132),(0,.115)]
        points = [(x+d,edge+t,z+h) for t in (-.005,.005) for d,h in profile]
        n = len(profile)
        faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        for j in range(n):
            k = (j+1)%n
            faces.append((j,k,k+n,j+n))
        m._surface("khaki",points,faces,smooth=False)
    m.box((x+.006,y,z+.061),(.012,.442,.122),"khaki",.003)
    m.box((x-.002,y,z+.115),(.006,.431,.012),band)
    _label(m,x,y,z+.059,code,band)
    _binders(m,x+.047,y,z+.016,code,band,rng)


def _stamped_stack(m, x, y, z, stamp, rng):
    # Paper edges creep away from the kraft board. Local +X is the top of the page.
    m.box((x,y,z+.008),(.361,.294,.016),"leather",.005)
    z += .016
    for _ in range(7):
        m.box((x+rng.uniform(-.01,.012),y+rng.uniform(-.012,.012),z+.004),
              (.318,.244,.008),rng.choice(("white","white","khaki")),
              rot=(0,0,rng.uniform(-8,8)))
        z += .008
    m.box((x,y,z+.001),(.317,.242,.002),"white")
    z += .002
    m.box((x+.111,y,z+.0005),(.012,.202,.001),"bntg")
    for j in range(9):
        width = rng.uniform(.095,.197)
        m.box((x+.087-.014*j,y-.099+width/2,z+.0005),(.002,width,.001),"neutral")
    angle = radians(-12)

    def ink(u,v,d):
        return (x-.094+v*cos(angle)-u*sin(angle), y+.024+u*cos(angle)+v*sin(angle), z+d)

    for s in (-1,1):
        m.box(ink(.067*s,0,.0005),(.047,.002,.001),"rust",rot=(0,0,-12))
        m.box(ink(0,.023*s,.0005),(.002,.134,.001),"rust",rot=(0,0,-12))
    verts,faces = _type(stamp)
    m._surface("rust",[ink(u*.037,v*.037,.00055+d*.037) for u,v,d in verts],
               faces,smooth=False)
    m.box((x+.146,y,z+.003),(.034,.082,.006),"steel",.002)
    m.tube([(x+.14,y-.023,z+.005),(x+.166,y-.023,z+.018),
            (x+.166,y+.023,z+.018),(x+.14,y+.023,z+.005)],.002,"gunmetal",n=8)


def _load(m, rng, far):
    # Author both banks facing -X. Turn the far bank as a unit, lettering included.
    sign = -1 if far else 1
    _print(m,"MAIL 07",-.5213,-.455*sign,.706,.047)
    _carton(m,-.455,sign*.266,DECK,"S4","meg",rng)
    _folders(m,-.446,sign*.266,DECK+.315,"S5","patch",rng)
    _carton(m,-.442,sign*.716,DECK,"E2","bntg",rng)
    if far:
        _stamped_stack(m,-.23,sign*.716,DECK+.315,"FILED",rng)
        _packets(m,-.416,sign*-.66,DECK,rng)
        _folders(m,-.453,sign*-.21,DECK,"M1","meg",rng)
        _binder_bin(m,-.434,sign*-.654,TRAY,"A3","bntg",rng)
        _folders(m,-.459,sign*-.195,TRAY,"I4","patch",rng)
    else:
        _binder_bin(m,-.443,.716,DECK+.315,"E3","bntg",rng)
        _folders(m,-.424,-.654,DECK,"W6","patch",rng)
        _packets(m,-.429,-.21,DECK,rng)
        _binder_bin(m,-.443,-.654,TRAY,"A4","meg",rng)
        _stamped_stack(m,-.258,-.193,TRAY,"VOID",rng)


def build(m):
    rng = Random(710)
    _load(m,rng,True)
    for v in m.bm.verts:
        v.co.x, v.co.y = -v.co.x, -v.co.y
    _load(m,rng,False)
    _frame(m)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model()
    build(model)
    model.export("SM_LD_Cart")
