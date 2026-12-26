"""Four-drawer archive cabinet. Floor-center pivot, front +X, metres.

Run py -3.13 scripts/model_office_cabinets.py with Saved/ModelTools.
"""

from random import Random

from model_service_props import export_assets


def _screw(m, x, y, z, angle=25):
    m.rod((x-.001,y,z), (x+.002,y,z), .005, "steel", r2=.0038, n=12)
    m.box((x+.002,y,z), (.0006,.006,.0012), "black", rot=(angle,0,0))


def _pull(m, x, z):
    """Flared cast feet, curved shoulders and a slightly bowed hand grip."""
    for side in (-1, 1):
        y = side*.120
        m.box((x+.005,y,z), (.011,.048,.071), "gunmetal", .005)
        for sign in (-1, 1):
            _screw(m, x+.011, y, z+sign*.024, side*sign*38)
        m.loft([(x+.008,y,z,.021,.018), (x+.015,y,z,.020,.017),
                (x+.020,y,z,.014,.012), (x+.030,y,z,.010,.010)],
               "steel", axis="x", n=20)
        m.tube([(x+d,side*u,z) for d,u in ((.025,.120),(.033,.120),(.041,.118),
                (.048,.113),(.052,.106),(.053,.097),(.053,.089))], .0098, "steel", n=16)
    m.loft([(x+d,y,z,r,h) for d,y,r,h in (
        (.053,-.095,.0095,.0095),(.053,-.087,.010,.011),(.054,-.082,.010,.013),
        (.055,-.053,.011,.014),(.055,0,.011,.013),(.055,.053,.011,.014),
        (.054,.082,.010,.013),(.053,.087,.010,.011),(.053,.095,.0095,.0095))],
        "steel", axis="y", n=24)
    for side in (-1,1):
        m.rod((x+.053,side*.089,z), (x+.053,side*.085,z), .011, "gunmetal")


def _card(m, x, z, rng):
    m.box((x+.003,0,z), (.008,.212,.069), "gunmetal", .003)
    m.box((x+.008,0,z), (.003,.171,.049), "khaki", .001)
    for side in (-1,1):
        m.box((x+.010,0,z+side*.026), (.009,.182,.008), "steel", .003)
        m.box((x+.009,side*.088,z), (.008,.007,.052), "steel", .002)
        _screw(m, x+.007, side*.098, z)
    m.box((x+.010,-.066,z), (.001,.024,.034), "rust")
    for row in range(3):
        width = rng.uniform(.046,.112)
        m.box((x+.010,-.043+width/2,z+.011-row*.011),
              (.001,width,.0025), "gunmetal", rot=(rng.uniform(-2,2),0,0))


def _files(m, x, z, rng):
    # Spine-forward binders on one side of a steel divider, staggered
    # suspension folders on the other. Only exposed paper edges need leaves.
    m.box((x-.208,-.010,z-.005), (.354,.006,.250), "gunmetal", .002)
    for i, color in enumerate(("bntg","leather","trim","rust","bntg")):
        y = -.286 + i*.061
        spine = x - rng.uniform(.042,.085)
        high = z + rng.uniform(.104,.138)
        low = z-.126
        middle = (high+low)/2
        m.box((spine-.133,y,middle), (.250,.048,high-low-.012), "white", .002)
        for s in (-1,1):
            m.box((spine-.133,y+s*.026,middle), (.266,.004,high-low), color, .0015)
        m.box((spine-.006,y,middle), (.016,.056,high-low), color, .007)
        m.box((spine+.002,y,high-.053), (.002,.040,.078), "khaki")
        for j in range(3):
            m.box((spine+.003,y,high-.026-j*.009), (.001,.029,.002), "black")
        m.rod((spine,y,low+.042), (spine+.005,y,low+.042), .011, "steel")
        m.rod((spine+.004,y,low+.042), (spine+.006,y,low+.042), .008, "black")
        for j in range(6):
            m.box((spine-.132,y-.020+j*.008,high-.006), (.235,.001,.001), "neutral")
    for y in (.007,.312):
        m.rod((x-.38,y,z+.070), (x-.021,y,z+.070), .004, "steel")
    for i in range(9):
        u = x-.041-.020*i
        color = ("khaki","neutral","trim")[i%3]
        m.box((u,.160,z-.027), (.015,.291,.198), "white", .001)
        for side in (-1,1):
            m.box((u+side*.008,.160,z-.027), (.0015,.296,.212), color)
        m.box((u,.160,z+.077), (.004,.323,.006), color, .001)
        tab = .056 + (i%3)*.097
        m.box((u-.008,tab,z+.092), (.003,.082,.035), color, .001)
        m.box((u-.006,tab,z+.096), (.001,.071,.016), "white")
        m.box((u-.005,tab,z+.096), (.001,rng.uniform(.023,.052),.003), "gunmetal")
        for j in range(4):
            m.box((u-.005+j*.003,.159,z+rng.uniform(.073,.091)),
                  (.0008,rng.uniform(.238,.286),.027), "white", rot=(rng.uniform(-3,3),0,0))


def _drawer(m, index, extension, rng):
    x = .224 + extension
    z = .242 + .323*index
    m.box((x-.012,0,z), (.024,.692,.310), "neutral", .008)
    m.box((x-.002,0,z), (.007,.661,.281), "khaki", .003)
    m.box((x+.001,0,z), (.004,.652,.272), "neutral", .0018)
    _pull(m, x, z-.043)
    _card(m, x+.003, z+.060, rng)
    # Thumb catch and paint worn down at the slide release.
    m.box((x+.005,.271,z-.043), (.011,.061,.044), "gunmetal", .005)
    m.box((x+.014,.274,z-.043), (.015,.043,.032), "steel", .006)
    for j in range(5):
        m.box((x+.022,.260+j*.007,z-.043), (.002,.002,.019), "gunmetal")
    for _ in range(7):
        m.box((x+.003,rng.uniform(-.28,.28),z+rng.uniform(-.133,-.105)),
              (.001,rng.uniform(.008,.042),.0016), rng.choice(("steel","rust")),
              rot=(rng.uniform(-20,20),0,0))
    if index == 3:
        for d, r, color in ((.008,.024,"gunmetal"),(.012,.020,"steel"),(.014,.013,"brass")):
            m.rod((x+.002,.273,z+.074), (x+d,.273,z+.074), r, color, n=24)
        m.box((x+.014,.273,z+.074), (.002,.004,.017), "black", rot=(14,0,0))
    if extension:
        m.box((x-.292,0,z-.132), (.549,.661,.012), "gunmetal", .003)
        for s in (-1,1):
            m.box((x-.292,s*.325,z-.027), (.549,.010,.217), "neutral", .003)
            m.box((x-.292,s*.324,z+.080), (.549,.015,.014), "steel", .005)
            for y,h,w,c in ((.331,-.072,.048,"gunmetal"),(.336,-.071,.026,"steel"),
                            (.340,-.071,.009,"black")):
                m.box((x-.280,s*y,z+h), (.514,.006,w), c, .002)
            for d in (.049,.112):
                m.rod((x-d,s*.338,z-.071), (x-d,s*.345,z-.071), .007,"steel",n=10)
        _files(m, x, z, rng)


def build(m):
    rng = Random(7014)
    # The shell ends behind the pulls. The top drawer's 160 mm travel
    # brings its grip exactly to +450 mm, opposite the -450 mm rear fold.
    m.box((-.118,0,.038), (.613,.711,.076), "gunmetal", .008)
    m.box((-.115,0,.074), (.661,.744,.024), "neutral", .006)
    m.box((-.440,0,.734), (.020,.739,1.316), "neutral", .006)
    m.box((-.115,0,1.406), (.670,.750,.028), "neutral", .009)
    m.box((-.110,0,1.370), (.647,.735,.048), "neutral", .006)
    for side in (-1,1):
        m.box((-.112,side*.362,.739), (.656,.020,1.312), "neutral", .006)
        m.box((.200,side*.360,.730), (.038,.029,1.308), "khaki", .006)
        for x in (-.412,.174):
            m.box((x,side*.371,.728), (.017,.007,1.246), "khaki", .003)
            for z in (.117,.735,1.330):
                m.rod((x,side*.372,z), (x,side*.375,z), .005, "steel", n=10)
        for z in (.175,1.305):
            m.box((-.119,side*.372,z), (.536,.005,.012), "neutral", .002)
    for i, travel in enumerate((0,.074,0,.160)):
        m.box((.133,0,.083+.323*i), (.143,.708,.012), "gunmetal", .003)
        _drawer(m, i, travel, rng)


if __name__ == "__main__":
    export_assets((("SM_LD_FileCabinet", build, (.90,.75,1.42)),))
