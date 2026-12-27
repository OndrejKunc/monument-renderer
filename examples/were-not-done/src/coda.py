"""The reverse of the opening medal. A die-struck title on the last drum."""

from seal import *
from continent import relief
from edit import Shot
from shapely import unary_union
from shapely import Polygon
from scipy.interpolate import PchipInterpolator

START = 171.925
BEAT = 172.527
DIE = 172.5  # first motion-blur window straddles the attack of the final drum


def pressure(t):
    x = t - BEAT
    return smooth(DIE - BEAT, 0.003, x) + 0.081 * exp(-max(0.0, x) * 17.0) * sin(57.0 * max(0.0, x))


def stamp(c):
    # The cut occurs between shutter intervals. Put the entire die above the
    # highest point of the map before moving it, including its fine keyline.
    # This keeps the O counter, serif tips and gold rules intact at the event.
    if c.t < DIE:
        return T(z=-0.48) @ S(0.01)
    q = pressure(c.t)
    return T(z=0.104 + 0.133 * q) @ S(1.0, 1.0, 0.092 + 0.908 * q) @ T(z=-0.237)


@lru_cache(12)
def outline(word, space, weight, w, offset):
    mesh, width = legend(word, space, weight)
    xy = mesh.data[:, :3].copy()
    f = mesh.indices
    front = f[xy[f, 2].min(axis=1) > 0.0]
    polygons = [Polygon(q) for q in (xy[front, :2] * (w / width))]
    skin = unary_union(polygons).buffer(offset, quad_segs=5)
    regions = skin.geoms if hasattr(skin, "geoms") else [skin]
    return join(
        *[
            solid(
                np.asarray(c.exterior.coords)[:-1],
                1.0,
                [np.asarray(r.coords)[:-1] for r in c.interiors],
            )
            for c in regions
            if c.area > 1e-5
        ]
    )


def press(s, word, y0, width, space, weight):
    def carriage(c):
        return T(0.0, y0, 0.237)

    parent = s.parent
    s.under(s.group(carriage))
    # Three cuts of the same punch. The thin brass fillet sits proud of the
    # burnished face and the wider blue recess shields the counter from the map.
    s.add(
        outline(word, space, weight, width, 0.052),
        T(z=-0.117) @ S(1.0, 1.0, 0.165),
        mat("060e1f", 0.42, 0.39, 0.0, 0.08),
    )
    s.add(
        outline(word, space, weight, width, 0.0181),
        T(z=-0.071) @ S(1.0, 1.0, 0.142),
        mat("ac7633", 0.917, 0.33, 0.0, 0.11, 491),
    )
    raised_type(
        s,
        word,
        (0, 0, 0.027),
        width,
        0.107,
        mat("ffdc88", 0.821, 0.263, 0.093, 0.041, 490),
        space,
        weight,
    )
    s.under(parent)


def reverse(small=False):
    s = medallion("punch", small)
    s.add(
        relief(),
        T(0.31, -0.128, 0.0287) @ S(0.887, 0.887, 0.284),
        mat("3d526e", 0.781, 0.412, 0.0, 0.11, 492),
    )
    # The flange turns away from the circular case into fluted, satin steel.
    s.cyl(
        (0.0, 0.0, -0.96), 17.81, 0.517, mat("141e2e", 0.7, 0.347, 0.0, 0.214, 493), X(pi / 2), 256
    )
    for r, w, z, col in [
        (7.39, 0.031, -0.108, gun),
        (7.81, 0.011, -0.491, bronze),
        (8.03, 0.024, -0.437, gun),
        (8.53, 0.014, -0.627, bronze),
        (9.82, 0.017, -0.637, gun),
    ]:
        s.hoop((0, 0, z), r, w, col, X(pi / 2), 288)
    root = s.parent
    s.under(s.group(stamp))
    for y, sgn in [(1.818, 1.0), (-1.718, -1.0)]:
        # A pair of concentric gold rules interrupted by a diamond.
        for side in (-1, 1):
            for d, h, l in [(0.0, 0.023, 2.447), (0.064, 0.009, 1.77)]:
                s.box((side * (l * 0.5 + 0.171), y + sgn * d, 0.155), (l, h, 0.031), gold, 0.067)
        s.add(cube(0.069), T(0, y, 0.163) @ Z(pi * 0.25) @ S(0.116, 0.116, 0.037), gold)
    press(s, "WE’RE NOT", 0.751, 6.574, 0.069, 697)
    press(s, "DONE", -0.611, 6.733, 0.057, 741)
    s.under(root)
    # A thin kick of metal dust escapes just outside the dies.
    for i in range(12):
        a = (i + 0.5) * pi / 6
        x, y = sin(a), cos(a)
        spray(
            s,
            49,
            at=BEAT - 0.021,
            pos=(x * 4.213, y * 4.213, 0.176),
            spread=(0.317, 0.341, 0.036),
            vel=(x * 4.617, y * 4.617, 2.79),
            variation=(1.61, 1.87, 1.76),
            g=(0.0, -3.17, -2.0),
            color=(15.0, 6.313, 0.881),
            r=0.00731,
            life=0.839,
            mode=1,
            span=0.064,
            seed=165 + i,
        )
    return s


# Short-end field of view, in world units on the plane of the minted stars.
PATH = tuple(
    PchipInterpolator(
        [171.913, 172.148, 172.437, 172.579, 173.1, 175.0001],
        [
            12.839,
            10.719 + 1.052 * k,
            8.483 + 2.921 * k,
            7.618 + 3.516 * k,
            7.997 + 3.76 * k,
            8.418 + 3.647 * k,
        ],
    )
    for k in (0, 1)
)


def endplate(c):
    k = int(c.tall)
    t = c.t
    local = t - BEAT
    hit = exp(-max(0.0, local) * 15.0) * sin(86.0 * max(0.0, local))
    q = smooth(START, BEAT, t)
    span = float(PATH[k](t)) * (1.0 - hit * 0.037)
    theta = 43.0 - 2.17 * q + 7.61 * k
    distance = (span / (c.ar if k else 1.0)) * 0.5 / tan(theta * rad * 0.5)
    ending = smooth(BEAT, 175.0, t)
    swing = sin(pi * smooth(START, 173.77, t))
    aim = (0.0, 0.019 * hit, 0.147)
    eye = (
        0.361 * swing - 0.137 * ending,
        -1.449 * swing + 0.271 * ending + 0.041 * hit,
        0.147 + distance,
    )
    c.camera(eye, aim, theta, roll=0.631 * swing + 0.193 * hit, aperture=0.046, near=0.16)
    minted(c)
    c.type = 494.0
    c.key = (2.91, 2.337, 1.617)
    c.shadow = (0.0, 0.0, 0.0, 6.877)
    c.bloom = 0.657
    c.exposure = 0.701
    c.env = 0.413
    c.grit = 0.841
    c.contrast = 1.097
    c.density = 0.0043
    c.rays = 0.0
    pulse = exp(-s2((local + 0.012) / 0.087))
    c.aux[1] = [min(8.0, 13.41 * local), pulse, t, 1.0]
    c.aux[2] = [pressure(t), t - BEAT, ending, q]
    c.lamp(
        0,
        (-4.83 + 7.29 * smooth(171.94, 174.77, t), 3.779, 0.937 + 1.174 * q),
        v([48.0, 28.0, 9.2]) * (0.773 + 0.47 * pulse),
        1.419,
        0.00171,
    )
    c.lamp(1, (-4.483, -0.27 + 4.41 * ending, 1.933), (6.1, 19.1, 42.71), 1.41, 0.003)
    c.lamp(
        2, (4.71, 2.73 - 3.619 * swing, 1.83), v([28.0, 16.0, 6.36]) * (1.0 + pulse), 1.187, 0.0037
    )
    c.lamp(3, (-0.317, -3.41, 1.87), (8.13, 10.51, 21.748), 1.797)
    c.lamp(4, (0.317, -0.61, 5.93), (19.372, 13.71, 6.183), 2.71)
    c.lamp(5, (0.113, 0.0, 2.43), pulse * v([31.17, 11.47, 2.831]), 2.319)


def s2(x):
    return x * x


cut_ae = ([Shot(START, "coda", reverse, endplate, 14, 0.414)], 175.0)
