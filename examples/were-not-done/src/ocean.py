"""Northern passages. Plank-built hulls driven by a shared displacement field."""

from tide import *
from city import *
from works import rivets
from edit import *
import nordland
import nordmotion
import nordships
import nordwash

oak = mat("613820", 0.016, 0.71, 0.0, 0.61, 21)
walnut = mat("2f211b", 0.07, 0.69, 0.0, 0.71, 21)
rope = mat("735337", 0.04, 0.71, 0.0, 0.54)
brasswork = mat("bf8743", 0.84, 0.42, 0, 0.54)
pitchline = mat("1e1713", 0.32, 0.68, 0, 0.69)
flax = mat("fff0cd", 0.017, 0.88, 0.0, 0.27, 20)


def yard(s, h, width, drop, tilt, phase=0, plain=0, detail=True):
    # Taut upper bolt rope on a tapered yard, with a loose foot.
    s.link((-width * 0.545, h, 0.22), (width * 0.545, h, 0.22), width * 0.011, walnut, n=16)
    s.add(
        panel(120, 60) if detail else panel(44, 23),
        T(0.0, h - 0.5 * drop, 0.22) @ S(width, drop, width * 0.107),
        mat("ede3c4", 0.02, 0.83, 0.0, 0.19, 20, plain, phase),
    )
    if detail:
        for i in np.linspace(-0.492, 0.492, 29):
            s.hoop(
                (i * width, h - 0.026, 0.222), width * 0.013, width * 0.0029, rope, Z(pi / 2), n=11
            )
    for k in (-1, 1):
        a = (k * width * 0.502, h, 0.22)
        b = (0, h + width * 0.157, 0)
        s.link(a, b, width * 0.0025, rope, n=6)
        s.link(
            (k * width * 0.454, h - drop, 0.602),
            (k * width * 0.158, 1.37, -2.0),
            width * 0.0028,
            rope,
            n=6,
        )


def northsea(small=False):
    s = Scene(small)
    sea(s, nordmotion.STORM, 3275.0, 724)
    nordland.fjord(s)
    nordships.birds(s)
    for i, (_, _, _, dye, _, _) in enumerate(nordmotion.FLEET):
        g = s.group(lambda c, i=i: nordmotion.ride(c.t, i))
        s.under(g)
        detail = 2 if i == 0 else (1 if i <= 4 else 0)
        yaw = (0.168, 0.082, 0.241, 0.168, 0.082)[i % 5]
        nordships.dress(s, detail, i * 2.714, float(dye), yaw)
        s.under(0)
        size = nordmotion.FLEET[i, 2]

        def track(c, i=i):
            x, _, z, *_ = nordmotion.shipset(c.t)[i]
            return T(x, 0.0, z) @ Y(nordmotion.FLEET[i, 5])

        nordwash.bow(
            s,
            nordmotion.BOW * size,
            2.276 * size,
            nordmotion.FLEET[i, 4],
            nordmotion.STORM,
            track,
            2 if i == 0 else (1 if i <= 2 else 0),
            1337 + i,
        )
    return s


def passage(c):
    c.type = 100
    c.key = (9.21, 6.11, 3.54)
    c.sun = nordland.SUN
    c.sunSize = 1.49
    c.horizon = (0.381, 0.487, 0.621)
    c.sky = (0.016, 0.046, 0.091)
    c.density = 0.000597
    c.fog = (0.192, 0.264, 0.344)
    c.ambient = 0.89
    c.env = 0.61
    c.reflections = 0.78
    c.cloud = 1.478
    c.rays = 0.031
    c.dust = 0.0
    c.exposure = 0.614
    c.bloom = 0.62
    c.contrast = 1.046
    q = nordmotion.shipset(c.t)
    for slot, i in [(2, 0), (0, 1), (1, 2), (4, 3)]:
        x, y, z, pitch, roll, power, crest = q[i]
        c.aux[slot] = [x, z, nordmotion.BOW * nordmotion.FLEET[i, 2], power * 1.14]
    x, y, z, pitch, roll, power, crest = q[0]
    c.aux[3] = [crest, y, pitch, roll]
    c.shadow = (x, 5.0, z, 22.0)
    c.penumbra = 0.0076
    return z


def voyage(c):
    z = passage(c)
    x = nordmotion.CENTRE[0]
    k = 1.0 if c.tall else 0.0
    if c.name == "spray":
        camera(
            c,
            ((4.14 - 0.35 * k, 1.63, 12.316), (1.926, 1.479, 6.91), 43.0 + 7.0 * k, -2.14),
            ((1.38 + 0.15 * k, 1.241, 17.41), (0.31, 1.74, 11.06), 52.0 + 6.0 * k, 3.54),
            aperture=0.021,
            near=0.096,
            far=3821.0,
        )
    elif c.name in ("north", "fleet"):
        a = (
            (12.37 + 3.0 * k, 2.4 + 0.46 * k, 20.56 + 16.0 * k),
            (0.0, 5.641, 3.811),
            43.37 + 4.38 * k,
            -1.75,
        )
        b = (
            (4.451 + 1.0 * k, 3.28 + 0.31 * k, 26.24 + 14.0 * k),
            (0.0, 5.791, 2.45),
            41.34 + 5.68 * k,
            1.14,
        )
        if c.name == "north":
            camera(c, a, b, aperture=0.055, near=0.191, far=3821.0)
        else:
            # One crane move across both negatives. Scale the incoming
            # tangent by the durations (73 frames here, 46 in north).
            # This keeps the bow and the sun on continuous paths.
            u = c.u
            rise = u * u * (2.0 - u)
            tangent = (73.0 / 46.0) * u * (1.0 - u) ** 2

            def path(start, joint, end):
                return mix(joint, end, rise) + (joint - start) * tangent

            eye = path(v(a[0]), v(b[0]), v([-21.51 + 4.1 * k, 20.57, 46.6 + 13.0 * k]))
            aim = path(v(a[1]), v(b[1]), v([-0.431, 2.254, -6.36]))
            c.camera(
                eye,
                aim,
                path(a[2], b[2], 39.9),
                path(a[3], b[3], -0.69),
                aperture=mix(0.055, 0.078, rise),
                near=0.191,
                far=3821.0,
            )
            c.shadow = (x, 5.0 - rise, z - 5.0 * rise, 22.0 + 10.0 * rise)
    c.eye += v([x, 0.0, z])
    c.target += v([x, 0.0, z])
