"""The registry press. Dynamic paper, knurled feeders, a matching rubber die
and ink deposition at contact. Geometry in decimetre-based film units (100 mm).
"""

from blueprint import *
import instrument as inst
from edit import camera
from switchyard import frame_mark
from embers import spray

paper = mat("efe5ce", 0.012, 0.787, 0.0, 0.061, 262)
rimcoat = mat("dbceb3", 0.014, 0.791, 0.0, 0.231, 262, 0.0, 1.0)
carrier = mat("262328", 0.531, 0.521, 0.0, 0.271, 243)
varnished = mat("682312", 0.382, 0.347, 0.0, 0.334, 255)
table = mat("383231", 0.527, 0.543, 0.0, 0.184, 246)
pad = mat("241a19", 0.021, 0.76, 0.0, 0.213, 263)
dye = mat("761520", 0.052, 0.512, 0.0, 0.207, 263)
dry = mat("251f1e", 0.029, 0.753, 0.0, 0.247, 263)
guides = mat("4a453e", 0.714, 0.411, 0.0, 0.334, 242)
old = mat("584434", 0.716, 0.387, 0.0, 0.224, 242)
red = mat("85251a", 0.121, 0.567, 0.0, 0.336, 246)
tip = mat("b7a89c", 0.845, 0.221, 0.0, 0.114, 240)

STROKE = 1.773
CONTACT = 65.394
DWELL = 0.089
END = 65.727
PAGE = 3.331


def stroke(t):
    return 1.0 - smooth(65.037, CONTACT, t) ** 1.712 + smooth(CONTACT + DWELL, END, t)


def feed(t):
    return smooth(64.398, 64.913, t)


def rampos(t):
    return 0.00019 + stroke(t) * STROKE


def impact(t):
    x = max(0.0, t - CONTACT)
    return exp(-16.41 * x) * sin(77.0 * x)


def manual(c):
    return T(OFFSET[0], OFFSET[1], rampos(c.t)) @ Z(TILT)


def sheet(s, k):
    surf = mat("ede4d1", 0.018, 0.839, 0.0, 0.073, 262, k)

    def advance(c, idx=k):
        return T(0.0, PAGE * (feed(c.t) - idx), 0.0)

    gid = s.group(advance, 0)
    s.under(gid)
    s.add(panel(136, 192), S(2.1, 2.97, 1.0), surf)
    # The cut edges hold their finite thickness while crossing the gap.
    row = np.linspace(-0.5, 0.5, 161)[None, :]
    thick = v([[-0.0039], [0.0]])
    for edge in (-0.5, 0.5):
        s.add(surface(row, edge, thick), S(2.10, 2.97, 1.0), rimcoat)
        s.add(surface(edge, row, thick), S(2.10, 2.97, 1.0), rimcoat)
    s.add(panel(136, 192).place(T(z=-0.0039)), S(2.10, 2.97, 1.0), rimcoat)
    s.under(0)


def rollers(s):
    # The angular displacement matches the sheet travel along the underside.
    for sign in (-1, 1):
        x = 1.462 * sign
        for r, z, h, f in [
            (0.11, 1.296, 2.89, inst.stainless),
            (0.171, 0.164, 0.59, inst.gunmetal),
            (0.196, 0.421, 0.177, inst.brass),
            (0.181, 0.579, 0.172, inst.ironblack),
            (0.154, 0.644, 0.081, inst.rub),
            (0.132, 0.706, 0.046, inst.steelblue),
        ]:
            s.cyl((x, 0.0, z), r, h, f, X(pi / 2), n=59, b=0.036)
        inst.threaded(s, T(x, 0.0, 0.188) @ X(pi / 2), 0.198, 7, 0.263, inst.sheen)
        for t in (1.061, 1.091, 1.148):
            s.box((sign * t, 0.0, 0.019), (0.017, 4.114, 0.067), tip if t == 1.091 else old, 0.081)
        s.box((sign * 1.193, 0, 0.011), (0.097, 4.139, 0.133), carrier)
        for y in (1.574, -1.574):
            s.box((x, y, 0.084), (0.603, 0.403, 0.223), guides, 0.059)
            s.box((x, y, 0.133), (0.486, 0.323, 0.196), carrier, 0.053)
            s.cyl((x, y, 0.222), 0.143, 0.107, inst.gunmetal, X(pi / 2), n=44)
            s.cyl((x, y, 0.269), 0.104, 0.097, tip, X(pi / 2), n=14)
            s.cyl((x, y, 0.318), 0.086, 0.034, old, X(pi / 2), n=47)
            inst.panhead(s, T(x, y, 0.34) @ Z(y) @ S(0.067), tip)
            mm = T(x, y, 0.213) @ inst.array(8, x=0.161, phase=0.5)
            inst.strain(s, mm @ X(pi / 2), 0.014, 3, inst.rub)
        # One shaft carries all five lined steel wheels, wrapped in cork.
        s.under(
            s.group(
                lambda c, sign=sign: T(0.0, 1.574 * sign, 0.19) @ X(PAGE / 0.189 * feed(c.t)), 0
            )
        )
        s.cyl((0.0, 0.0, 0.0), 0.117, 2.936, inst.steelblue, Z(pi / 2), n=62)
        for q in (-0.831, -0.423, 0.0, 0.423, 0.831):
            s.cyl((q, 0.0, 0.0), 0.189, 0.216, dry, Z(pi / 2), n=76, b=0.027)
            for dx in (-0.104, 0.104):
                s.cyl((q + dx, 0.0, 0.0), 0.188, 0.013, inst.brass, Z(pi / 2), n=64, b=0.044)
                s.cyl((q + dx * 1.174, 0.0, 0.0), 0.139, 0.031, old, Z(pi / 2), n=46)
                s.cyl((q + dx * 1.422, 0.0, 0.0), 0.122, 0.013, inst.sheen, Z(pi / 2), n=46)
            for dx in (-0.057, 0.057):
                s.add(rim(0.009, 66, 5), T(q + dx, 0.0, 0.0) @ Z(pi / 2) @ S(0.187), pad)
            # Fine grooves cut around the perimeter of each tyre.
            matlist = v([T(q, 0.0, 0.0) @ X(t) @ T(z=0.1883) for t in np.arange(53) * tau / 53])
            s.add(cube(0), matlist @ S(0.18, 0.0031, 0.0013), carrier)
            s.add(cube(0), matlist[::7] @ S(0.046, 0.004, 0.0015), guides)
        s.under(0)
        mm = v([T(1.195 * sign, y, 0.091) @ Z(0.491 * y) for y in np.linspace(-1.763, 1.76, 17)])
        inst.panhead(s, mm @ S(0.022), inst.gunmetal)


def punch(s):
    s.under(s.group(manual, 0))
    die, scale = seal_outline()
    # Letterpress face and rectangular key lines are set 0.8 mm into the shoe.
    s.add(die, T(z=0.004) @ S(scale, scale, 0.008), dye)
    for k in (-1.0, 1.0):
        for rr, h, g in [(0.731, 0.248, 0.021), (0.687, 0.207, 0.007)]:
            s.box((0.0, k * h, 0.004), (rr * 2 + g, g, 0.008), dye, 0.041)
            s.box((k * rr, 0.0, 0.004), (g, h * 2, 0.008), dye, 0.041)
    for h, z0, w, d, finish in [
        (0.055, 0.035, 1.567, 0.599, pad),
        (0.019, 0.071, 1.591, 0.622, red),
        (0.051, 0.105, 1.611, 0.647, old),
        (0.011, 0.136, 1.621, 0.651, inst.sheen),
        (0.097, 0.187, 1.663, 0.692, inst.steelblue),
        (0.017, 0.244, 1.654, 0.671, carrier),
        (0.061, 0.281, 1.643, 0.662, inst.brass),
        (0.021, 0.307, 1.607, 0.616, guides),
        (0.181, 0.397, 0.954, 0.56, carrier),
        (0.068, 0.493, 0.789, 0.544, inst.rub),
    ]:
        s.box((0.0, 0.0, z0), (w, d, h), finish, 0.029)
    s.cyl((0.0, 0.0, 1.924), 0.218, 2.946, tip, X(pi / 2), n=81)
    for z, r, h, f in [
        (0.526, 0.296, 0.043, inst.ironblack),
        (0.579, 0.261, 0.071, inst.brass),
        (0.637, 0.276, 0.061, inst.rub),
        (0.711, 0.299, 0.087, old),
        (0.754, 0.287, 0.041, tip),
        (0.829, 0.264, 0.14, inst.ironblack),
        (0.929, 0.291, 0.083, inst.brass),
    ]:
        inst.disc(s, r, z, h, f, 68)
    inst.threaded(s, T(z=0.978) @ X(pi / 2), 0.226, 19, 0.562, inst.sheen)
    for sign in (-1.0, 1.0):
        s.cyl((0.697 * sign, 0.0, 0.387), 0.088, 0.159, inst.ironblack, X(pi / 2), n=8)
        s.cyl((0.697 * sign, 0.0, 0.461), 0.039, 0.061, tip, X(pi / 2), n=10)
        s.box((0.523 * sign, 0.0, 0.413), (0.112, 0.474, 0.161), guides, 0.127, Z(sign * 0.058))
        for z in (0.164, 0.211):
            s.box((0.0, sign * 0.344, z), (1.541, 0.008, 0.008), old, 0.051)
        ms = v(
            [
                T(x, sign * 0.347, 0.19) @ Y(sign * 1.431 * x) @ X(-sign * pi / 2.0)
                for x in np.linspace(-0.75, 0.75, 12)
            ]
        )
        inst.panhead(s, ms @ S(0.018), inst.rub)
        ms = v([T(sign * 0.673, y, 0.317) @ X(pi / 2) for y in (-0.203, 0.203)])
        inst.strain(s, ms, 0.031, 4, inst.steelblue)
        for x in (-0.41, 0.41):
            s.box((x, sign * 0.193, 0.421), (0.118, 0.181, 0.227), inst.gunmetal, 0.059)
    s.under(0)
    # The fixed housing overlaps the entire ram travel at both ends.
    s.box((0.0, 0.0, 2.973), (3.277, 0.46, 0.424), carrier, 0.043)
    s.cyl((OFFSET[0], OFFSET[1], 3.213), 0.374, 0.834, old, X(pi / 2), n=57)
    for r, z, h, f in [
        (0.153, 2.68, 0.243, inst.rub),
        (0.273, 2.824, 0.167, oil),
        (0.42, 2.847, 0.041, tip),
    ]:
        s.cyl((OFFSET[0], OFFSET[1], z), r, h, f, X(pi / 2), n=51)


def stamp(small=False):
    s = Scene(small)
    s.atlas = ink_plates()
    s.box((0.0, 0.0, -0.391), (4.338, 6.6, 0.652), carrier, 0.031)
    s.box((0.0, 0.0, -0.039), (3.3, 6.0, 0.052), table, 0.015)
    s.box((0.0, 0.0, -0.011), (2.52, 6.0, 0.009), guides, 0.004)
    for k in range(2):
        sheet(s, k)
    rollers(s)
    punch(s)
    for i in range(2):
        a = spray(
            s,
            347,
            at=CONTACT,
            pos=(0.0, 0.0, 0.032),
            spread=(0.749, 0.309, 0.021),
            vel=(0.0, 0.0, 0.427),
            variation=(0.311, 0.331, 0.283),
            g=(0.0, 0.0, -3.927),
            r=0.001173,
            life=0.342,
            mode=3,
            seed=822 + i,
            span=0.044,
            color=(1.61, 0.894, 0.536) if i else (0.83, 0.937, 1.16),
        )
        a[:, 4:6] += unit(a[:, :2]) * 0.961
    return s


def review(c):
    k = int(c.tall)
    c.key = (1.661, 1.413, 1.14)
    c.sun = (-0.617, 0.448, 0.537)
    c.env = 0.349
    c.exposure = 0.519
    c.bloom = 0.539
    c.probe = (1, 0.38, 0.136)
    c.yaw = -0.127
    c.contrast = 1.123
    c.reflections = 0.563
    c.lamp(0, (-1.298, 0.593, 1.38), (1.79, 3.241, 5.477), 0.221, 0.008)
    c.lamp(1, (1.301, -1.063, 0.947), (3.814, 1.783, 0.681), 0.311, 0.006)
    c.lamp(2, (-0.667, -1.642, 1.184), (0.97, 0.417, 0.146), 0.332, 0.002)
    c.lamp(3, (0.716, 0.663, 1.38), (3.36, 2.45, 1.38), 0.417, 0.003)
    c.shade(0, 0.847, (-0.169, 0.119, 0.042), 1.553)
    c.shade(3, 0.953, (0.0, 0.047, 0.046), 1.467)
    c.lamp(4, (-1.01, -0.476, 0.44), (0.436, 0.749, 1.73), 0.19, 0.001)
    c.aux[1, 2] = smooth(CONTACT - 0.001, CONTACT + 0.002, c.t)
    c.aux[1, 3] = feed(c.t)
    if c.name == "form":
        camera(
            c,
            (
                (1.023 - 0.61 * k, 0.994, 1.083 + 2.036 * k),
                (0.118 - 0.113 * k, 1.031, 0.011),
                39.0 + 17 * k,
                3.77,
            ),
            ((0.124, 0.779, 1.761 + 1.663 * k), (0.0, 0.835, 0.0), 38.0 + 17 * k, -2.14),
            aperture=0.011,
            near=0.023,
        )
        frame_mark(c, (0.608, 1.192, 0.0), 0.801, 0.461 - 0.087 * k, 1.0 - smooth(0.0, 0.527, c.u))
        c.focus = float(norm(c.eye - v([0.43 - 0.43 * c.u, 1.177 - 0.313 * c.u, 0.0]))[0])
    elif c.name == "press":
        camera(
            c,
            ((0.79, -1.272, 0.917 + 0.276 * k), (0.0, -0.033, 0.492), 49.0, 4.69),
            (
                (-0.021, -1.31 - 1.026 * k, 0.757 + 0.687 * k),
                (0.0, -0.179 * k, 0.093),
                48.0 + 14.41 * k,
                -1.08,
            ),
            aperture=0.013,
            near=0.021,
        )
        c.eye += v([0.009, 0.004, -0.043]) * impact(c.t)
        c.target += v([0.0, 0.008, 0.039]) * impact(c.t)
        c.focus = float(
            norm(
                c.eye
                - v(
                    [
                        0.097,
                        -0.293 * (1.0 - smooth(65.42, 65.59, c.t)),
                        min(0.671, rampos(c.t) + 0.031) * (1.0 - smooth(65.423, 65.59, c.t)),
                    ]
                )
            )[0]
        )
    else:
        camera(
            c,
            (
                (0.238, -1.274 - 1.02 * k, 1.497 + 1.037 * k),
                (0.0, -0.027, 0.0),
                33.4 + 13 * k,
                -5.177,
            ),
            (
                (-0.143, -0.821 - 1.47 * k, 1.756 + 1.167 * k),
                (0.018, -0.015, 0.0),
                34.4 + 11 * k,
                1.716,
            ),
            aperture=0.0111,
            near=0.028,
        )
