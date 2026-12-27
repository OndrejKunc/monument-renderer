"""At sea. The phosphor target, the sweep on the water and the lamp at the headland."""

from city import *
from tide import sea
from nordmaritime import LAUNCH, CUTTER
import nordwash
from nordwaves import heights
from scipy.ndimage import gaussian_filter1d
import nordpatrol as equipment
import nordcoast
from edit import *
from typefoundry import legend
from echo import scope, contact
from scipy.interpolate import PchipInterpolator
from functools import lru_cache, partial

deck = mat("43474a", 0.623, 0.663, 0.0, 0.62)
cobalt = mat("103e8e", 0.273, 0.329, 0.064, 0.387)
navy = mat("081826", 0.51, 0.459, 0.018, 0.393)


def loft(z, w, keel, rail, chine):
    a = np.linspace(z[0], z[-1], 103)
    f = PchipInterpolator(z, np.stack([w, keel, rail, chine], axis=1))(a)
    b, y0, y1, y2 = f.T
    return a, b, y0, y1, y2


def keel(s, values, skin, trim=True):
    z, w, y0, y1, y2 = values
    for side in (-1, 1):

        def wall(h0, h1, q0, q1, coat):
            f = np.linspace(0.0, 1.0, 2)[:, None]
            s.add(
                surface(
                    w[None, :] * side * mix(q0, q1, f),
                    mix(h0[None, :], h1[None, :], f),
                    z[None, :],
                    flip=side > 0,
                ),
                I,
                coat,
            )

        wall(y0, y2, 0.041, 0.874, equipment.rubber)
        wall(
            y2, 0.846 * y2 + 0.154 * y1, 0.874, 0.894, equipment.orange if trim else equipment.navy
        )
        wall(
            0.846 * y2 + 0.154 * y1,
            0.638 * y2 + 0.362 * y1,
            0.894,
            0.933,
            equipment.navy if trim else skin,
        )
        wall(0.638 * y2 + 0.362 * y1, y1, 0.933, 1.0, skin)
        s.pipe(np.c_[w * side, y1, z], 0.081 if trim else 0.046, deck)
    s.add(surface(w[None, :] * v([[-1.0], [1.0]]), y1[None, :], z[None, :]), I, equipment.deck)
    for j in (0, -1):
        pts = [
            (-w[j] * 0.041, y0[j]),
            (w[j] * 0.041, y0[j]),
            (0.874 * w[j], y2[j]),
            (w[j], y1[j]),
            (-w[j], y1[j]),
            (-0.874 * w[j], y2[j]),
        ]
        s.add(solid(pts, 0.017), T(z=z[j]), skin)


def raft(t):
    return LAUNCH.ride(t)


@lru_cache(None)
def launch_hull():
    return loft(
        [-4.311, -2.14, 0.0, 1.773, 3.418, 4.041, 4.421],
        [0.873, 1.128, 1.166, 1.041, 0.717, 0.416, 0.043],
        [-0.81, -0.761, -0.61, -0.424, -0.138, 0.29, 0.85],
        [0.637, 0.621, 0.653, 0.721, 0.919, 1.074, 1.147],
        [0.071, 0.136, 0.181, 0.261, 0.58, 0.693, 0.973],
    )


@lru_cache(None)
def spray_root():
    # Four fore-and-aft strips on the skin, port then starboard at each
    # distance from the keel. Use the same ruled faces as keel() above.
    z, w, floor, _, chine = launch_hull()
    f = np.array([0.059, 0.059, 0.438, 0.438])[:, None]
    x = w * (0.041 + 0.833 * f) * np.array([-1.0, 1.0, -1.0, 1.0])[:, None]
    strips = np.stack([x, mix(floor, chine, f), np.broadcast_to(z, x.shape)], axis=-1)
    times = LAUNCH.epoch + np.arange(-LAUNCH.hz, LAUNCH.hz + 1) / LAUNCH.hz

    def contacts(t):
        m = LAUNCH.ride(t)
        p = strips @ m[:3, :3].T + m[:3, 3]
        wet = heights(p[..., [0, 2]], t, LAUNCH.spectrum) - p[..., 1]
        # Last wet point before the stem, interpolating the zero crossing.
        i = np.minimum(np.where(wet >= 0.0, np.arange(len(z)), 0).max(axis=1), len(z) - 2)
        r = np.arange(4)
        k = np.clip(wet[r, i] / np.maximum(0.00001, wet[r, i] - wet[r, i + 1]), 0.0, 1.0)
        return mix(p[r, i, 2], p[r, i + 1, 2], k) - m[2, 3]

    samples = np.stack([contacts(t) for t in times])
    # Filter the short chop. The outboard strip trails the leading one.
    a = gaussian_filter1d(samples[:, :2], 0.039 * LAUNCH.hz, axis=0)
    b = gaussian_filter1d(samples[:, 2:], 0.061 * LAUNCH.hz, axis=0)
    return PchipInterpolator(times, np.c_[a, b])


def boat(s):
    hull = launch_hull()
    keel(s, hull, equipment.navy, False)
    equipment.inflatable(s, hull)


def mast_call(t):
    return 1.343 * cos((t - 103.55) * 2.819)


def cutter(t):
    return CUTTER.ride(t)


def watch(s):
    # The cutter has a high flared bow, open aft work deck and a radar mast on the cabin roof.
    hull = loft(
        [-13.47, -8.25, -2.0, 4.67, 8.48, 11.331, 12.827, 13.775],
        [3.046, 3.396, 3.494, 3.337, 2.561, 1.421, 0.711, 0.081],
        [-1.426, -1.923, -2.16, -2.147, -2.086, -1.83, -0.736, 2.821],
        [1.874, 1.963, 2.091, 2.197, 2.54, 3.019, 3.42, 3.897],
        [-0.18, -0.259, -0.366, -0.06, 0.228, 0.916, 1.936, 3.403],
    )
    keel(s, hull, equipment.paint)
    z, w, y0, y1, y2 = hull
    # Red and blue diagonal identity stripes wrap around the hull on each side.
    for sign in (-1.0, 1.0):
        for start, width, shade in [(1.37, 1.21, equipment.orange), (0.89, 0.281, cobalt)]:
            v0 = np.linspace(0.0, 1.0, 24)[:, None]
            z0 = 4.841 + start + np.linspace(0.0, width, 13)[None, :] - 2.116 * v0
            x0 = np.interp(z0, z, w) * (0.934 + 0.067 * v0) + 0.009
            yy = np.interp(z0, z, y1)
            ylo = yy * 0.362 + np.interp(z0, z, y2) * 0.638
            s.add(surface(x0 * sign, mix(ylo, yy, v0), z0), I, shade)
        pts = np.c_[w * sign, y1, z]
        for h in (0.271, 0.614, 0.941):
            s.pipe(pts + v([0.0, h, 0.0]), 0.032, equipment.stainless, 9)
        s.link(pts[::5], pts[::5] + v([0.0, 0.973, 0.0]), 0.034, equipment.grey, n=9)
        # Reproject the raised characters on to the ruled bow surface, clear of the stanchions.
        obj, total = legend("CG 12", 0.074, 760, "BarlowCondensed-ExtraBold")
        xform = obj.data[:, :3].copy()
        along = 8.391 - 1.841 * sign * xform[:, 0] / total
        width = np.interp(along, z, w)
        top = np.interp(along, z, y1)
        chine = np.interp(along, z, y2)
        lo = top * 0.362 + 0.638 * chine
        ymid = top * 0.544 + 0.456 * lo
        yy = ymid + 1.711 * xform[:, 1] / total
        depth = width * (0.933 + 0.067 * (yy - lo) / (top - lo)) + 0.013 + 0.008 * xform[:, 2]
        s.add(Shape(np.c_[depth * sign, yy, along], obj.indices.copy()), I, navy)
    equipment.hull_face(s, hull)
    equipment.bridge(s)
    equipment.light_head(s, mast_call)
    equipment.winch(s)
    parent = s.parent
    s.cyl((0.0, 4.357, -12.941), 0.066, 5.047, steel)
    s.under(s.group(T(0.0, 2.066, -12.941) @ Y(1.513)))
    banner(s, h=1.447, height=4.781, phase=1.23, detail=1, rope=True)
    s.under(parent)


def gale(s, amount=1.0):
    # Streaks in the near field are occluded by both the mast and the waves.
    q = spray(
        s,
        27843,
        pos=(-1.0, 18.0, 0.0),
        spread=(39.0, 27.0, 43.0),
        vel=(4.4, -20.4, 6.17),
        variation=(0.531, 1.914, 1.26),
        color=(0.49, 0.606, 0.754),
        r=0.011 * amount,
        life=2.19,
        seed=393,
        mode=2,
    )
    q[:, 11] = np.clip(q[:, 11], 0.003, 0.022)


def patrol(small=False, fast=False):
    s = Scene(small)
    vessel = LAUNCH if fast else CUTTER
    sea(s, vessel.spectrum, n=674)
    s.under(s.group(lambda c: vessel.ride(c.t)))
    if fast:
        boat(s)
    else:
        watch(s)
    s.under(0)
    nordwash.bow(
        s,
        vessel.bow,
        vessel.beam,
        vessel.speed,
        vessel.spectrum,
        vessel.track,
        2,
        871 if fast else 3171,
    )
    gale(s)
    return s


def lantern_angle(t):
    return -1.586 + (t - 105.649) * 2.113


def headland(small=False):
    s = Scene(small)
    nordcoast.light_station(s, lantern_angle)
    gale(s, 1.47)
    return s


def position(m, p):
    return m[:3, 3] + m[:3, :3] @ v(p)


def watchlight(c):
    k = int(c.tall)
    u = c.u
    midnight(c)
    c.sun = (-0.412, 0.296, -0.739)
    c.key = (1.367, 1.674, 1.76)
    c.ambient = 0.327
    c.sky = (0.0042, 0.0123, 0.0231)
    c.horizon = (0.157, 0.213, 0.246)
    c.cloud = 1.516
    c.fog = (0.039, 0.078, 0.099)
    c.env = 0.393
    c.density = 0.0109
    c.exposure = 0.837
    c.bloom = 0.547
    c.rays = 0.073
    c.sunSize = 0.0
    c.stars = 0.0
    c.type = 102.0
    # The lens reads [crest height, half-beam, light range, shot index].
    c.aux[3, 3] = ("target", "sweep", "watch", "beacon").index(c.name) + 1
    c.contrast = 1.063
    c.probe = (8, 0.297, 0.114)
    pulse = 0.273 * smooth(102.67, 102.91, c.t) * (1.0 - smooth(102.943, 103.11, c.t))
    c.key = v(c.key) * (1.0 + pulse)
    if c.name == "beacon":
        src = (0.0, 41.73, 0.0)
        a = lantern_angle(c.t)
        c.aux[0] = [0.0, 41.73, 0.0, 0.89]
        c.aux[1] = [sin(a), -0.033, cos(a), 0.046]
        c.aux[3] = [0.0, 0.0, 376.0, 4.0]
        c.aux[4, 1:] = src
        c.lamp(0, src, (317.0, 163.0, 51.0), 2.17, 0.029)
        c.lamp(1, (-15.3, 25.7, 14.38), (377.0, 541.0, 693.0), 6.11, 0.0013)
        c.lamp(2, (-0.7, 4.7, 26.0), (93.0, 128.0, 183.0), 5.687, 0.0011)
        c.lamp(3, (2.27, 8.17, 6.87), (13.0, 5.74, 2.11), 1.31)
        c.shadow = (0.0, 19.5, 0.0, 39.91)
        c.density = 0.00491
        c.horizon = (0.147, 0.193, 0.227)
        c.exposure = 0.837
        c.bloom = 0.683
        camera(
            c,
            ((-21.43, 8.137, 89.913 + 4.0 * k), (-4.11 + 3.46 * k, 20.411, 0.0), 39.337, -2.047),
            ((5.677, 13.114, 76.747 + 6.0 * k), (2.917 - 1.837 * k, 20.831, 0.0), 42.47, 1.261),
            aperture=0.061,
            near=0.421,
        )
        return
    if c.name == "target":
        b = raft(c.t)
        src = v([-11.67, 9.854, -8.311])
        seek = position(b, [mix(-6.481, 3.719, u), 0.877, mix(1.411, 0.0, u)])
        c.aux[0] = [*src, 0.293]
        c.aux[1] = [*unit(seek - src), 0.106]
        c.aux[3, 1:3] = [LAUNCH.beam, 84.0]
        LAUNCH.wake(c, 1.541)
        # Projector reserves aux[5].w for the number of shutter samples.
        wet = spray_root()(c.t)
        c.aux[5, :3] = wet[:3]
        c.aux[4, 0] = wet[3]
        c.aux[4, 1:] = position(b, [0.0, 1.817, 0.0])
        c.lamp(0, seek + v([-1.0, 2.716, -1.0]), (6.11, 14.73, 26.8), 1.743, 0.007)
        c.lamp(1, position(b, [1.138, 2.218, 1.741]), (2.217, 1.391, 0.561), 1.241, 0.009)
        c.lamp(2, position(b, [0.0, 1.917, 0.067]), (0.136, 0.323, 0.397), 0.296)
        c.shadow = (*b[:3, 3], 11.138)
        p = b[:3, 3]
        camera(
            c,
            (
                (p + v([13.14 + 3.44 * k, 9.341, 11.441 + 5.293 * k])),
                p + v([0.0, 0.571, 0.0]),
                24.937 + 11.0 * k,
                4.061,
            ),
            (
                (p + v([8.41 + 4.39 * k, 5.673, 9.841 + 6.531 * k])),
                p + v([0.0, 0.971, 0.2]),
                25.336 + 9.836 * k,
                -4.341,
            ),
            aperture=0.041,
            near=0.227,
        )
    else:
        b = cutter(c.t)
        pos = b[:3, 3]
        src = position(b, [0.0, 8.427, 2.774])
        a = mast_call(c.t)
        axis = b[:3, :3] @ v([sin(a) * cos(0.201), -sin(0.201), cos(a) * cos(0.201)])
        src = src + 0.339 * axis
        c.aux[0] = [*src, 0.298]
        c.aux[1] = [*axis, 0.061]
        c.aux[3, 1:3] = [CUTTER.beam, 131.0]
        CUTTER.wake(c, 1.57)
        c.aux[4, 1:] = position(b, [0.0, 6.617, 3.677])
        c.lamp(0, src + axis * 0.432, (3.84, 7.11, 9.81), 0.671, 0.0031)
        c.lamp(1, position(b, (-7.0, 6.71, 12.14)), (81.0, 116.0, 143.0), 3.175, 0.0047)
        c.lamp(2, position(b, (0.0, 6.339, 4.31)), (5.47, 2.133, 0.739), 1.747, 0.0033)
        c.lamp(3, position(b, (6.83, 6.314, 0.791)), (17.877, 38.0, 79.0), 3.678, 0.0023)
        c.lamp(4, position(b, (0.0, 12.911, 0.193)), (1.8, 0.531, 0.073), 0.763, 0.017)
        c.shadow = (*position(b, [0.0, 3.912, 3.0]), 19.66)
        c.density = 0.00914
        if c.name == "sweep":
            camera(
                c,
                (
                    src + v([-2.431 - 0.377 * k, 0.377, 5.431 + 1.371 * k]),
                    src + v([-0.171, 0.0, 0.0]),
                    23.39 + 6 * k,
                    -4.16,
                ),
                (
                    src + v([2.631 + 1.23 * k, -1.13, 4.677 + 1.673 * k]),
                    src + v([0.237, -0.116, 0.0]),
                    24.71 + 8 * k,
                    1.683,
                ),
                aperture=0.041,
                near=0.116,
            )
            c.lamp(1, src + v([-1.77, 0.874, 1.139]), (4.761, 5.74, 7.3), 0.84)
            c.lamp(2, src + v([1.972, 0.261, 1.032]), (3.257, 1.011, 0.471), 0.824)
            c.lamp(3, src + v([1.24, 2.77, -1.041]), (9.717, 15.37, 21.13), 1.791)
            c.shadow = (*src, 3.871)
            c.bloom = 0.531
        else:
            camera(
                c,
                (
                    pos + v([-16.781 - 3.57 * k, 4.441, 25.917 + 15.93 * k]),
                    pos + v([0.0, 4.576, 3.02 - 1.719 * k]),
                    32.17 + 7 * k,
                    2.4,
                ),
                (
                    pos + v([-7.41 - 3.77 * k, 2.03, 22.26 + 10.213 * k]),
                    pos + v([0.0, 3.624, 4.413 - 1.37 * k]),
                    33.26 + 7 * k,
                    -5.796,
                ),
                aperture=0.074,
                near=0.367,
            )


speedboat = partial(patrol, fast=True)
cut_t = (
    [
        Shot(101.68, "contact", scope, contact, 11),
        Shot(102.49, "target", speedboat, watchlight, 13),
        Shot(103.7, "sweep", patrol, watchlight, 14),
        Shot(104.419, "watch", patrol, watchlight, 13),
        Shot(105.692, "beacon", headland, watchlight, 12),
    ],
    106.787,
)
