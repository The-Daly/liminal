"""Standing Service Halls uniforms. Local meters, -X forward, +Z up."""

from math import ceil, cos, dist, exp, radians, sin, tau


# Per side (-Y, +Y): ankle X, stance half-width, toe-out, knee X,
# elbow XYZ, wrist XYZ and hand inclination from hanging vertically.
_POSES = (
    (  # Patrol: planted, one hand just ahead of the belt line.
        (.052, .155, 13, .006, (.032, .258, 1.106), (-.053, .274, .851), 12),
        (-.061, .148, 8, -.061, (.018, .263, 1.108), (-.193, .211, .973), 51),
    ),
    (  # Worker: weight over the near leg, easy bend in both elbows.
        (-.038, .103, 9, -.046, (.028, .254, 1.110), (-.089, .252, .874), 20),
        (.102, .168, 18, .021, (.080, .249, 1.120), (.021, .274, .859), 5),
    ),
    (  # Scout: split stance, leading forearm lifted.
        (-.124, .142, 5, -.098, (.008, .264, 1.119), (-.232, .187, 1.066), 78),
        (.110, .124, 12, .016, (.079, .260, 1.116), (-.009, .264, .866), 16),
    ),
)


def _hem_drop(angle, variant):
    # Rear storm tail, short over the hips; the worker's coat hangs longest.
    return ((.017, .039, .012)[variant] * (.5+.5*cos(angle))**2
            + .006*sin(3*angle + variant) - .004*sin(angle))


def _cloth(m, rings, color, side, variant, folds, frame=None, n=32, coat=False):
    """Sweep a cut with shallow longitudinal flutes and localized compression.

    Folds are (station, azimuth from the front, bias, relief) in metres/degrees.
    Upright cuts use Z; sleeves use distance along the forearm from the cuff.
    """
    u, v = frame or ((1, 0, 0), (0, 1, 0))
    rows = [rings[0]]
    for a, b in zip(rings, rings[1:]):
        steps = max(1, ceil(dist(a[:3], b[:3]) / .0068))
        for i in range(1, steps + 1):
            rows.append(tuple(x + (y-x)*i/steps for x, y in zip(a, b)))

    points, faces = [], []
    phase = side*.72 + variant*.94
    for i, row in enumerate(rows):
        h = dist(row[:3], rows[0][:3]) if frame else row[2]
        fade = min(1, i/3, (len(rows)-1-i)/3)
        for j in range(n):
            a = tau*j/n
            # Mirror the cut, but vary the gathering on opposite limbs.
            theta = side*(a - tau/2)
            # Broad twisting planes between stress points, with a tighter
            # return crease on the compressed side of each diagonal dart.
            dr = .0021*sin(4*theta + h*8 + phase) + .0013*sin(7*theta - 11*h)
            for station, angle, bias, depth in folds:
                if abs(h-station) > abs(bias)+.052:
                    continue
                arc = theta - radians(angle)
                arc += .21*sin(phase+station*21)
                d = h - station - bias*sin(arc) - .007*sin(phase+2*arc)
                width = .013 + .003*cos(arc+phase+station*24)
                t = d/width
                dr += depth * ((1+cos(arc))*.5)**4 * (
                    1.30*exp(-t*t) - .66*exp(-((t-1.07)/.66)**2)
                    + .30*exp(-((t-2.1)/.65)**2))
            if coat:
                # Keep the zip flat and let bias folds gather under the belt.
                dr *= 1 - .9*exp(-(theta/.17)**2)
                dr -= .006*exp(-((h-1.013)/.028)**2)
                dr += .005*cos(8*a+phase+6*h)*max(0, 1-(h-rings[0][2])/.143)
            dr = max(-.006, min(.011, dr))
            du, dv = (row[3]+dr*fade)*cos(a), (row[4]+dr*fade)*sin(a)
            x, y, z = (row[k]+u[k]*du+v[k]*dv for k in range(3))
            if coat:
                z -= _hem_drop(a, variant)*max(0, 1-(h-rings[0][2])/.156)**2
            points.append((x, y, z))
            if i:
                p, q = (i-1)*n+j, (i-1)*n+(j+1)%n
                faces.append((p, q, q+n, p+n))
    faces.extend((tuple(reversed(range(n))), tuple(range(len(points)-n, len(points)))))
    if hasattr(m, "_surface"):
        m._surface(color, points, faces)
    else:
        # The source-only model probe implements just the primitive API.
        m.loft(rings, color, n=n)
    return points[n//4 if side > 0 else 3*n//4::n]


def _coat(m, variant):
    hem = (.849, .827, .878)[variant]
    # Full cut over the seat, drawn-in middle, then a shallow shoulder slope.
    # Shift the ring centers at the waist to break up horizontal creases.
    shell = [
        (.010, 0, hem, .154, .203),
        (.010, 0, hem + .016, .160, .209),
        (.008, 0, .918, .154, .204),
        (.004, .002, .956, .153, .197),
        (.006, .003, .988, .144, .188),
        (.001, .005, 1.010, .146, .187),
        (.003, -.001, 1.026, .140, .182),
        (.004, -.004, 1.047, .135, .175),
        (.003, -.002, 1.068, .135, .175),
        (.006, .001, 1.087, .141, .180),
        (.001, .003, 1.103, .144, .181),
        (.001, .002, 1.119, .139, .179),
        (.004, 0, 1.154, .139, .184),
        (.003, 0, 1.218, .142, .196),
        (0, 0, 1.278, .145, .205),
        (.002, 0, 1.329, .144, .207),
        (.004, 0, 1.367, .138, .216),
        (.005, 0, 1.398, .123, .224),
        (.005, 0, 1.417, .110, .208),
        (.004, 0, 1.434, .100, .168),
        (.002, 0, 1.449, .089, .115),
        (0, 0, 1.457, .081, .085),
    ]
    shell = [(x, y, z, rx, ry*(1-.065*exp(-((z-1.064)/.135)**2)))
             for x, y, z, rx, ry in shell]
    _cloth(m, shell, "fabric", 1, variant, (
        (.928, 34, -.041, .006), (.956, -39, .049, .006),
        (.997, 22, .047, .005), (1.040, -27, -.035, .006),
        (1.085, 45, -.043, .005), (1.115, -37, .029, .005),
        (1.022, 150, -.052, .006), (1.088, 212, .052, .006),
        (1.239, 66, -.064, .005), (1.268, -62, .071, .005),
        (1.339, 138, -.048, .004), (1.354, -129, .056, .004),
    ), n=48, coat=True)
    hemline = [(.010+.156*cos(a), .204*sin(a), hem+.004-_hem_drop(a,variant))
               for a in (tau*i/48 for i in range(49))]
    m.tube(hemline, .004, "trim", n=7)
    m.tube([(x*1.025,y*1.025,z+.009) for x,y,z in hemline], .0015, "fabric", n=5)

    # Standing collar. The final black inset is the mating surface for the neck.
    m.loft([(0, 0, 1.420, .096, .122), (0, 0, 1.447, .101, .115),
            (0, 0, 1.467, .099, .109), (0, 0, 1.481, .095, .104),
            (0, 0, 1.487, .093, .101)], "trim")
    m.loft([(0, 0, 1.486, .093, .101), (0, 0, 1.490, .089, .097)], "black")

    # A concealed center zip under a lapped flap, cut to the same profile.
    placket = [(x - rx, 0, z, .007, .017) for x, _, z, rx, _ in shell
               if z <= 1.417]
    placket += [(-.100, 0, 1.445, .006, .016), (-.096, 0, 1.476, .006, .015)]
    m.loft(placket, "fabric", n=10)
    m.tube([(x - .004, -.014, z) for x, _, z, *_ in placket], .0025, "trim", n=6)
    for index in (1, 5, 9, 13, 16):
        x, _, z, *_ = placket[index]
        m.rod((x - .006, .003, z), (x - .009, .003, z), .0055, "rubber", n=8)
    m.box((-.108, -.006, 1.456), (.010, .012, .019), "gunmetal")
    m.tube([(-.112, -.006, 1.455), (-.119, -.003, 1.441),
            (-.124, .005, 1.421)], .003, "black", n=6)

    for s in (-1, 1):
        # Raglan join from the neck down around the armpit.
        m.tube([(-.058, s*.092, 1.444), (-.076, s*.133, 1.415),
                (-.086, s*.158, 1.370), (-.082, s*.167, 1.322),
                (-.061, s*.181, 1.269)], .0035, "trim", n=7)
        m.tube([(.060, s*.090, 1.444), (.087, s*.125, 1.412),
                (.097, s*.151, 1.365), (.084, s*.171, 1.321),
                (.065, s*.182, 1.265)], .003, "trim", n=6)
        pocket = [(-.124, s*.081, 1.014), (-.120, s*.104, .982),
                  (-.110, s*.133, .947), (-.095, s*.156, .912),
                  (-.081, s*.173, .887)]
        m.tube(pocket, .010, "fabric", n=9)
        m.tube([(x - .006, y + s*.006, z) for x, y, z in pocket],
               .004, "black", n=6)
        m.box((-.132, s*.090, 1.003), (.009, .013, .026), "trim",
              rot=(s*29, 0, -s*24))


def _boot(m, s, ax, ay, toe):
    # Offset each cross section along the turned foot, keeping the ankle fixed.
    yaw = -s * toe
    c, t = cos(radians(yaw)), sin(radians(yaw))

    def at(x, y, z):
        return ax + x*c - y*t, s*ay + x*t + y*c, z

    for x, width in ((-.174, .081), (-.143, .106), (-.111, .115),
                     (-.079, .113), (-.047, .098), (.018, .092), (.049, .082)):
        for side in (-1, 1):
            m.box(at(x, side*width*.245, .010), (.022, width*.50, .020),
                  "sole", rot=(0, 0, yaw+side*(11 if x < 0 else -10)))

    # Build along X so the forefoot can flare, narrow at the arch, then
    # widen again under the heel. The toe rolls upward clear of the floor.
    for material, profile in (
        ("sole", [(-.211, .047, .021, .010), (-.195, .039, .051, .021),
                  (-.158, .033, .067, .024), (-.105, .033, .072, .024),
                  (-.061, .033, .066, .023), (-.016, .041, .059, .020),
                  (.012, .033, .061, .024), (.052, .033, .060, .024),
                  (.073, .034, .047, .021), (.079, .038, .025, .016)]),
        ("leather", [(-.208, .061, .022, .012), (-.192, .067, .046, .029),
                     (-.159, .070, .062, .039), (-.118, .074, .068, .045),
                     (-.082, .082, .066, .053), (-.043, .095, .062, .069),
                     (-.007, .100, .060, .071), (.047, .090, .058, .061),
                     (.069, .080, .045, .053), (.076, .074, .031, .042)]),
        ("rubber", [(-.214, .056, .021, .012), (-.205, .063, .044, .024),
                    (-.184, .068, .056, .035), (-.154, .070, .066, .042),
                    (-.140, .070, .067, .044)]),
    ):
        m.loft([(*at(x, 0, z), ry, rz) for x, z, ry, rz in profile],
               material, axis="x", n=22)

    m.loft([(*at(.005, 0, .066), .069, .058), (*at(.003, 0, .121), .073, .061),
            (*at(0, 0, .160), .066, .059), (*at(0, 0, .210), .069, .063)],
           "leather", n=16)
    m.loft([(*at(0, 0, .177), .069, .062), (*at(0, 0, .190), .076, .067),
            (*at(0, 0, .208), .074, .067)], "rubber", n=16)
    # A gusseted tongue backs the open lacing channel. Lace over the
    # curved instep, not straight through it between the eyelets.
    stations = ((-.129,.116), (-.109,.127), (-.092,.141),
                (-.079,.159), (-.074,.178), (-.075,.197))
    m.loft([(*at(x+.014,0,z),.018,.032) for x,z in stations],
           "rubber", n=16)
    for side in (-1, 1):
        m.tube([at(x, side*y, z) for x, y, z in
                [(-.139, .062, .072), (-.090, .064, .065), (-.047, .057, .071),
                 (.005, .060, .084), (.051, .055, .115)]], .004, "rubber", n=6)
        m.tube([at(x+.011,side*.035,z-.010) for x,z in stations],.011,"leather",n=9)
        m.tube([at(x+.009,side*.044,z-.007) for x,z in stations],.0018,"rubber",n=5)
        m.tube([at(x,side*y,.050) for x,y in
                ((-.199,.047),(-.158,.064),(-.102,.069),(-.024,.059),(.056,.057))],
               .0022,"leather",n=6)
        lace = []
        for i, (x, z) in enumerate(stations):
            y = side * (-1 if i % 2 else 1) * .029
            m.rod(at(x+.009,y,z-.009), at(x,y,z), .0052, "gunmetal", n=9)
            if i:
                px,pz = stations[i-1]
                lift = .010+side*.0026
                lace.append(at((px+x)/2-lift, 0, (pz+z)/2+lift*.72))
            lace.append(at(x, y, z))
        m.tube(lace, .0029, "black", n=7)
    m.tube([at(.065, -.012, .164), at(.078, -.012, .217),
            at(.078, .012, .217), at(.065, .012, .164)], .006, "canvas", n=7)


def _panel(m, color, surface, rows, columns=12):
    """Turn a curved cut back into the lining along all four edges."""
    points, faces = [], []
    stride = columns+1
    for i, row in enumerate(rows):
        for j in range(stride):
            k = len(points)
            u = 2*j/columns-1
            for backing in (False, True):
                points.append(surface(u, row, backing))
            if i and j:
                a, b = k-2*stride, k-2
                faces.extend(((a-2, a, k, b), (a-1, b+1, k+1, a+1)))
            if i and j in (0,columns):
                faces.append((k-2*stride, k, k+1, k-2*stride+1))
            if j and i in (0,len(rows)-1):
                faces.append((k-2, k, k+1, k-1))
    m._surface(color, points, faces)


def _knee(m, center, s, variant):
    # Taper above the shin. The side darts open towards the outer seam,
    # while the facing stays clear of the inside bend of the knee.
    def pad(u, row, backing=False):
        z, width, rise = row
        z += .007*u*s + (.008 if z < .50 else -.009)*u*u
        x,y = center(z)
        a = u*width
        radius = .059 if backing else rise
        return x-radius*cos(a), y+.068*sin(a), z

    rows = ((.414,.57,.064),(.427,.81,.070),(.455,.96,.075),
            (.478,1.02,.078),(.488,1.09,.076),(.502,1.13,.082),
            (.526,1.12,.083),(.548,1.05,.079),(.575,.99,.078),
            (.588,.83,.076),(.597,.61,.073))
    _panel(m,"rubber" if variant == 0 else "leather",pad,rows)
    for sign in (-1,1):
        m.tube([pad(.91*sign,row) for row in rows],.0017,"leather",n=5)
    # Separate patella and shin flanges on the heavy kit. The other two
    # roles use darted fabric faces rather than rigid discs.
    face = ("leather", "khaki", "canvas")[variant]
    for cut in (((.431,.45,.074),(.441,.65,.078),(.466,.75,.081),(.476,.69,.081)),
                ((.494,.68,.083),(.511,.87,.089),(.533,.85,.088),
                 (.551,.76,.084),(.568,.56,.082))):
        _panel(m,face,pad,cut)
        if variant == 0:
            m.tube([pad(u,cut[1]) for u in (-.68,-.35,0,.35,.68)],.002,"rubber",n=6)


def _leg(m, variant, s, pose, foot=None):
    ax, ay, toe, kx = pose[:4]
    _boot(foot if foot is not None else m, s, ax, ay, toe)
    ky = .094 + (ay - .094) * .57
    cloth = ("canvas", "khaki", "canvas")[variant]

    def center(z):
        if z < .50:
            f = (.50 - z) / .32
            return kx + (ax - kx)*f, s*(ky + (ay - ky)*f)
        f = (z - .50) / .40
        return kx + (.009 - kx)*f, s*(ky + (.092 - ky)*f)

    # Blousing at the boot, calf belly, bent knee, quadriceps and seat.
    cut = [
        (.185, .000, .066, .058), (.202, .000, .067, .060),
        (.219, -.003, .072, .063), (.240, .002, .063, .055),
        (.262, .006, .061, .054), (.287, .010, .062, .055),
        (.334, .017, .068, .059), (.372, .017, .071, .062),
        (.405, .012, .068, .060), (.434, .006, .064, .056),
        (.462, .001, .062, .055), (.492, -.004, .068, .059),
        (.516, -.006, .070, .060), (.542, -.004, .068, .059),
        (.560, -.002, .070, .062), (.582, .000, .072, .064),
        (.613, -.002, .078, .068), (.689, -.006, .088, .075),
        (.766, -.005, .095, .080), (.823, .005, .102, .086),
        (.880, .013, .110, .091), (.934, .015, .109, .089),
    ]
    rings = []
    for z, dx, rx, ry in cut:
        x,y = center(z)
        # Bias the calf mass back and in, and the outer quad forward.
        calf = exp(-((z-.364)/.069)**2)
        thigh = exp(-((z-.683)/.106)**2)
        ease = (.006,.009,.003)[variant]*exp(-((z-.25)/.05)**2)
        rings.append((x+dx-.005*thigh, y+s*(.004*thigh-.003*calf),
                      z,rx+ease+.003*thigh,ry+ease+.004*calf+.003*thigh))
    seam = _cloth(m, rings, cloth, s, variant, (
        (.222, 28, .023, .008), (.240, 196, -.021, .007),
        (.251, -20, -.028, .006), (.280, 115, .035, .005),
        (.303, 16, .043, .004), (.399, 51, -.046, .004),
        (.438, 6, .024, .006), (.455, 180, -.020, .007),
        (.486, 150, .027, .006), (.519, 212, -.029, .007),
        (.554, 108, .035, .005), (.574, -35, .026, .007),
        (.601, 16, -.032, .006), (.666, -29, .057, .004),
        (.753, 171, -.047, .005), (.798, -44, -.054, .006),
    ))
    m.tube([p for p in seam if .207 < p[2] < .617], .002, "leather", n=6)

    _knee(m, center, s, variant)
    if variant == 1:
        for z, color in ((.310, "trim"), (.329, "reflect")):
            m.loft([(center(h)[0] + .016, center(h)[1], h, .070, .062)
                    for h in (z, z + .016)], color, n=24)

    # Biased bellows pocket. Keep the front corner low for hand access.
    def pocket(u, row, backing=False):
        z,width,offset = row
        z += .013*u + s*.006 + (.004*u*u if z < .675 else 0)
        x,y = center(z)
        angle = u*width-.29
        depth = .060 if backing else offset-.006*exp(-(u/.17)**2)
        return x-.008+(depth+.008)*sin(angle), y+s*depth*cos(angle), z

    bag = ((.616,.48,.082),(.625,.62,.089),(.651,.66,.095),(.682,.66,.093),
           (.726,.65,.096),(.758,.61,.089),(.775,.54,.083))
    flap = ((.719,.45,.101),(.725,.64,.106),(.740,.67,.103),
            (.773,.63,.096),(.784,.58,.088))
    _panel(m,cloth,pocket,bag)
    _panel(m,"fabric" if variant == 2 else cloth,pocket,flap)
    m.tube([pocket(i/6,flap[0]) for i in range(-6,7)], .002, "leather", n=5)
    for u in (-.68,.68):
        x,y,z = pocket(u,flap[1])
        m.rod((x,y-s*.003,z), (x,y+s*.003,z), .005, "gunmetal", n=9)


def _glove(m, s, wrist, angle):
    wx, wy, wz = wrist
    c, t = cos(radians(angle)), sin(radians(angle))

    # The index edge rotates upward as the hand lifts. Positive depth is
    # on the back of the hand; fingertips flex inward toward the palm.
    def at(length, edge=0, depth=0):
        return wx - t*length - c*edge, wy + s*depth, wz - c*length + t*edge

    def cut(rows, material, n=16):
        # Elliptical cuts across the palm, independent of wrist inclination.
        points, faces = [], []
        for i,(length,edge,depth,width,thick) in enumerate(rows):
            for j in range(n):
                a = tau*j/n
                points.append(at(length,edge+width*cos(a),depth+thick*sin(a)))
                if i:
                    p,q = (i-1)*n+j,(i-1)*n+(j+1)%n
                    faces.append((p,q,q+n,p+n))
        faces.extend((tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))))
        m._surface(material,points,faces)

    cut([(-.039,0,0,.038,.035),(-.006,0,0,.037,.031),(.012,0,0,.035,.026),
         (.037,.004,0,.043,.026),(.061,.004,0,.047,.027),
         (.080,.002,.002,.047,.023),(.095,.001,.002,.044,.018),
         (.105,.009,0,.034,.013),(.113,.012,0,.021,.009)], "glove",22)
    cut([(.007,0,.022,.027,.006),(.019,0,.022,.030,.008),
         (.044,.002,.023,.035,.007),(.065,.003,.023,.031,.006),
         (.072,.004,.022,.020,.004)], "leather")
    for edge in (-.019,0,.019):
        m.tube([at(.012,edge*.72,.028),at(.037,edge,.029),
                at(.056,edge*1.12,.027),at(.069,edge*1.17,.024)],.0015,"glove",n=5)
    m.ell(at(.055, .031, -.014), (.026, .023, .043), "glove",
          rot=(0, angle + 16, 0), n=12)
    m.tube([at(.043, .033, -.013), at(.071, .053, -.022),
            at(.095, .057, -.033), at(.108, .048, -.039)], .014, "glove", n=10)
    m.ell(at(.108, .048, -.039), (.013, .014, .014), "glove", n=8)

    for i, (edge, base, length) in enumerate((
        (.033, .096, .078), (.011, .099, .084),
        (-.011, .096, .077), (-.032, .087, .063),
    )):
        bend = .019 + .005*i + .006*t
        r = .010 if i == 3 else .0115
        m.ell(at(base - .010, edge, .019), (.010, .010, .016), "rubber",
              rot=(0, angle, 0), n=8)
        # Progressively close the last two fingers while keeping the fitted
        # hand underneath. Round the tips and tuck seams into each flexion.
        rows = []
        for f, radius in ((-.20,1.11),(.04,1.03),(.25,.97),(.37,1.01),
                          (.43,.93),(.49,1),(.64,.94),(.71,.87),(.78,.93),
                          (.89,.89),(.96,.71),(1,.34)):
            curl = max(0,f)**2.15
            depth = .002 - (bend+.002+i*.0006)*curl
            rows.append((base+f*length,edge*(1-.105*f),depth,r*radius,r*radius*1.09))
        cut(rows,"glove",10)
        m.tube([at(h,e,d+thick) for h,e,d,_,thick in rows[1:4]],.0013,"leather",n=5)


def _sleeve(m, variant, s, pose, hand=None):
    (ex, ey, ez), (wx, wy, wz), angle = pose[4:]
    # Horizontal sections round over the deltoid and narrow at the elbow.
    upper = [
        (ex, ey, ez - .047, .030, .028),
        (ex, ey, ez - .031, .048, .043),
        (ex, ey, ez, .056, .048),
        (ex - .004, ey, ez + .025, .055, .047),
        (ex - .007, ey - .003, ez + .046, .052, .045),
        (ex - .009, ey - .004, ez + .063, .055, .047),
        (ex*.65, .244, 1.221, .062, .052),
        (ex*.43, .235, 1.277, .065, .054),
        (ex*.24, .224, 1.325, .071, .059),
        (.006, .210, 1.370, .076, .065),
        (.002, .200, 1.397, .070, .059),
        (.001, .186, 1.420, .054, .048),
        (.002, .172, 1.432, .039, .035),
        (.002, .154, 1.439, .022, .025),
    ]
    _cloth(m, [(x, s*y, z, rx, ry) for x, y, z, rx, ry in upper], "fabric", s,
           variant, ((ez+.012, 64, .018, .006), (ez+.032, -20, -.022, .007),
                     (ez+.061, 19, .028, .007), (ez+.079, 168, -.023, .005),
                     (ez+.103, -15, -.039, .005), (1.275, 175, .045, .004),
                     (1.323, 2, -.042, .004), (1.358, -49, -.046, .005)))
    m.ell((ex + .041, s*ey, ez + .015), (.021, .043, .067), "trim",
          rot=(0, -12, 0), n=18)

    # Bound sleeve badge, reflective inset and top seam rather than a
    # free-floating flat decal on the curved arm.
    m.loft([(x, s*(y + ry - .007), z, rx*.64, .012)
            for x, y, z, rx, ry in upper[6:10]], "trim", n=16)
    m.ell((ex*.38, s*.293, 1.298), (.034, .007, .045), "patch",
          rot=(s*8, -9, 0), n=16)
    for i in range((2, 1, 3)[variant]):
        m.box((ex*.38, s*(.299 - i*.002), 1.304 + i*.009), (.039, .003, .005),
              "reflect" if i == 0 else "trim", rot=(s*8, 0, 0))
    if variant == 1:
        m.loft([(ex*.67, s*.244, 1.214, .064, .055),
                (ex*.57, s*.241, 1.241, .066, .056)], "reflect", n=24)

    dx, dy, dz = ex - wx, ey - wy, ez - wz
    length = (dx*dx + dy*dy + dz*dz)**.5

    def along(f):
        return wx + f*dx, s*(wy + f*dy), wz + f*dz

    # True cross-sections perpendicular to each bent forearm keep the cuff
    # concentric with the glove even on the scout's nearly horizontal arm.
    span = (dx*dx + dz*dz)**.5
    frame = ((dz/span, 0, -dx/span),
             (-s*dy*dx/(span*length), span/length, -s*dy*dz/(span*length)))
    profile = [
        (.055, .040, .037), (.11, .043, .039), (.16, .045, .041),
        (.22, .047, .042), (.30, .045, .040), (.43, .048, .042),
        (.56, .052, .046), (.68, .055, .049), (.78, .056, .050),
        (.87, .052, .048), (.96, .050, .046), (1.03, .048, .043),
        (1.10, .038, .035),
    ]
    rings = [(*along(f), rx, ry) for f, rx, ry in profile]
    seam = _cloth(m, rings, "fabric", s, variant, (
        (.035, 12, -.021, .006), (.047, 191, .024, .006),
        (.067, 70, .031, .005), (.104, -12, -.036, .004),
        (.144, 168, -.046, .004), (length*.70, 34, .027, .005),
        (length*.82, -10, -.021, .006), (length*.88, 114, -.020, .004),
    ), frame=frame)
    m.tube(seam[3:-3], .0019, "trim", n=6)
    # Folded facing and adjustable cuff. Preserve room for a flexed glove.
    cuff = (.153,.207,.129)[variant]
    m.rod(along(-.008), along(cuff), .041, "fabric", r2=.047, n=28)
    m.rod(along(-.009), along(.016), .041, "trim", r2=.042, n=24)
    m.rod(along(.024), along(.105), .044, "rubber", r2=.046, n=24)
    for f in (.034,.092):
        m.rod(along(f),along(f+.008),.044+f*.024,"leather",n=24)
    # The outer two-piece sleeve seam forks across a worn forearm patch.
    u,v = frame
    def insert(t, row, backing=False):
        f, width, radius = row
        a = t*width+.21*sin(4*f)
        center = along(f+.035*t)
        r = .036 if backing else radius
        return tuple(center[i]+r*(sin(a)*u[i]+s*cos(a)*v[i]) for i in range(3))

    guard = ((cuff+.01,.43,.049),(.27,.59,.050),(.42,.70,.050),
             (.57,.76,.054),(.74,.73,.058),(.79,.56,.056))
    _panel(m,"fabric" if variant else "rubber",insert,guard)
    for sign in (-1,1):
        m.tube([insert(.90*sign,row) for row in guard],.0016,"leather",n=5)
    x, y, z = along(.075)
    m.box((x, y + s*.044, z), (.040, .007, .017), "leather",
          bevel=.002, rot=(0, angle, 0))
    _glove(hand if hand is not None else m, s, (wx, s*wy, wz), angle)


def build(m, variant, *, layers=None):
    """Add the collar-down uniform: 0 patrol, 1 worker, 2 scout."""
    if variant not in (0, 1, 2):
        raise ValueError("Expected uniform variant 0, 1 or 2")
    torso = layers["Torso"] if layers else m
    legs = layers["Legs"] if layers else m
    _coat(torso, variant)
    m.loft([(.006, 0, .786, .080, .109), (.019, 0, .817, .108, .158),
            (.018, 0, .866, .121, .183), (.010, 0, .900, .126, .181)],
           "khaki" if variant == 1 else "canvas", n=20)
    for side, pose in zip((-1, 1), _POSES[variant]):
        _leg(legs, variant, side, pose, layers["Footwear"] if layers else None)
        _sleeve(layers.get("Sleeves", torso) if layers else torso, variant, side, pose,
                layers["Hands"] if layers else None)
