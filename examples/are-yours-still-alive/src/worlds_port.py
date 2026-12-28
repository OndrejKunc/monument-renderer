"""Vesper's orbital harbour.

The camera backs through the open basin between the inner piers. The
sunward quarter carries a fan of collectors. Behind it a long residential
crescent shelters the dry docks. Dimensions are fractions of one planetary
radius, with the local Z axis along the port's spin axis.
"""
from collections import defaultdict
from math import ceil, pi

import numpy as np

from monument.geometry import Shape, join, mat
from monument.space import S, T, X, Y, Z, unit, v

CENTRE = (.387, .103, 1.539)
ORBIT = T(*CENTRE) @ Z(-.35) @ X(-.733) @ Y(-.219) @ S(1.37, .91, 1.)
DEG = pi/180.
LIGHTHOUSE = 232.

# Alloy type is encoded on the material. Distances along every skin are
# continuous, giving the windows a common physical scale across the city.
PORCELAIN = mat('d1c9b9', .29, .541, 0, .13, 485)
SILVER = mat('9aa7ad', .53, .471, 0, .17, 485)
GOLD = mat('cd8949', .73, .383, 0, .13, 485)
BRONZE = mat('915e3c', .66, .431, 0, .27, 485)
BLUE = mat('4a5a68', .43, .481, 0, .19, 485)
IRON = mat('242936', .59, .47, 0, .27, 485)
GLASS = mat('1c2a39', .49, .317, 0, .11, 486)
VANES = mat('375177', .63, .256, 0, .13, 487)
PALACE = mat('b7bdc1', .47, .439, 0, .19, 488)
TOWERS = mat('526575', .41, .419, 0, .14, 488)
LAMP = mat('ffc27b', 0., .41, 2.71, 0, 489)
FROST = mat('bde7ff', 0., .41, 1.73, 0, 489)
ARC = mat('ffd393', 0., .41, 3.17, 0, 490)


def section(bevel):
    a = .5-bevel
    return v([(-a, -.5), (a, -.5), (.5, -a), (.5, a),
              (a, .5), (-a, .5), (-.5, a), (-.5, -a)])


def skin(rows):
    """Loft closed octagonal sections. Hard shoulders, continuous flowing
    longitudinal normals and true distance coordinates along each deck.
    """
    rows = v(rows)
    if rows.ndim == 3:
        rows = rows[None]
    count, samples, sides, _ = rows.shape
    opposite = np.roll(rows, -1, axis=2)
    side = opposite-rows
    along = np.gradient((rows+opposite)*.5, axis=1)
    normal = unit(np.cross(side, along))
    vertices = np.stack((rows, opposite), axis=-2)
    normals = np.repeat(normal[:, :, :, None], 2, axis=3)
    edge = np.linalg.norm(side, axis=-1)
    u = np.zeros((count, samples, sides, 2, 2), 'f')
    mean = rows.mean(axis=2)
    dist = np.linalg.norm(np.diff(mean, axis=1), axis=-1)
    u[:, 1:, :, :, 0] = np.cumsum(dist, axis=1)[:, :, None, None]
    # Register adjacent plates to the widest part of a taper. This keeps
    # a stepped shoulder from sliding the seams along the rest of the shipyard.
    pitch = edge.max(axis=1)
    end = np.cumsum(pitch, axis=1)
    u[:, :, :, 0, 1] = (end-pitch)[:, None]
    u[:, :, :, 1, 1] = end[:, None]
    # Separate addresses for each apartment block and each pier.
    offset = np.remainder(mean[:, 0] @ v([[3.91, .21], [-.31, 5.63], [.97, 2.71]]), 1.)
    u += offset[:, None, None, None]
    ix = np.arange(count*samples*sides*2, dtype='i').reshape(count, samples, sides, 2)
    first = ix[:, :-1, :, 0].reshape(-1, 1)
    stride = 2*sides
    faces = first + np.array([0, 1, stride, 1, stride+1, stride], 'i')
    body = Shape(vertices, faces, normals, u)
    # Flat end caps on every independent section of the hull.
    cap = rows[:, [0, -1]].reshape(-1, sides, 3)
    cap_n = unit(np.cross(cap[:, 1]-cap[:, 0], cap[:, 2]-cap[:, 1]))
    cap_n[::2] *= -1.
    i = np.arange(1, sides-1)
    fan = np.stack([i*0, i, i+1], axis=1)
    indices = fan + np.arange(len(cap))[:, None, None]*sides
    # End faces span real distances too, even on a vertical wall.
    ex = unit(cap[:, 1]-cap[:, 0])
    basis = np.stack((ex, np.cross(cap_n, ex)), axis=-1)
    return join(body, Shape(cap, indices, np.repeat(cap_n, sides, axis=0), cap @ basis))


class Yard:
    def __init__(self):
        self.batches = defaultdict(list)
        self.rng = np.random.default_rng(5917)

    def add(self, rows, material):
        self.batches[material].append(skin(rows))

    def arc(self, a, b, r, z, w, h, finish, bevel=.13, n=None):
        """A deck, ribbon or fin. Arguments may vary along its length."""
        a, b = np.broadcast_arrays(np.atleast_1d(a), np.atleast_1d(b))
        samples = n or max(2, ceil(float(np.max(b-a))*2.3))
        t = np.linspace(0, 1, samples+1, dtype='f')[None, :, None]

        def q(x):
            return x(t) if callable(x) else v(x).reshape(-1, 1, 1)

        angle = DEG*(q(a)+(q(b)-q(a))*t)
        profile = section(bevel)
        radius = q(r) + profile[:, 0]*q(w)
        level = q(z) + profile[:, 1]*q(h)
        row = np.broadcast_arrays(radius*np.cos(angle), radius*np.sin(angle), level)
        self.add(np.stack(row, axis=-1), finish)

    def struts(self, p, q, width, depth, finish, taper=1.):
        """Chamfered transverse beams sharing the plane of the deck."""
        a, b = np.broadcast_arrays(v(p).reshape(-1, 3), v(q).reshape(-1, 3))
        z = unit(b-a)
        x = unit(np.cross(z, v([0., 0., 1.])))
        y = np.cross(z, x)
        outline = section(.117)
        dx = x[:, None, :]*outline[None, :, :1]*v(width).reshape(-1, 1, 1)
        dy = y[:, None, :]*outline[None, :, 1:]*v(depth).reshape(-1, 1, 1)
        edges = np.stack([a[:, None]+dx+dy, b[:, None]+taper*(dx+dy)], axis=1)
        self.add(edges, finish)

    def stands(self, az, inner, outer, z, width, depth, finish, lean=0., rise=0., taper=1.):
        self.struts(polar(az, inner, z), polar(v(az)+lean, outer, v(z)+rise),
                    width, depth, finish, taper)

    def build(self, scene):
        for material, parts in self.batches.items():
            scene.add(join(*parts), ORBIT, material)


def polar(a, r, z):
    return np.stack(np.broadcast_arrays(np.cos(v(a)*DEG)*r, np.sin(v(a)*DEG)*r, z), axis=-1)


BEACON = ORBIT @ v([*polar(LIGHTHOUSE, .569, .251), 1.])


def carriage(y):
    # The continuous pressure hull disappears into two much wider terraces
    # facing the sheltered basin. The gaps reveal the recessed bronze deck.
    y.arc(0, 360, .552, 0., .061, .044, BLUE, .19)
    y.arc(0, 360, .552, .023, .039, .017, IRON)
    y.arc(0, 360, .552, -.023, .043, .016, BRONZE)
    for r in (.521, .583):
        y.arc(0, 360, r, .001, .0071, .023, GLASS)
        for z in (-.011, .013):
            y.arc(0, 360, r, z, .011, .0027, GOLD)
    # Uneven expansion joints separate ribbed and glazed sections.
    division = np.cumsum(y.rng.uniform(.91, 4.13, 159))
    division *= 360./division[-1]
    ends = np.roll(division, -1)
    ends[-1] += 360.
    variant = y.rng.choice(4, len(ends), p=[.43, .23, .21, .13])
    for i, material in enumerate((SILVER, BLUE, BRONZE, PORCELAIN)):
        use = variant == i
        y.arc(division[use], ends[use]-.091, .552, .031, .031, .009, material)
    y.arc(0, 360, .556, .036, .0057, .0016, GLASS)
    y.arc(0, 360, .558, .0371, .00091, .0009, GOLD)
    # The central keel, exposed along the underside of the structure.
    y.arc(0, 360, .552, -.031, .018, .013, IRON)
    y.arc(0, 360, .553, -.038, .009, .004, SILVER)
    for a, b in ((-7, 57), (77, 92), (131, 173), (201, 269), (300, 341)):
        y.arc(a, b, .578, .017, .017, .013, PORCELAIN)
        y.arc(a+.5, b-.5, .586, .021, .0021, .0041, GOLD)


def crescents(y):
    # Broad swept pauldrons. The raised ends gather into narrow, layered
    # fins, in contrast to the mass of the occupied blocks at their roots.
    for a, b, side, scale in ((129, 347, 1, 1.), (-9, 142, -1, .73)):
        def taper(t):
            return np.maximum(.016, np.sin(np.pi*t))**.81

        def crown(t):
            return .014+.033*scale*taper(t)

        def sidewall(t):
            return .552+side*(.041+.031*scale*taper(t))

        y.arc(a, b, sidewall, .001, lambda t: .014+.067*scale*taper(t), .039, IRON)
        y.arc(a, b, sidewall, lambda t: crown(t)*.67,
              lambda t: .011+.076*scale*taper(t), lambda t: .009+.036*taper(t), BLUE)
        y.arc(a, b, lambda t: sidewall(t)+side*(.009+.033*scale*taper(t)),
              .021, .011, .041, GLASS)
        # A long pale edge and several shorter protective shells. Beneath
        # them the city decks remain in permanent penumbra.
        y.arc(a, b, lambda t: sidewall(t)+side*(.009+.033*scale*taper(t)),
              lambda t: .017+crown(t)*.61, lambda t: .004+.014*taper(t),
              lambda t: .003+.009*taper(t), BLUE)
        y.arc(a, b, sidewall, crown, lambda t: .003+.069*scale*taper(t),
              lambda t: .004+.016*taper(t), BLUE, .23)
        y.arc(a, b, lambda t: sidewall(t)+side*.009*taper(t), lambda t: crown(t)+.01*taper(t),
              lambda t: .001+.021*taper(t), .0037, GLASS)
        y.arc(a, b, lambda t: sidewall(t)-side*.021*taper(t),
              lambda t: crown(t)+.009*taper(t), lambda t: .001+.006*taper(t), .003, BRONZE)
        # Quays nest inside one another in plan. Deep black slots between
        # decks survive the retreat to a wide view of the harbour.
        for k in range(3):
            r = sidewall(.5)+side*(.042+.013*k)
            lo, hi = a+21+13*k, b-5-17*k
            z = -.003-.012*k
            y.arc(lo, hi, r, z, .0127, .011, GLASS)
            y.arc(lo, hi, r, z+.007, .0141, .0041, GOLD if k == 1 else SILVER)
            y.arc(lo, hi, r, z-.006, .0141, .0021, IRON)
            y.arc(lo+1, hi-1, r-side*.003, z+.0093, .0013, .0013, BLUE)
        # Laminated spars connecting each quay to the main backbone.
        angles = np.arange(a+21, b-9, 5.7)
        y.stands(angles, .553, sidewall(.5)+side*.069, -.009, .0091, .0121,
                 BRONZE, side*2.7, -.023, .43)
        y.stands(angles+.31, .554, sidewall(.5)+side*.069, -.009, .0031, .0041,
                 SILVER, side*2.7, -.023, .43)


def mirrors(y):
    # Four heliostat fields. Each blade has a tapered leading edge, a
    # reflective back, a cantilevered root and a fine raised outer frame.
    for start, span, sweep, count, size in [
            (7, 39, 13., 7, .217), (49, 24, 11., 6, .13),
            (99, 34, 17., 8, .181), (137, 19, 13., 4, .11)]:
        a = start+np.arange(count)*span/count
        ratio = np.arange(count, dtype='f')/count
        reach = size*(.43+.64*np.sin((.12+.87*ratio)*np.pi)**.91)
        end = a+sweep*(.49+.51*(1.-ratio))
        y.stands(a, .579, .637, -.009, .0097, .017, GOLD, .71, .014, .47)
        t = np.linspace(0, 1, 14, dtype='f')[None, :, None]
        r = .607+t*reach[:, None, None]
        angle = (a[:, None, None]+.41+(end-a)[:, None, None]*(.31*t+.69*t*t))*DEG
        z = .004+(.031*t+.035*t*t)*(1.37-.73*ratio[:, None, None])
        pitch = .607*span/count*DEG*.91
        width = pitch*(.81+.11*t-.17*t**3)

        def blade(lateral, dz, w, thickness, material):
            shape = section(.079)
            x = lateral*width + shape[:, 0]*w
            h = z+dz + shape[:, 1]*thickness-.27*x
            p = np.stack((r*np.cos(angle)-x*np.sin(angle), r*np.sin(angle)+x*np.cos(angle), h), axis=-1)
            y.add(p, material)

        blade(0, 0, width, .0041, VANES)
        blade(0, -.003, width*.17, .0057, IRON)
        for side in (-1, 1):
            blade(.493*side, 0., .0027, .0077, GOLD)
            blade(.237*side, -.0017, .0017, .008, BLUE)


def tower(y, az, radius, base, size, height, finish, spire=False):
    """Fluted occupied shafts, stepped setbacks, skylight and aerials."""
    origin = polar(az, radius, base)
    angle = v(az)*DEG
    dx = np.stack((np.cos(angle), np.sin(angle), np.zeros_like(angle)), axis=-1)
    dy = np.cross([0., 0., 1.], dx)

    def floorplate(z, width, offset, material, stretch=1., shift=0.):
        cross = section(.191)
        p = dx[:, None, :]*cross[None, :, 0:1]+dy[:, None, :]*cross[None, :, 1:]*stretch
        deck = p[:, None]*v(width)[None, :, None, None] + dx[:, None, None, :]*offset
        deck += dy[:, None, None, :]*shift
        deck *= v(size)[:, None, None, None]
        deck[..., 2] += v(height)[:, None, None]*v(z)[None, :, None]
        y.add(origin[:, None, None]+deck, material)

    floorplate([0, .41, .47, .83, .97], [1., 1., .83, .69, .41], 0, finish, 1.41)
    floorplate([.816, .843], [.741, .751], 0, GOLD, 1.47)
    floorplate([.96, 1.], [.461, .401], 0, GLASS, 1.41)
    if spire:
        floorplate([.93, 1.31], [.116, .049], 0, GOLD)
        floorplate([1.303, 1.337], [.063, .051], 0, LAMP)
        for i in (-1, 1):
            floorplate([0, .53, .78], [.33, .29, .071], i*.417, SILVER, 2.17)
            floorplate([0, .69, .91], [.31, .19, .061], 0., PORCELAIN, .77, i*.61)


def city(y):
    # The high skyline stands well outside the flight path. A much lower
    # industrial district disappears behind its near edge.
    rng = y.rng
    for centre, r, z, scale in ((177, .558, .033, 1.13), (273, .57, .034, .79),
                                (35, .553, .033, .43), (301, .601, .05, .37)):
        for i in (-1, 1):
            angle = centre + np.arange(-8, 9)*1.71
            height = .027+.096*np.exp(-((angle-centre)/6.7)**2)*rng.uniform(.31, .87, len(angle))
            tower(y, angle, r+.012*i, z, rng.uniform(.0061, .0117, len(angle)),
                  height*scale, TOWERS if i == 1 else PALACE)
        tower(y, v([centre-3, centre, centre+4]), r, z, v([.017, .023, .013]),
              v([.097, .153, .081])*scale, PALACE, True)
    for lo, hi, rmin, rmax, z in [(71, 144, .504, .577, .017),
                                   (161, 313, .527, .584, .013),
                                   (181, 299, .594, .643, .037)]:
        count = round((hi-lo)*4.3)
        angle = rng.uniform(lo, hi, count)
        radius = rng.uniform(rmin, rmax, count)
        # A few dense, raised neighbourhoods with open setbacks between.
        height = np.zeros(count)
        for centre, peak, width in [(86, .087, 6), (117, .041, 8), (173, .109, 9), (195, .069, 5),
                                     (211, .057, 4), (232, .081, 7), (264, .067, 11), (294, .047, 9)]:
            height += peak*np.exp(-((angle-centre)/width)**2)
        height *= rng.uniform(.17, 1.07, count)
        height += rng.uniform(.014, .039, count)
        tower(y, angle, radius, z, rng.uniform(.0021, .011, count), height, TOWERS)
        tower(y, angle[::7]+.23, radius[::7]+.003, z, rng.uniform(.003, .009, len(angle[::7])),
              height[::7]*1.17, PALACE)


def armour(y):
    """Interlocking shield plates, lit recesses and trusses of the outer hull."""
    rng = y.rng
    divisions = np.cumsum(rng.uniform(.49, 2.71, 141))
    divisions = 149.+divisions*176./divisions[-1]
    az = divisions[:-1]
    span = np.diff(divisions)
    t = (az+span*.5-129)/218.
    taper = np.sin(np.pi*t)**.81
    r = .602+.064*taper
    z = .014+.033*taper
    # Interlocking patches of shield. Some reach over the windows and
    # deliberately break the profile of the gallery ceiling.
    field = rng.random(len(az))
    depth = rng.uniform(.006, .021, len(az))
    for i, material in enumerate((SILVER, BLUE, PORCELAIN, IRON)):
        k = (field*4).astype('i') == i
        y.arc(az[k], az[k]+span[k]*.93, r[k]-.017, z[k]+.011, .047, depth[k], material)
        y.arc(az[k], az[k]+span[k]*.61, r[k]+.004, z[k]+.003, .011, depth[k]+.007, BLUE)
        y.arc(az[k], az[k]+span[k]*.57, r[k]+.0057, z[k]+.011, .009, .004, BRONZE)
    y.arc(az, az+.91*span, r-.013, z+.015+depth*.5, .009, .009, IRON)
    y.arc(az, az+.81*span, r-.013, z+.021+depth*.5, .006, .0037, GLASS)
    y.arc(az, az+.73*span, r-.023, z+.012+depth*.5, .003, .003, GOLD)
    y.arc(az+.07, az+.87*span, r-.031, z+.013+depth*.5, .009, .006, BLUE)
    # Exposed structural bays below the occupied decks.
    for j in range(3):
        hi = -.027+j*.013
        a = rng.uniform(151+j*12, 326-j*16, 173)
        angle = rng.uniform(.17, 1.31, len(a))
        radius = .688-.013*j
        y.arc(a, a+angle, radius, hi, .009, .013, IRON)
        y.arc(a+.017, a+angle*.87, radius+.006, hi, .004, .008, GLASS)
        y.arc(a, a+angle*.71, radius+.007, hi+.004, .003, .002, BRONZE)
    for start, count in [(153, 7), (173, 9), (201, 5), (218, 9), (257, 5), (277, 11), (307, 7)]:
        a = start+np.arange(count)*.79
        y.stands(a, .617, .691, .047, .0049, .0077, SILVER, .61, -.073, .79)
        y.stands(a+.13, .617, .691, .048, .0017, .0037, GOLD, .61, -.073, .79)


def vaults(y):
    """Open bays under suspended arcades, from the city's arched avenues."""
    for lo, hi, length, height in [(146, 161, 9, .051), (202, 217, 8, .079),
                                   (248, 261, 9, .037), (287, 312, 12, .063)]:
        az = np.linspace(lo, hi, length)[:, None, None]*DEG
        t = np.linspace(.0, np.pi, 27, dtype='f')[None, :, None]
        # A sharp ridge follows each span. A second thinner arch remains
        # visible through the gaps between the load-bearing members.
        for inset, w, h, finish in [(0, .007, .009, BLUE), (.004, .004, .004, GOLD),
                                     (.013, .0027, .0037, SILVER)]:
            cut = section(.117)
            radius = .574+np.cos(t)*(.074-inset+cut[:, 0]*w)
            angle = az+cut[:, 1]*h
            z = .024+np.sin(t)*(height-inset+cut[:, 0]*w)
            y.add(np.stack(np.broadcast_arrays(radius*np.cos(angle), radius*np.sin(angle), z),
                           axis=-1), finish)
        y.arc(lo, hi, .575, .024+height, .009, .007, GOLD)
        y.arc(lo, hi, .574, .029+height, .0057, .004, GLASS)


def docks(y):
    for lo, hi, count, reach in ((139, 182, 13, .131), (189, 217, 8, .083),
                                 (261, 319, 11, .169), (326, 350, 7, .097)):
        angle = np.linspace(lo, hi, count)
        inner = .543-reach*y.rng.uniform(.61, 1.31, count)
        y.stands(angle, .537, inner, -.009, .0191, .029, BLUE, -1.31, -.016, .51)
        y.stands(angle, .531, inner, .003, .013, .013, PORCELAIN, -1.31, -.017, .41)
        y.stands(angle-1.31, inner, inner-.009, -.024, .0117, .019, BRONZE)
        y.stands(angle-1.31, inner-.009, inner-.011, -.019, .0061, .003, GLASS)
        y.stands(angle-1.31, inner-.011, inner-.014, -.019, .0037, .0017, LAMP)
        y.stands(angle, .519, inner-.002, -.027, .0113, .017, IRON, -1.31, -.019, .41)
        y.stands(angle, .51, inner-.002, -.017, .0141, .009, GLASS, -1.31, -.013, .57)
        for i in (-1, 1):
            y.stands(angle+.67*i, .53, inner+.017, -.009, .003, .006, GOLD, -1.31, -.016, .57)
        y.arc(lo-1, hi+2, .499, .0071, .0197, .0131, GLASS)
        y.arc(lo-1, hi+2, .499, .0161, .0177, .0051, SILVER)
        # Service collars and access galleries. The cranes face inwards
        # in pairs, leaving full-length cradles between adjacent arms.
        for i in (.37, .57, .83):
            r = .537+(inner-.537)*i
            a = angle-1.31*i
            z = -.009-.016*i
            width = .0241-.007*i
            y.stands(a, r, r-.007, z, width, .039-.011*i, IRON)
            y.stands(a, r, r-.004, z, width+.0013, .04-.011*i, SILVER)
        for i in (-1, 1):
            use = angle[::2]+i*1.13
            h = inner[::2]
            y.stands(use, .506, h, -.016, .009, .009, BLUE, -1.31, -.016, .47)
            y.stands(use-1.31, h, h+.036, -.031, .004, .004, SILVER, -i*.71, .021, .37)
        cap = angle[1::3]
        r = inner[1::3]
        y.stands(cap-1.31, r+.01, r-.017, -.029, .0171, .031, SILVER, 0, -.011, .57)
        y.stands(cap-1.31, r, r-.023, -.037, .0077, .019, BLUE, 0, -.006, .53)
        y.stands(cap-1.31, r-.017, r-.021, -.029, .0041, .0031, FROST)


def breakwaters(y):
    """External dry docks. Overlapping storm shutters, projecting
    assembly bays, and stepped launch ramps interrupt the pressure hull.
    """
    for a, b, depth, width in [(161, 197, .051, .041), (212, 245, .077, .061),
                               (253, 279, .043, .033), (287, 327, .071, .053)]:
        def slope(t):
            return np.maximum(.001, np.sin(np.pi*t))**.61*(1.17-.43*t)

        def jamb(t):
            return .673+width*.73*slope(t)

        def floor(t):
            return -.021-depth*.67*slope(t)

        y.arc(a, b, lambda t: jamb(t)-.021, lambda t: floor(t)*.43,
              lambda t: .043+width*slope(t), lambda t: .037+depth*.57*slope(t), BLUE)
        y.arc(a, b, jamb, lambda t: floor(t)*.69,
              lambda t: .021+width*.51*slope(t), lambda t: .011+depth*.33*slope(t), IRON)
        # A stepped seam under the quay. A raised transit line and its
        # two bronze lips thread through recessed windows and workshops.
        def edge(t):
            return jamb(t)+.5*width*slope(t)

        y.arc(a, b, edge, lambda t: -.007-.04*depth*slope(t),
              .0067, lambda t: .013+.39*depth*slope(t), GLASS)
        y.arc(a, b, edge, .008, .0093, .0077, SILVER)
        y.arc(a, b, edge, .013, .0031, .0037, GOLD)
        y.arc(a, b, lambda t: edge(t)-.016, .011, .0131, .006, IRON)
        y.arc(a, b, lambda t: edge(t)-.016, .0141, .0091, .0031, GLASS)
        y.arc(a, b, lambda t: edge(t)-.027, .013, .0031, .0057, BRONZE)
        slots = np.cumsum(y.rng.uniform(.31, 1.37, 39))
        slots = .079+slots*.859/slots[-1]
        start = slots[:-1]
        span = np.diff(slots)
        z0 = y.rng.uniform(.013, .021, len(start))
        r = edge(start+span*.5)
        angle = a+start*(b-a)
        for material, index in [(BLUE, 0), (SILVER, 1), (IRON, 2)]:
            k = np.arange(len(span)) % 3 == index
            y.arc(angle[k], angle[k]+span[k]*(b-a)*.91, r[k]-.037,
                  z0[k], .031, .013, material)
        y.arc(angle, angle+span*(b-a)*.71, r-.039, z0+.007, .009, .004, GLASS)
        y.arc(angle, angle+span*(b-a)*.51, r-.033, z0+.009, .003, .003, GOLD)
        fins = span>.029
        y.stands(angle[fins], r[fins]-.041, r[fins]+.007, .023, .0041, .0071,
                 SILVER, .61, -.019, .63)
        y.stands(angle[fins], r[fins]+.007, r[fins]+.009, .009, .0071, .0097,
                 BLUE, .17, -.043, .43)
        for dz, dr, span, finish in [(.004, -.021, .039, SILVER), (-.009, -.013, .013, BRONZE),
                                     (.031, .007, .019, GLASS), (.041, .011, .011, BLUE),
                                     (.017, .011, .013, SILVER)]:
            y.arc(a, b, lambda t: jamb(t)+dr*slope(t), lambda t: floor(t)+dz*slope(t),
                  lambda t: .004+span*slope(t), lambda t: .003+.009*slope(t), finish)
        # A light-toned fork of armour above each aperture. Groupings
        # have long stretches of bare hull between concentrations of ribs.
        basis = np.array([.093, .147, .211, .317, .547, .679, .797, .887])
        spacing = (b-a)*basis
        radius = jamb(basis)
        z = floor(basis)
        y.stands(a+spacing, .649, radius+.019, .027, .013, .017,
                 BLUE, 1.91, z-.004, .53)
        y.stands(a+spacing, .653, radius+.019, .029, .006, .019,
                 SILVER, 1.91, z-.003, .51)
        y.stands(a+spacing+.31, .659, radius+.019, .031, .0017, .013,
                 GOLD, 1.91, z-.004, .51)
        for first, last in ((.17, .31), (.39, .53), (.63, .73)):
            k = (first+last)*.5
            hi = a+first*(b-a)
            lo = a+last*(b-a)
            deck = floor(k)+.023
            y.arc(hi, lo, jamb(k)+.023, deck, .029, .031, IRON)
            y.arc(hi+.21, lo-.27, jamb(k)+.037, deck, .0041, .017, GLASS)
            y.arc(hi-.13, lo+.13, jamb(k)+.031, deck+.013, .021, .011, SILVER)
            y.arc(hi-.13, lo+.13, jamb(k)+.031, deck-.011, .029, .007, BRONZE)
            y.arc(hi, lo-.13, jamb(k)+.044, deck+.009, .0037, .0031, GLASS)
            ribs = np.arange(hi+.13, lo, .39)
            y.stands(ribs, jamb(k)+.021, jamb(k)+.046, deck+.019,
                     .0037, .0037, BLUE, .41, -.027, .51)


def lantern(y):
    """The pilot light. Four flying ribs support the spindle of the
    beacon, echoing the hanging lamps of the empty avenues below.
    """
    az = LIGHTHOUSE
    origin = polar(az, .569, 0)
    orient = Z(az*DEG)[:3, :3]

    def pier(z, radius, finish, stretch=1., offset=0., shift=0.):
        z, radius = np.broadcast_arrays(z, radius)
        outline = section(.211)
        xy = outline[None]*v(radius)[:, None, None]*v([1., stretch])
        xy[:, :, 0] += v(offset).reshape(-1, 1)
        xy[:, :, 1] += v(shift).reshape(-1, 1)
        layer = np.broadcast_to(v(z)[:, None, None], xy[:, :, :1].shape)
        y.add(np.concatenate((xy, layer), axis=2) @ orient.T+origin, finish)

    pier([.043, .091, .173, .191, .217], [.123, .096, .047, .039, .026], TOWERS, 1.31)
    pier([.167, .179, .193, .201], [.051, .051, .043, .031], SILVER, 1.11)
    pier([.181, .191], .051, BLUE, 1.13)
    for h, width, finish in [(.181, .053, GOLD), (.189, .053, GOLD), (.198, .041, BRONZE),
                              (.205, .036, GOLD), (.213, .031, GOLD), (.217, .021, LAMP)]:
        pier([h, h+.0021], width, finish, 1.13)
    for sign in (-1, 1):
        for i in range(-2, 3):
            height = .197-.019*abs(i)
            along = [.041, .093, height-.017, height]
            lateral = np.array([.061, .043, .037, .026])*sign
            width = [.023, .019, .011, .004]
            pier(along, width, PORCELAIN if i == 0 else BLUE, .87, lateral, i*.013)
            pier(along, [.0037, .0037, .003, .002], BRONZE, .77,
                 lateral+sign*v(width)*.5, i*.013)
        heights = [.047, .101, .147, .193, .243+.019*sign]
        pier(heights, [.031, .031, .021, .011, .003], TOWERS,
             .77, 0., sign*v([.071, .067, .061, .053, .049]))
        pier(heights, [.009, .007, .005, .003, .001], GOLD,
             .81, 0., sign*v([.086, .079, .069, .057, .049]))
        for i in (-1, 1):
            pier(heights, [.017, .014, .009, .007, .003], SILVER, .71,
                 i*v([.021, .017, .013, .009, .003]), sign*v([.077, .073, .067, .057, .049]))
        for k in range(7):
            z = .111+.011*k
            pier([z, z+.0037], [.021, .017], BRONZE, 2.37, 0., sign*(.047-k*.0017))
            pier([z+.003, z+.0041], .019, GLASS, 2.17, 0., sign*(.047-k*.0017))

    # Faceted light source, a narrow gilded mast and a basket shaped by
    # two nested sets of arches. Curved stanchions meet above the lamp.
    t = np.linspace(0, 1, 37, dtype='f')
    width = np.maximum(.016, np.sin(np.pi*t))
    z = .21+t*.082
    pier(z, .013*width**.47, ARC)
    pier([.284, .303, .331, .359], [.011, .013, .006, .0011], BLUE)
    pier([.333, .362], [.0041, .0013], GOLD)
    pier([.359, .363], [.0031, .0027], FROST)
    for j in range(6):
        rot = orient @ Z((j+.17)*pi/3)[:3, :3]
        z = .179+t*.131
        r = .022-.017*t+.011*width**1.91
        for dr, dia, finish in [(0, .0047, SILVER if j % 2 else BLUE),
                                (-.003, .00131, GOLD), (.0031, .0013, IRON)]:
            outline = section(.129)
            x = r[:, None]+dr+outline[:, 0]*dia
            y0 = outline[:, 1]*dia*1.11
            turn = t[:, None]*.57
            rows = np.stack(np.broadcast_arrays(x*np.cos(turn)-y0*np.sin(turn),
                                                 x*np.sin(turn)+y0*np.cos(turn), z[:, None]), axis=-1)
            y.add(rows @ rot.T+origin, finish)
        # Sweeping outer spines, staggered as they spiral up to the crown.
        height = [.231, .293, .189, .279, .213, .169][j]
        for dr, w, finish in [(0., .013, TOWERS), (.007, .0037, GOLD), (.004, .0061, PORCELAIN)]:
            outline = section(.117)
            lateral = (.063-.027*t-.023*t**3+dr*(1.-t))[:, None]
            depth = w*(1.39-1.23*t[:, None])
            x = lateral+outline[:, 0]*depth
            y0 = outline[:, 1]*depth*.89
            z = .061+t*height
            rows = np.stack(np.broadcast_arrays(x, y0, z[:, None]), axis=-1)
            y.add(rows @ rot.T+origin, finish)
    for top, r in [(.219, .021), (.231, .017), (.273, .017), (.293, .019), (.309, .013)]:
        pier([top, top+.0027], r, BRONZE)
        pier([top+.0023, top+.003], r*.91, GOLD)
    # Field coils around the core.
    for top in np.linspace(.225, .277, 11):
        if abs(top-.251) > .009:
            pier([top, top+.0011], .0151, BLUE)


def collector(scene):
    yard = Yard()
    carriage(yard)
    crescents(yard)
    mirrors(yard)
    city(yard)
    docks(yard)
    armour(yard)
    vaults(yard)
    breakwaters(yard)
    lantern(yard)
    yard.build(scene)
