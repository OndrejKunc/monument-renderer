"""The twelve approaches and three rings outside the central precinct.

Road bearings and centre lines come from the same local IGN data as the
buildings. Their offsets and widths are deliberately unequal. The boulevard
arches are a temporary concert installation with a clear emergency lane.
"""

from form import *
from dataclasses import dataclass
from rive import Island, arrondissement
from canopy import copses
from etoile_stone import place, dress, rods, PEWTER, LEAF, RIVET
from embers import spray

ROAD = mat("373e52", 0.159, 0.477, 0.0, 0.099, 276, 0.0)
STONEWAY = mat("847b71", 0.081, 0.611, 0.0, 0.093, 276, 1.0)
DAIS_TILE = mat("8c8275", 0.087, 0.51, 0.0, 0.071, 276, 2.0)
LAWN = mat("364329", 0.011, 0.776, 0.0, 0.073, 276, 3.0)
MARK = mat("c8c0af", 0.117, 0.59, 0.0, 0.077, 276, 4.0)
JOINT = mat("222531", 0.11, 0.61, 0.0, 0.114, 276, 5.0)
STREET = mat("393b42", 0.136, 0.473, 0.0, 0.079, 276, 6.0)
BRASS_LINE = mat("99734b", 0.693, 0.393, 0.0, 0.117, 273)
RAMP = mat("686e77", 0.679, 0.413, 0.0, 0.123, 273)
GLOW = mat("ffc275", 0.213, 0.311, 3.737, 0.024)
FESTOON = mat("ffc571", 0.083, 0.391, 0.0, 0.027, 278, 2.0)
HIGHLINE = mat("a8c9ff", 0.213, 0.377, 0.0, 0.021, 278, 3.0)
RING = 65.7
SIDEWALK = 0.137
SQ = 0.143
PAVE = 0.037


@dataclass(frozen=True)
class Road:
    angle: float
    offset: float
    wide: float

    def theta(self, radius, side, clearance=0.0):
        return self.angle + np.arcsin((self.offset + side * (self.wide + clearance)) / radius)

    def frame(self):
        return Y(self.angle) @ T(x=self.offset)

    def position(self, z, x, y=SIDEWALK):
        return (self.frame() @ T(x, y, z))[:3, 3]


@lru_cache(None)
def district():
    return Island("arc")


@lru_cache(None)
def rays():
    d = district()
    segments = d.d["road"]
    a = d.to(segments[:, :2])
    b = d.to(segments[:, 2:4])
    mid = (a + b) * 0.5
    azimuth = np.mod(np.arctan2(mid[:, 0], mid[:, 1]) + pi / 12.0, tau) - pi / 12.0
    r = norm(mid)[:, 0]
    travel = norm(b - a)[:, 0]
    along = unit(b - a)
    radial = np.abs((unit(mid) * along).sum(axis=1))
    use = (r > 70.0) & (r < 141.0) & (travel > 10.0) & (radial > 0.931) & (segments[:, 4] >= 8.0)
    result = []
    for i in range(12):
        ids = np.where(use & (abs(azimuth - pi * i / 6.0) < 0.211))[0]
        j = ids[np.argmin(abs(r[ids] - 91.0))]
        axis = along[j] * np.sign((along[j] * mid[j]).sum())
        theta = atan2(*axis)
        theta += tau * round((pi * i / 6.0 - theta) / tau)
        off = mid[j] @ v([axis[1], -axis[0]])
        result.append(Road(theta, float(off), 0.536 * float(segments[j, 4])))
    return tuple(result)


def adjacent(i):
    avenues = rays()
    right = avenues[(i + 1) % 12]
    if i == 11:
        right = Road(right.angle + tau, right.offset, right.wide)
    return avenues[i], right


def quadrant(i, r0, r1, y, margin):
    # Intersect two real edge lines with concentric arcs.
    a, b = adjacent(i)
    r = np.linspace(r0, r1, 12)[:, None]
    u = np.linspace(0.0, 1.0, 27)[None, :]
    lo = a.theta(r, 1, margin)
    hi = b.theta(r, -1, margin)
    assert (hi > lo).all()
    theta = mix(lo, hi, u)
    return surface(r * np.sin(theta), y, r * np.cos(theta), flip=True)


def circle(r0, r1, y, segments=192):
    h, t = np.mgrid[r0:r1:2j, 0.0 : tau : complex(0, segments + 1)]
    return surface(h * np.sin(t), y, h * np.cos(t), flip=True)


def strip(s, ms, y, r0, r1, x0, x1, coat, thickness=0.013):
    dress(
        s,
        ms,
        ((x0 + x1) * 0.5, y - thickness * 0.5, (r0 + r1) * 0.5),
        (x1 - x0, thickness, r1 - r0),
        coat,
    )


def centre(s):
    # Rain-darkened roadway; its twelve illuminated stars are projected
    # directly onto the setts, so feet always occlude them.
    s.add(circle(46.823, 81.511, PAVE, 318), I, ROAD)
    s.add(circle(80.941, 127.41, -0.119, 266), I, STONEWAY)
    s.add(circle(28.471, 47.441, SQ, 223), I, STONEWAY)
    s.cyl((0.0, 0.019, 0.0), 28.641, 0.241, DAIS_TILE, n=156, b=0.0)
    for r in (29.774, 37.511, 41.791, 46.733, 47.411):
        s.add(wheel(1.0 - 0.099 / r, 212), T(y=SQ - 0.034) @ S(r, 0.089, r), BRASS_LINE)
    s.add(wheel(0.986, 211), T(y=0.029) @ S(47.394, 0.221, 47.394), RAMP)
    # Discrete expansion joints and stone inlays continue around the twelve
    # radial lawns, with yellow safety bars at the closed approaches.
    for i, road in enumerate(rays()):
        for r0, r1, y, margin, mat0 in [
            (80.907, 125.931, SIDEWALK, 0.0, STONEWAY),
            (87.137, 113.341, SIDEWALK + 0.027, 4.87, LAWN),
            (86.837, 87.111, SIDEWALK + 0.013, 4.671, BRASS_LINE),
            (113.511, 113.771, SIDEWALK + 0.013, 4.671, BRASS_LINE),
            (80.767, 81.127, SIDEWALK + 0.011, 0.0, RAMP),
        ]:
            s.add(quadrant(i, r0, r1, y, margin), I, mat0)
        base = road.frame()
        width = road.wide
        # The avenue is cut into the circular roadway, not painted over
        # it. The two outer strips continue behind the landings.
        strip(s, base, PAVE - 0.004, 79.371, 162.541, -width, width, STREET, 0.147)
        strip(s, base, 0.022, 162.51, 233.111, -width, width, STREET, 0.117)
        for k in (-1, 1):
            curb = base @ T(x=width * k)
            strip(s, curb, SIDEWALK, 81.813, 166.817, -0.177, 0.177, STONEWAY, 0.117)
            strip(s, curb, 0.119, 166.921, 231.427, -0.157, 0.157, STONEWAY, 0.121)
            strip(
                s,
                base @ T(x=(width + 1.173) * k),
                0.104,
                125.271,
                220.411,
                -0.981,
                0.981,
                STONEWAY,
                0.117,
            )
            strip(s, curb @ T(x=-0.511 * k), PAVE + 0.004, 83.517, 162.217, -0.033, 0.033, MARK)
        # Repeated white bars of the pedestrian crossings wrap every arm.
        for z in (83.371, 117.151):
            xx = np.linspace(-width + 0.67, width - 0.67, round(width * 1.713))
            locations = series(np.c_[xx, np.zeros(len(xx)), np.zeros(len(xx))])
            strip(s, base @ locations, PAVE + 0.003, z, z + 2.931, -0.241, 0.241, MARK)
        # Lane dividers stop where the pedestrian island crosses the avenue.
        div = np.arange(87.217, 230.0, 5.73)
        div = div[(div < 114.0) | (div > 121.1)]
        group = series(np.c_[div * 0.0, div * 0.0, div])
        strip(s, base @ group, PAVE + 0.009, 0.0, 2.371, -0.071, 0.071, MARK)
        if width > 7.0:
            for k in (-1, 1):
                strip(
                    s,
                    base @ group @ T(x=0.5 * k * width),
                    PAVE + 0.011,
                    0.0,
                    2.371,
                    -0.053,
                    0.053,
                    MARK,
                )


def secondary(s):
    # Continue the IGN street segments through the gap reserved in
    # rive.arrondissement for this square, including the side streets.
    d = district()
    r = d.d["road"]
    a = d.to(r[:, :2])
    b = d.to(r[:, 2:4])
    mid = 0.5 * (a + b)
    length = norm(mid)[:, 0]
    axis = unit(b - a)
    crossing = np.abs(np.sum(axis * unit(mid), axis=1)) < 0.921
    use = (length < 234.0) & (length > 125.0) & ((r[:, 4] < 7.41) | crossing)
    span = 0.587 * r[use, 4][:, None]
    d0 = axis[use]
    offset = span * np.stack([d0[:, 1], -d0[:, 0]], axis=-1)
    x = a[use]
    y = b[use]
    lanes = np.stack([x - offset, y - offset, y + offset, x + offset], axis=1)
    height = 0.017 + (np.arange(len(lanes)) % 5) * 0.00074
    pos = np.stack(
        [lanes[:, :, 0], height[:, None] + 0.0 * lanes[:, :, 0], lanes[:, :, 1]], axis=-1
    )
    faces = np.array([[0, 1, 2], [0, 2, 3]]) + np.arange(len(lanes))[:, None, None] * 4
    s.add(Shape(pos, faces, np.broadcast_to(v([0.0, 1.0, 0.0]), pos.shape)), I, STREET)


def plane_trees(s, level):
    rng = np.random.default_rng(128119)
    rows = []
    for i, road in enumerate(rays()):
        a, b = adjacent(i)
        for r in (91.377, 101.314, 109.567):
            r += rng.uniform(-1.497, 1.083)
            start = a.theta(r, 1, 6.11)
            end = b.theta(r, -1, 6.11)
            n = max(1, int((end - start) * r / 8.31))
            for theta in np.linspace(start, end, n + 2)[1:-1]:
                theta += rng.uniform(-0.021, 0.021)
                rows.append([r * sin(theta), SIDEWALK, r * cos(theta)])
    pts = v(rows)
    h = rng.uniform(8.13, 15.77, len(pts))
    use = (pts[:, 1] ** 2 + pts[:, 2] ** 2 < 107.0**2) & (pts[:, 2] > -53.0) & (level < 2)
    if level == 2:
        use = np.zeros(len(rows), bool)
    copses(s, pts[use], h[use], lod=1, seed=713)
    copses(s, pts[~use], h[~use], lod=0, seed=571)
    rows = []
    for road in rays():
        for k in (-1, 1):
            for z in np.arange(129.311, 237.0, 9.67):
                rows.append(road.position(z + rng.uniform(-0.711, 0.811), k * (road.wide + 2.631)))
    pts = v(rows)
    h = rng.uniform(8.647, 14.61, len(pts))
    copses(s, pts, h, lod=0, seed=912, diversity=5)


def lamp_post(s, m, level):
    profile = [
        (0.291, 0.0),
        (0.297, 0.187),
        (0.211, 0.347),
        (0.203, 0.913),
        (0.147, 1.17),
        (0.143, 1.49),
        (0.117, 1.551),
        (0.093, 5.531),
        (0.159, 5.741),
        (0.121, 5.977),
        (0.309, 6.239),
        (0.341, 6.311),
    ]
    s.add(lathe(profile, 10 if level == 0 else 6), m, PEWTER)
    s.add(lathe([(0.171, 5.814), (0.237, 5.911), (0.221, 5.996)], 8), m, RIVET)
    s.add(lathe([(0.276, 6.29), (0.357, 6.861), (0.384, 7.011)], 6), m, GLOW)
    s.add(lathe([(0.411, 6.963), (0.414, 7.0), (0.127, 7.217), (0.0, 7.377)], 7), m, PEWTER)
    if level == 0:
        ring = place(m, [Y(2.0 * pi * j / 6) @ T(z=0.281) for j in range(6)])
        rods(s, ring, (0.0, 6.277, 0.0), (0.0, 6.953, 0.093), 0.019, PEWTER, 5)
    pos = (m @ T(y=6.641))[:, :3, 3]
    flares = spray(
        s, len(m), mode=4, spread=(0, 0, 0), vel=(0, 0, 0), variation=(0, 0, 0), seed=107
    )
    flares[:, :3] = pos
    flares[:, 8:11] = v([56.0, 24.1, 7.97])
    flares[:, 11] = 0.416


def avenue_lamps(s, level):
    columns = []
    garlands = []
    for i, rd in enumerate(rays()):
        basis = rd.frame()
        for k in (-1, 1):
            for z in (
                82.177,
                97.761,
                113.441,
                126.417,
                143.211,
                158.761,
                177.641,
                194.261,
                212.671,
                229.191,
            ):
                columns.append(basis @ T(k * (rd.wide + 0.831), SIDEWALK, z))
            # Inset incandescent strips follow the actual lane bearings.
            foot = basis @ T(k * (rd.wide + 0.047), 0.161, 81.971)
            dress(s, foot, (0.0, 0.0, 74.581), (0.147, 0.061, 149.123), FESTOON)
        for z in (97.761, 113.441, 126.417):
            # Weight of the strand is visible between the two iron posts.
            x = np.linspace(-1.0, 1.0, 28)
            y = 6.167 - 0.791 * (1.0 - x * x)
            wires = np.c_[x * (rd.wide + 0.831), y, x * 0.0 + z]
            s.add(ribbon(wires, 0.031, 5), basis, PEWTER)
            garlands.extend(basis @ series(wires[1:-1]))
    lamp_post(s, v(columns), level)
    dress(s, v(garlands), (0.0, -0.071, 0.0), (0.077, 0.141, 0.077), FESTOON, 0.0)
