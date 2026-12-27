"""Level 0: interrupted domestic joinery. X=0 is the paper; the hall is +X."""
from math import cos, pi, sin, tau
from random import Random

from expedition_mesh import Model, bpy


WINDOW = -.265


def _sweep(m, sections, color, cloth=False):
    n = len(sections[0])
    if cloth:
        # Close each pleat independently rather than triangulating across folds.
        end = (len(sections)-1)*n
        caps = [(j, j+1, n-2-j, n-1-j) for j in range(n//2-1)]
        faces = [face[::-1] for face in caps]+[tuple(end+k for k in face) for face in caps]
    else:
        faces = [tuple(reversed(range(n))), tuple(range((len(sections)-1)*n, len(sections)*n))]
    for i in range(len(sections)-1):
        for j in range(n):
            a, b = i*n+j, i*n+(j+1) % n
            faces.append((a, b, b+n, a+n))
    m._surface(color, [p for section in sections for p in section], faces, smooth=cloth)


def _rail(m, left, right, profile, finish, fall=0.):
    # Sample along each run so beads and rebates follow the wall intersection.
    count = max(2, int((right-left)*12))
    sections = []
    for i in range(count+1):
        t = i/count
        y = left+(right-left)*t
        sections.append([(x, y, z+fall*t) for x, z in profile])
    _sweep(m, sections, finish)


def _panels(m):
    # A short stretch of individually raised panels. No backing sheet above the rail.
    edges = (-2.51, -1.88, -1.291, -.692, -.088, .517, 1.125, 1.735, 2.431)
    _rail(m, edges[0], edges[-1], [(-.026,.024),(.068,.024),(.068,.78),(-.026,.78)],
          "neutral_trim")
    for a, b in zip(edges, edges[1:]):
        center = (a+b)/2
        rings = []
        for x, inset in ((.053,.028), (.115,.028), (.115,.043), (.088,.062),
                         (.088,.081), (.105,.103)):
            r, h = (b-a)/2-inset, .304-inset
            rings.append([(x,center+dy,.449+dz) for dy,dz in ((-r,-h),(r,-h),(r,h),(-r,h))])
        _sweep(m, rings, "neutral")
    for y in edges:
        m.box((.073,y,.445), (.106,.057,.625), "neutral_trim", .004)
    _rail(m, -2.603, 2.602, [(-.031,0),(.161,0),(.161,.039),(.139,.05),
          (.139,.133),(.151,.147),(.151,.165),(.136,.176),(.125,.195),
          (.115,.203),(-.031,.203)], "neutral_trim")
    _rail(m, -2.45, 2.59, [(.119,.143),(.155,.143),(.158,.151),
          (.154,.163),(.119,.163)], "khaki")
    _rail(m, -2.6, 2.384, [(-.015,.716),(.133,.716),(.134,.743),(.146,.764),
          (.164,.769),(.164,.79),(.177,.797),(.177,.819),(.158,.833),(-.015,.833)],
          "neutral_trim", -.016)
    _rail(m, -2.53, 2.486, [(.113,.785),(.182,.785),(.187,.791),(.187,.803),
          (.18,.81),(.113,.81)], "white", -.016)


def _joinery(m):
    y = WINDOW
    # The dark stops sit well behind the blind, not on the front of the trim.
    m.box((.016,y,1.533), (.09,1.427,1.319), "black")
    for u in (-.318,.318):
        for z, height in ((1.234,.55),(1.827,.554)):
            m.box((.066,y+u,z), (.016,.598,height), "glass", .003)
    for u in (-.637,0.,.637):
        m.box((.091,y+u,1.527), (.048,.045,1.21), "neutral", .004)
    for z in (.944,1.513,2.117):
        m.box((.094,y,z), (.06,1.29,.038), "khaki", .003)
    for side in (-1,1):
        for x, offset, depth, width, finish in (
                (.125,.675,.298,.085,"leather"), (.244,.666,.067,.044,"khaki"),
                (.148,.747,.35,.088,"white"), (.324,.714,.017,.017,"khaki"),
                (.315,.781,.044,.018,"white"), (.235,.812,.182,.042,"neutral")):
            m.box((x,y+side*offset,1.53), (depth,width,1.301), finish, .003)
        m.box((.304,y+side*.754,2.17), (.072,.149,.133), "white", .006)
        for x,r,finish in ((.337,.048,"khaki"),(.344,.035,"white"),(.353,.012,"khaki")):
            m.rod((x-.008,y+side*.754,2.17), (x+.006,y+side*.754,2.17), r, finish, n=20)
    _rail(m, y-.862, y+.885, [(-.022,2.125),(.31,2.125),(.317,2.14),(.317,2.209),
          (.35,2.232),(.36,2.236),(.36,2.259),(.348,2.268),(-.022,2.268)], "white")
    _rail(m, y-.946, y+.978, [(-.026,.828),(.432,.828),(.457,.837),(.472,.856),
          (.472,.882),(.46,.895),(-.026,.895)], "white", -.006)
    _rail(m, y-.829, y+.828, [(-.015,.748),(.24,.748),(.279,.777),
          (.286,.81),(.339,.821),(.341,.848),(-.015,.848)], "khaki")
    # Paired stops on the meeting rail and a slim bent keeper.
    for u in (-.039,.039):
        m.box((.129,y+u,1.515), (.021,.044,.041), "brass", .004)
    m.tube([(.13,y-.048,1.514),(.151,y-.032,1.519),(.15,y+.042,1.513)],
           .006, "brass", n=6)


def _blinds(m):
    y = WINDOW
    m.box((.192,y,2.088), (.096,1.285,.079), "neutral", .006)
    rng = Random(610)
    # Several thin, cambered slats buckle around the failed ladder cord.
    for i in range(19):
        spans = ((-.636,.635),)
        if i in (10,11,12,13):
            spans = ((-.636,.012-.033*(i-10)), (.268+.05*(i-10),.635))
        if i == 16:
            spans = ((-.636,.087),)
        for left,right in spans:
            sections = []
            for j in range(17):
                u = left+(right-left)*j/16
                t = (u+.636)/1.271
                sag = (.008+i*.0013)*sin(pi*t) + .002*i*t
                if i in (10,11,12,13):
                    sag += ((i-11)*.034 if left < 0 else (i-12)*.032)*(j/16 if left < 0 else 1-j/16)**2
                if i == 16:
                    sag += .227*(j/16)**4
                z = 2.028-i*.044-sag
                x = .187+.009*sin(4*t+i*.27)
                tilt = .49+.12*sin(i*1.7) + (.71*t if i in (8,14,17) else 0.)
                sections.append([(x+dx*cos(tilt)+dz*sin(tilt), y+u,
                                  z-dx*sin(tilt)+dz*cos(tilt)) for dx,dz in
                                 ((-.032,0),(0,.003),(.032,0),(.032,.004),(0,.007),(-.032,.004))])
            _sweep(m, sections, rng.choice(("khaki","khaki","khaki","canvas")))
    for u in (-.49,.487):
        end = 1.175 if u < 0 else 1.129
        for x in (.163,.217):
            m.rod((x,y+u,end), (x,y+u,2.07), .0027, "white", n=6)
    _rail(m, y-.626,y+.628, [(.151,1.161),(.225,1.161),(.225,1.19),(.151,1.19)],
          "neutral", -.052)
    for i in range(2):
        end = 1.025+i*.067
        u = y+.556+.018*i
        m.tube([(.234,u,2.086), (.247,u-.009,1.632), (.238,u-.025,end)], .0022, "khaki", n=6)
        m.rod((.238,u-.025,end-.042), (.238,u-.025,end), .012, "leather", r2=.005, n=10)


def _curtain(m):
    # A short brass pole. Its far end disappears into the paper without a cap.
    _rail(m, -1.644, 1.064, [(.377+.016*cos(tau*i/12),2.409+.016*sin(tau*i/12))
                             for i in range(12)], "brass", -.038)
    m.ell((.377,-1.653,2.409), (.036,.046,.036), "leather", n=16)
    for y in (-1.507,.467):
        z = 2.409-.038*(y+1.644)/2.708
        m.rod((-.018,y,z-.081), (.041,y,z-.081), .049, "leather", n=16)
        m.tube([(.032,y,z-.081),(.283,y,z-.081),(.354,y,z-.062),(.377,y,z)],
               .012, "brass", n=8)
    def cloth(u, t):
        # Gather toward a missing tie, then flare out over an uneven hem.
        gather = sin(pi*t)**2
        y = -1.47+.912*u - gather*(.296*u+.028) + .056*t*sin(5*u)
        pleat = tau*(8*u+.24*t*sin(4*u))
        x = .39+.059*sin(pleat)+.014*cos(2*pleat)+.053*t+.016*sin(t*9+3*u)
        over_sill = max(0., 1-((t-.777)/.175)**2)**2
        x += over_sill*(.517+.023*sin(pleat)-x)
        z = 2.382-.012*u-.038*sin(8*pi*u)**2-.128*sin(pi*u)**2*(1-t)
        z -= t*(1.795+.062*cos(pleat)+.133*u)
        return x,y,z

    # One double-faced pleated sheet with a turned hem and stitched selvedge.
    rows = []
    for j in range(32):
        t = j/31
        front = [cloth(i/80,t) for i in range(81)]
        rows.append(front+[(x-.006,y,z) for x,y,z in reversed(front)])
    _sweep(m, rows, "neutral_trim", cloth=True)
    for i in range(9):
        x,y,top = cloth(i/8,0.)
        z = 2.409-.038*(y+1.644)/2.708
        m.tube([(.377+.028*cos(tau*j/16),y,z+.035*sin(tau*j/16)) for j in range(17)],
               .004, "brass", n=6)
        m.tube([(.377,y,z-.034), (.394,y,top-.006), (x,y,top-.014)],
               .007, "neutral_trim", n=6)
    for t in (.018,.958,.978):
        m.tube([cloth(i/80,t) for i in range(81)], .004, "khaki", n=5)
    for u in (.018,.982):
        m.tube([cloth(u,j/31) for j in range(32)], .004, "canvas", n=5)


def build(m):
    _panels(m)
    _joinery(m)
    _blinds(m)
    _curtain(m)
    # Different heights cross the paper at different stations. Compress the
    # hidden tails rather than flattening vertices onto a coplanar surface.
    stretch = (2.66-.83)/(max(v.co.z for v in m.bm.verts)-.83)
    for v in m.bm.verts:
        x,y,z = v.co
        if z > .83:
            v.co.z = .83+(z-.83)*stretch
        left = max(0., -y-1.22+.216*sin(5*z))
        right = max(0., y-.82+.21*cos(6*z))
        bury = .142*left**2 + .112*right**2
        bury += .55*max(0., y+.23)*max(0., z-1.39)**2
        depth = x-bury
        v.co.x = depth if depth >= 0 else depth/(1-25*depth)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    model = Model()
    build(model)
    model.export("SM_LD_InsetHouse")
