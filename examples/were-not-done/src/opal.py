"""Distance, attenuation and the metalwork in the west rose.
Optical transmission is laid out in metres with the same compass as the carved tracery.
No picture plates. The sunlight, volume and floor sample one physical glass plane.
"""

from gothic import *
import cv2

copper = mat("8f5a2c", 0.84, 0.381, 0.0, 0.212)
enamel = mat("081731", 0.47, 0.182, 0.0, 0.041)
bronzed = mat("ddb476", 0.84, 0.28, 0.013, 0.234)
prism = mat("1f2457", 0.09, 0.24, 1.0, 0.017, 230)
darkgold = mat("684630", 0.87, 0.28, 0, 0.282)
darkstone = mat("594d43", 0.134, 0.69, 0.0, 0.322, 6)
raised = mat("b7ad9e", 0.134, 0.685, 0.0, 0.387, 6)
warmcream = mat("ffe6a3", 0.31, 0.27, 0.54, 0.049)
wax = mat("e5cda9", 0.04, 0.481, 0.024, 0.056)
spark = mat("ffae49", 0.0, 0.41, 28.0, 0.0, 231)
oak = mat("38201a", 0.11, 0.405, 0.0, 0.51, 232)
nut = mat("653a23", 0.137, 0.396, 0.0, 0.21, 232)
ebon = mat("1c1517", 0.17, 0.543, 0.0, 0.381, 232)
# Colour coordinates before attenuation by the air on either side of the glass.
palette = dict(
    blue="143bc3",
    cobalt="17258b",
    lapis="304fcd",
    ice="61aed7",
    sky="3d7de0",
    night="091653",
    sea="0c858a",
    emerald="126762",
    turquoise="3da789",
    pale="b4cee0",
    cream="efd399",
    pearl="f7e6bf",
    scarlet="bd1d22",
    carmine="8d1022",
    red="e4301a",
    wine="530d23",
    rust="b34414",
    gold="e99226",
    honey="eeb854",
    brown="884921",
    violet="4e368c",
    berry="882648",
    black="0c0a08",
)
PIGMENTS = {k: tuple(bytes.fromhex(f)) for k, f in palette.items()}
# A circle of clear 14.36m, 32mm structural leads, 9 to 16mm secondary leads.
R = 7.20


def oval(x, y, rx, ry=None, a=0.0, n=32):
    t = np.arange(n) * tau / n
    res = np.c_[rx * np.cos(t), (ry or rx) * np.sin(t)]
    return res @ np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]) + [x, y]


def leaf(x, y, rx, ry, a=0.0):
    t = np.linspace(0, pi, 15)
    pts = np.c_[rx * np.sin(t) ** 1.77, ry * np.cos(t)]
    pts = np.r_[pts, pts[-2:0:-1] * [-1, 1]]
    return pts @ np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]) + [x, y]


def pointstar(x, y, r):
    a = tau * np.arange(10) / 10
    q = np.where(np.arange(10) % 2 == 0, r, 0.381966 * r)
    return np.c_[x + q * np.sin(a), y + q * np.cos(a)]


@lru_cache(1)
def transmittance(n=4096):
    ab = np.zeros((n, n, 4), "uint8")
    px = n / (2 * R)
    rgen = np.random.default_rng(42)
    # Lead joins sit on the interior surface. Alpha is the area of clear glass.
    came = (3, 2, 2, 0)

    def draw(pts, c="pearl", w=0.011, rotate=0.0, center=(0.0, 0.0), gain=1.0):
        co, si = cos(rotate), sin(rotate)
        xy = np.asarray(pts) @ np.array([[co, si], [-si, co]]) + center
        coord = np.rint((xy + R) * px - 0.5).astype("int32")
        if c is not None:
            intensity = gain * rgen.uniform(0.86, 1.065)
            fill = (
                *[min(255, int(f * intensity)) for f in PIGMENTS[c]],
                255 if c != "black" else 0,
            )
            cv2.fillPoly(ab, [coord], fill, lineType=8)
        if w > 0:
            cv2.polylines(ab, [coord], True, came, max(1, round(w * px)), 8)

    def tile(r0, r1, steps, pa, w=0.012, phase=0.5):
        d = tau / steps
        aa = np.linspace(-0.5 * d, 0.5 * d, 6)
        polygon = np.c_[np.sin(aa), np.cos(aa)]
        for k in range(steps):
            draw(np.r_[r0 * polygon, r1 * polygon[::-1]], pa[k % len(pa)], w, (phase + k) * d)

    def roundel(radius, c):
        draw(oval(0, 0, radius, n=512), c, 0.006)

    def button(cx, cy, r, num, colors, turn, xform):
        cx, cy = cos(xform) * cx - sin(xform) * cy, sin(xform) * cx + cos(xform) * cy

        def put(points, c, z=0, w=0.011):
            draw(points, c, w, xform + z, (cx, cy))

        put(oval(0.0, 0.0, r), "cream", w=0.013)
        put(oval(0.0, 0.0, 0.922 * r), "blue", w=0.013)
        for k in range(num):
            a = turn + tau * k / num
            put(oval(0.0, 0.505 * r, 0.162 * r, 0.303 * r), colors[k % len(colors)], a)
            put(oval(0.0, 0.801 * r, 0.068 * r, n=14), "pearl", a + pi / num, 0.007)
        put(oval(0.0, 0.0, r * 0.31), "gold", w=0.012)
        put(oval(0.0, 0.0, r * 0.171), "pearl", w=0.008)

    roundel(7.21, "night")
    for num, r, h, w in [(48, 4.36, 2.52, 0.411), (24, 2.11, 2.18, 0.494)]:
        for i in range(num):
            a = tau * i / num
            center = (-r * sin(a), r * cos(a))
            dark, face, deep, vein, stem = [
                ("carmine", "red", "night", "blue", "ice"),
                ("cobalt", "ice", "wine", "scarlet", "gold"),
                ("wine", "scarlet", "cobalt", "lapis", "ice"),
                ("cobalt", "sky", "wine", "carmine", "pearl"),
            ][i % 4]

            def pane(curve, c="pearl", wd=0.012, ph=0.0):
                draw(curve, c, wd, a + ph, center)

            for k, (b, d) in enumerate(
                ((0.0, 0.25), (0.25, 0.414), (0.414, 0.65), (0.65, 0.822), (0.822, 1.081))
            ):
                rw = w * (1.0 + d * 0.816)
                pane(
                    [(-w, b * h), (w, b * h), (rw, d * h), (-rw, d * h)],
                    "lapis" if (k + i) % 2 else "sky",
                    0.014,
                )
            for x in (-1, 1):
                for i2 in range(6):
                    f = i2 / 6
                    x0 = x * w * (0.667 + 0.201 * f)
                    pane(
                        leaf(x0, (0.123 + 0.137 * f * 6) * h, 0.09, 0.187 - 0.031 * f, x * 0.19),
                        ("emerald", "turquoise", "gold", "scarlet", "ice", "carmine")[
                            (i2 + i % 2) % 6
                        ],
                    )
                    pane(oval(x0, 0.041 * h + 0.144 * i2 * h, 0.039, n=16), "cream", 0.011)
            pane(leaf(0.0, h * 0.481, 0.763 * w, 0.471 * h), "honey", 0.022)
            pane(leaf(0.0, h * 0.482, 0.669 * w, 0.413 * h), deep, 0.014)
            pane(leaf(0.0, h * 0.49, 0.576 * w, 0.413 * h), vein, 0.014)
            pane(leaf(0.0, h * 0.504, 0.362 * w, 0.389 * h), stem, 0.012)
            # Stem, palmettes, small flowering eyes and the trefoil.
            for x in (-1, 1):
                pane(leaf(0.231 * w * x, h * 0.356, 0.066, 0.213, x * 0.461), face)
                pane(leaf(0.343 * w * x, h * 0.194, 0.077, 0.155, -x * 0.493), dark)
                pane(leaf(0.31 * w * x, h * 0.492, 0.053, 0.141, -x * 0.464), "cream")
            pane([(-0.023, 0.0), (-0.012, h * 0.517), (0.014, h * 0.517), (0.027, 0.0)], "honey")
            button(0.0, r + h * 0.311, w * 0.371, 5, ("scarlet", "sky", "red"), 0.0, a)
            button(0.0, r + h * 0.824, w * 0.486, 6, ("ice", "honey", "scarlet"), 0.0, a)
            button(0.0, r + h * 0.614, w * 0.873, 8, (face, stem), pi / 8, a)
            # Pintled lines between bays are opaque when projected down the nave.
            pane([(-0.02, 0.0), (0.02, 0.0), (0.039, h), (-0.039, h)], "black", 0.022, pi / num)
        tile(r + h - 0.114, r + h + 0.037, num * 4, ("gold", "scarlet", "pearl", "lapis"), 0.021)
    for rr, w in ((6.97, 0.146), (6.771, 0.054), (4.29, 0.214), (2.141, 0.135), (1.078, 0.101)):
        draw(oval(0.0, 0.0, rr, n=720), None, w)
    tile(6.96, 7.23, 144, ("carmine", "gold", "sky", "honey"), 0.038)
    roundel(2.093, "lapis")
    tile(2.001, 2.104, 96, ("blue", "ice", "scarlet", "violet"), 0.021)
    for i in range(12):
        a = tau * i / 12
        pos = (-1.59 * sin(a), 1.59 * cos(a))
        for sign in (-1, 1):
            draw(leaf(0.224 * sign, 1.81, 0.121, 0.26, sign * 0.515), "scarlet", 0.017, a)
            draw(leaf(0.16 * sign, 1.293, 0.106, 0.183, -sign * 0.421), "sky", 0.017, a)
            draw(leaf(0.392 * sign, 1.667, 0.066, 0.247, -sign * 0.298), "ice", 0.017, a)
        draw(oval(0.0, 1.59, 0.377, 0.425), "gold", 0.015, a)
        draw(oval(0.0, 1.59, 0.342, 0.399), "cobalt", 0.009, a)
        for j in range(20):
            ph = tau * j / 20
            draw(oval(0.302 * sin(ph), 1.59 + 0.359 * cos(ph), 0.015, n=10), "ice", 0.006, a)
        draw(pointstar(*pos, 0.268), "pearl", 0.019)
        for k in range(5):
            phi = -k * tau / 5
            draw([(0, 0), (0.059, 0.081), (0, 0.257)], "honey", 0.006, phi, pos)
        draw(
            [(-0.021, 1.09), (0.021, 1.09), (0.054, 2.121), (-0.054, 2.121)],
            "black",
            0.009,
            a + pi / 12,
        )
    roundel(1.11, "black")
    tile(1.103, 1.182, 128, ("gold", "scarlet", "pearl", "violet"), 0.014)
    return ab


def gilding(s):
    """Scaled maritime compass. Set into the intrados, not painted on the disc."""
    # The projecting stock gives the compass exactly the same parallax as at sea.
    k = 4.51
    m = T(0, 0, -1.416) @ Y(pi) @ Z(0.037 + 0.088 * sin(2.731 * 51.07 + 0.9)) @ S(k)
    hub = lathe(
        [
            (0.0, 0.0),
            (0.283, 0.0),
            (0.281, 0.008),
            (0.253, 0.019),
            (0.251, 0.029),
            (0.239, 0.039),
            (0.207, 0.039),
            (0.204, 0.064),
            (0.178, 0.084),
            (0.174, 0.089),
            (0.148, 0.089),
            (0.14, 0.08),
            (0.0, 0.08),
        ],
        128,
    )
    s.add(hub, m @ T(z=-0.414) @ X(-pi / 2), bronzed)
    s.add(drum(120, 0.064), m @ T(z=-0.496) @ X(pi / 2) @ S(0.155, 0.017, 0.155), enamel)
    for r, t, z, hue in (
        (0.249, 0.006, -0.437, copper),
        (0.222, 0.008, -0.452, copper),
        (0.202, 0.003, -0.463, copper),
        (0.187, 0.004, -0.48, bronzed),
        (0.166, 0.002, -0.503, copper),
        (0.151, 0.003, -0.504, bronzed),
        (0.143, 0.0014, -0.505, copper),
        (0.111, 0.001, -0.505, bronzed),
    ):
        s.add(rim(t / r, 128, 8), m @ T(z=z) @ X(pi / 2) @ S(r), hue)
    for n, r, z, rr, cc in (
        (24, 0.232, -0.455, 0.007, gilt),
        (96, 0.136, -0.505, 0.0021, bronzed),
        (32, 0.191, -0.483, 0.0036, bronzed),
    ):
        s.add(ball(11, 7), m @ v([Z(tau * j / n) @ T(0.0, r, z) @ S(rr) for j in range(n)]), cc)
    diamonds = v([Z(tau * j / 12.0) @ T(0.0, 0.125, -0.506) for j in range(12)])
    s.add(
        solid([(0.0, 0.009), (0.007, 0.0), (0.0, -0.009), (-0.007, 0.0)], 0.003),
        m @ diamonds,
        warmcream,
    )
    # Folded metal points alternate between gilded and engraved faces.
    for j in range(3):
        h = [0.109, 0.088, 0.071][j]
        b = [0.027, 0.017, 0.011][j]
        mt = m @ v(
            [
                T(z=-0.509 + (i % 2) * 0.003) @ Z(tau * i / 16)
                for i in range(16)
                if (0 if i % 4 == 0 else 1 if i % 2 == 0 else 2) == j
            ]
        )
        for sign in (-1, 1):
            a = solid([(0.0, 0.0), (0.0, h), (sign * b, 0.029)], 0.003)
            s.add(a, mt @ Y(sign * 0.139), warmcream if sign > 0 else copper)
    for r, z, d, f in (
        (0.022, -0.516, 0.014, gilt),
        (0.016, -0.525, 0.007, enamel),
        (0.011, -0.527, 0.007, bronzed),
    ):
        s.add(drum(48, 0.073), m @ T(0.0, 0.0, z) @ X(pi / 2) @ S(r, d, r), f)
    s.add(ball(28, 16), m @ T(z=-0.532) @ S(0.008, 0.008, 0.004), warmcream)


def lancets(s, inner, outer, count, thickness):
    h = outer - inner
    ms = v([Z(k * tau / count) for k in range(count)])
    pilaster = ms @ Z(pi / count) @ T(0.0, inner, 0.012)
    # A shaft and a capital at the foot of every petal, mitred undercut at the springing.
    q = thickness
    profile = [
        (1.213, 0.0),
        (1.34, 0.068),
        (1.086, 0.092),
        (0.92, 0.178),
        (0.85, 0.21),
        (0.68, 0.259),
        (0.62, h * 0.583),
        (0.691, h * 0.588),
        (0.668, h * 0.601),
        (0.916, h * 0.618),
        (1.216, h * 0.668),
        (1.18, h * 0.692),
        (0.952, h * 0.718),
        (0.935, h * 0.88),
        (1.36, h * 0.967),
        (1.4, h),
    ]
    s.add(lathe(profile, 18, 6, 0.094), pilaster @ T(z=0.075) @ S(q, 1.0, 1.43 * q), raised)
    s.add(cube(0.017, 1), pilaster @ T(0.0, h * 0.5, -0.05) @ S(q * 1.738, h, q * 2.016), darkstone)
    s.add(
        drum(10, 0.02),
        pilaster @ T(0.0, h * 0.512, 0.074 + q * 0.924) @ S(q * 0.114, h * 0.58, q * 0.114),
        bronzed,
    )
    for y, r, t in [
        (0.073, 1.388, 0.031),
        (0.192, 0.91, 0.029),
        (0.578 * h, 0.769, 0.02),
        (0.619 * h, 1.044, 0.027),
        (0.679 * h, 1.311, 0.038),
    ]:
        s.add(drum(14, 0.041), pilaster @ T(y=y, z=0.075) @ S(r * q, t, r * 1.43 * q), bronzed)
    wd = (outer - h * 0.307) * sin(pi / count)
    # Shapes are Gothic court lines: flat ends under the stone rings, two centred arches at tips.
    u = np.linspace(0.0, 1.0, 28)
    for sign in (-1, 1):
        xx = wd * sign * (1.0 - np.power(u, 1.89))
        yy = inner + h * (0.651 + 0.379 * u)
        for factor, z, width, style in [
            (1.0, 0.049, 0.87, darkstone),
            (0.916, 0.162, 0.477, raised),
            (0.761, 0.091, 0.268, gilt),
        ]:
            s.add(
                ribbon(np.c_[xx * factor, yy + (factor - 1.0) * 0.32, z + 0.0 * u], width * q, 12),
                ms,
                style,
            )
    ro = 0.395 if count == 24 else 0.36
    mg = ms @ T(0.0, inner + h * 0.619, 0.004)
    s.add(wheel(0.819, 56), mg @ X(pi / 2) @ S(ro, 0.236, ro), darkstone)
    s.add(rim(0.045, 42, 8), mg @ T(z=0.118) @ X(pi / 2) @ S(ro * 0.891), bronzed)
    # Small punched quatrefoils by the apex of every window.
    for j in range(4):
        m4 = ms @ T(0.0, inner + h * 0.816, 0.012) @ Z(j * pi / 2.0) @ T(y=0.117)
        s.add(wheel(0.833, 18), m4 @ X(pi / 2) @ S(0.101, 0.089, 0.101), lead)
    for sign in (-1, 1):
        s.add(
            ball(12, 6),
            pilaster @ T(0.721 * sign * q, h * 0.641, q + 0.048) @ S(0.07, 0.096, 0.073),
            bronzed,
        )


def window_rose(s):
    s.atlas = transmittance()
    parent = s.parent
    s.under(s.group(T(0, 20.0, 0)))
    s.cyl((0.0, 0.0, -0.23), 7.181, 0.097, prism, X(pi / 2), n=264, b=0.0)
    for r, w, h, z, finish in [
        (7.81, 0.58, 1.11, -0.23, darkstone),
        (7.996, 0.31, 0.71, 0.34, raised),
        (7.69, 0.102, 0.41, 0.69, bone),
        (7.43, 0.123, 0.381, 0.36, gilt),
        (7.241, 0.13, 0.43, 0.117, raised),
        (6.915, 0.146, 0.33, 0.041, darkstone),
        (6.736, 0.052, 0.21, 0.076, gilt),
        (4.505, 0.239, 0.492, 0.086, darkstone),
        (4.257, 0.071, 0.38, 0.127, raised),
        (4.147, 0.044, 0.2, 0.08, gilt),
        (2.13, 0.185, 0.34, 0.06, lead),
        (2.281, 0.053, 0.27, 0.11, gilt),
        (1.124, 0.142, 0.451, 0.16, darkstone),
        (0.934, 0.048, 0.231, 0.1, gilt),
    ]:
        s.add(wheel(1.0 - w / r, 212), T(0.0, 0.0, z) @ X(pi / 2) @ S(r, h, r), finish)
        s.hoop((0, 0, z + h * 0.5), r - w * 0.56, w * 0.337, finish, X(pi / 2), 176)
    for r, z, t, col in (
        (4.451, 0.359, 0.032, gilt),
        (4.311, 0.379, 0.043, gilt),
        (2.058, 0.249, 0.038, copper),
        (7.921, 0.683, 0.063, bronzed),
        (7.634, 0.893, 0.047, bone),
        (7.493, 0.481, 0.072, darkstone),
    ):
        s.hoop((0, 0, z), r, t, col, X(pi / 2), 256)
    lancets(s, 2.207, 4.217, 24, 0.083)
    lancets(s, 4.437, 6.802, 48, 0.072)
    # Upright gold stars held between cambered blades and engraved leaf borders.
    ms = v([Z(k * tau / 12) for k in range(12)])
    mn = ms @ Z(pi / 12) @ T(0.0, 1.05, 0.075)
    shaft = lathe(
        [
            (0.153, 0.0),
            (0.181, 0.166),
            (0.093, 0.254),
            (0.049, 0.424),
            (0.058, 0.773),
            (0.173, 0.927),
            (0.172, 1.032),
        ],
        27,
        9,
        0.084,
    )
    s.add(shaft, mn, darkstone)
    s.add(drum(14), mn @ T(y=0.59, z=0.062) @ S(0.021, 0.609, 0.021), bronzed)
    for y, r in [(0.089, 0.173), (0.207, 0.161), (0.31, 0.091), (0.758, 0.078), (0.929, 0.193)]:
        s.add(drum(23, 0.087), mn @ T(y=y) @ S(r, 0.052, r), bronzed)
    s.add(wheel(0.934, 48), ms @ T(y=1.59, z=-0.009) @ X(pi / 2.0) @ S(0.376, 0.187, 0.417), lead)
    s.add(rim(0.026, 48, 7), ms @ T(y=1.59, z=0.081) @ X(pi / 2.0) @ S(0.361, 0.37, 0.391), bronzed)
    for n, r, a, z in [
        (96, 7.538, 0.083, 0.438),
        (72, 6.862, 0.041, 0.262),
        (48, 4.369, 0.053, 0.432),
        (24, 2.244, 0.059, 0.219),
    ]:
        ms = v([Z(tau * j / n) @ T(0.0, r, z) @ S(a) for j in range(n)])
        s.add(ball(12, 7), ms, bronzed)
    gilding(s)
    s.under(parent)


def sepia(s):
    """Raised choir floor, full run of stalls, kneelers and sanctuary."""
    # The stone paving ramps upwards in narrow, continuous curved steps.
    for j in range(5):
        h = 0.151 * (j + 1)
        s.box((0, h * 0.5, 4.213), (14.6 - j * 0.411, h, 8.448 - j * 0.723), raised, b=0.007)
        s.box(
            (0, h - 0.024, 8.436 - j * 0.3615), (14.471 - j * 0.411, 0.019, 0.016), bronzed, b=0.0
        )
    carrara = mat("decfb9", 0.054, 0.45, 0.0, 0.376, 6)
    porphyry = mat("2b2826", 0.091, 0.39, 0.0, 0.319, 6)
    # A thin, polished stone inlay in the central walk. No overlap with the steps.
    zs = np.arange(9.011, 61.1, 1.08)
    for i in range(-1, 2):
        ps = series(np.c_[zs * 0 + i * 1.08, zs * 0.0 + 0.003, zs], 1.0)
        s.add(
            cube(0.003, 1),
            ps @ S(1.073, 0.014, 1.073),
            [porphyry if (i + j) % 2 == 0 else carrara for j in range(len(zs))],
        )
        s.add(
            cube(0.004, 1),
            ps @ T(y=0.007) @ Y(0.25 * pi) @ S(0.456, 0.009, 0.456),
            [porphyry if (i + j) % 2 != 0 else carrara for j in range(len(zs))],
        )
    for sign in (-1, 1):
        for x, w, skin in [
            (1.638, 0.036, bronzed),
            (1.796, 0.259, porphyry),
            (1.762, 0.033, bronzed),
            (1.993, 0.114, carrara),
        ]:
            s.box(
                (x * sign, 0.011 if skin == bronzed else 0.0, 34.804), (w, 0.018, 52.694), skin, 0.0
            )
    benches = v(
        [
            T(sign * 4.01, 0.0, z)
            for sign in (-1, 1)
            for z in np.arange(10.941, 58.0, 1.02)
            if abs((z % 9.18) - 0.2) > 0.93
        ]
    )
    # Oak boards, red kneeling rail, recessed oak panels and iron fixings.
    for y, z, w, h, d, r, finish in [
        (0.436, 0.0, 3.588, 0.092, 0.441, 0.0, nut),
        (0.479, 0.002, 3.553, 0.029, 0.383, 0.0, oak),
        (0.675, 0.223, 3.617, 0.537, 0.063, 0.151, oak),
        (0.961, 0.26, 3.611, 0.071, 0.11, 0.0, nut),
        (0.982, 0.254, 3.63, 0.02, 0.116, 0.0, bronzed),
        (0.27, 0.428, 3.545, 0.112, 0.129, 0.0, oak),
        (0.293, 0.486, 3.51, 0.091, 0.163, -0.17, mat("6b2021", 0.04, 0.81)),
        (0.91, 0.361, 3.561, 0.044, 0.181, -0.21, oak),
        (0.988, 0.245, 3.65, 0.029, 0.081, 0.0, nut),
    ]:
        s.add(cube(0.033, 1), benches @ T(0, y, z) @ X(r) @ S(w, h, d), finish)
    legs = v([(benches @ T(x=x)) for x in (-1.768, 0.0, 1.768)]).reshape(-1, 4, 4)
    for z in (-0.18, 0.182):
        s.add(drum(10, 0.02), legs @ T(0, 0.229, z) @ S(0.049, 0.458, 0.049), nut)
    s.add(cube(0.011, 1), legs @ T(0, 0.038, 0) @ S(0.127, 0.072, 0.59), oak)
    for sign in (-1, 1):
        m = benches @ T(x=1.804 * sign)
        s.add(cube(0.023, 1), m @ T(0.0, 0.391, 0.015) @ S(0.088, 0.731, 0.491), oak)
        s.add(
            lancet(0.097, 1.26, 1.1, 9),
            m @ T(0.0, 0.622, 0.002) @ Y(pi / 2.0) @ S(0.252, 0.167, 0.234),
            nut,
        )
        s.add(
            solid(pointed(1.0, 1.1, 1.261, 9), 0.139),
            m @ T(0.0, 0.622, 0.002) @ Y(pi / 2.0) @ S(0.232, 0.165, 0.266),
            oak,
        )
        s.add(wheel(0.723, 16), m @ T(0.0, 0.797, 0.0) @ Z(pi / 2) @ S(0.097, 0.107, 0.097), nut)
        s.add(finial(), m @ T(y=1.009) @ S(0.429, 0.15, 0.429), nut)
        s.add(ball(10, 6), m @ T(y=1.105) @ S(0.043), bronzed)
        s.add(
            lathe(
                [
                    (0.0, 0.0),
                    (0.086, 0.0),
                    (0.056, 0.116),
                    (0.032, 0.39),
                    (0.069, 0.409),
                    (0.067, 0.443),
                    (0.0, 0.443),
                ],
                12,
            ),
            m @ T(0.0, 0.572, -0.188),
            nut,
        )
    slats = v(
        [T(0.559 * j, 0.647, 0.261) @ X(0.148) @ S(0.053, 0.533, 0.024) for j in range(-3, 4)]
    )
    s.add(cube(0.016, 1), (benches[:, None] @ slats).reshape(-1, 4, 4), nut)
    for i in (-1.0, 1.0):
        s.box((0.0, 1.28, 5.25 + 0.291 * i), (3.134, 1.02, 0.087), porphyry)
        s.box((0.0, 1.28, 5.25 + 0.361 * i), (2.846, 0.682, 0.061), carrara)
        for x in np.arange(-1.5, 1.6, 0.5):
            s.cyl((x, 1.267, 5.25 + 0.411 * i), 0.063, 0.911, bronzed, n=10)
    s.add(cube(0.016, 1), T(0.0, 0.779, 5.25) @ S(3.47, 0.15, 0.941), carrara)
    s.box((0.0, 1.822, 5.25), (3.581, 0.139, 1.067), carrara, 0.027)
    cloth = mat("771023", 0.018, 0.711, 0.0, 0.184)
    s.box((0.0, 1.901, 5.266), (0.772, 0.037, 1.111), cloth)
    s.box((0.0, 1.53, 5.809), (0.772, 0.735, 0.021), cloth, 0.005)
    for x in (-0.325, 0.325):
        s.box((x, 1.53, 5.826), (0.035, 0.715, 0.019), bronzed)
    s.add(cube(0.027), T(0.0, 3.571, 2.573) @ S(0.121, 4.926, 0.117), bronzed)
    s.add(cube(0.027), T(0.0, 4.931, 2.573) @ S(2.164, 0.129, 0.117), bronzed)
    s.add(
        lathe([(0.817, 0.0), (0.616, 0.261), (0.519, 0.537), (0.247, 0.757), (0.119, 0.856)], 12),
        T(0.0, 0.736, 2.573),
        bronzed,
    )
    votive = v(
        [
            T(sign * (1.231 + 0.403 * j), 1.959 - 0.111 * j, 4.193)
            for sign in (-1, 1)
            for j in range(9)
        ]
    )
    s.add(
        lathe(
            [
                (0.23, -0.241),
                (0.121, -0.141),
                (0.059, 0.16),
                (0.049, 1.0),
                (0.181, 1.304),
                (0.207, 1.352),
            ],
            14,
        ),
        votive,
        gilt,
    )
    candlelight(s, votive @ T(y=1.349), 1.27)


def candlelight(s, ms, size=1.0):
    h = 0.279 * size
    s.add(drum(11, 0.033), ms @ T(y=h * 0.5) @ S(0.034 * size, h, 0.034 * size), wax)
    fire = lathe(
        [(0.0, 0.0), (0.82, 0.084), (0.93, 0.257), (0.817, 0.52), (0.46, 0.79), (0.03, 1.0)],
        10,
        smoothness=True,
    )
    s.add(fire, ms @ T(y=h) @ S(0.019 * size, 0.081 * size, 0.019 * size), spark)


def pier_lights(s):
    # A triple chain carries two concentric crowns and crystal drops on each tier.
    ms = v([T(sign * 4.993, 7.618, 3.2 + j * 7.8) for j in range(7) for sign in (-1, 1)])
    s.add(drum(9, 0.0), ms @ T(y=9.977) @ S(0.021, 19.94, 0.021), darkgold)
    core = lathe(
        [
            (0.0, -1.23),
            (0.123, -0.949),
            (0.296, -0.736),
            (0.27, -0.564),
            (0.126, -0.47),
            (0.074, 0.41),
            (0.161, 0.473),
            (0.212, 0.714),
            (0.087, 0.977),
            (0.081, 2.93),
            (0.27, 3.127),
            (0.094, 3.344),
            (0.0, 3.481),
        ],
        18,
        9,
        0.16,
    )
    s.add(core, ms, darkgold)
    for y, r, t in [
        (-0.72, 0.304, 0.036),
        (-0.547, 0.291, 0.051),
        (0.5, 0.223, 0.061),
        (3.18, 0.271, 0.063),
    ]:
        s.add(rim(t / r, 20, 7), ms @ T(y=y) @ S(r), bronzed)
    for k in range(4):
        rot = ms @ Y(k * pi / 2.0)
        s.add(drum(7, 0.0), rot @ bar((0.957, 0.011, 0.0), (0.124, 3.14, 0.0), 0.014), darkgold)
        s.add(drum(7, 0.0), rot @ bar((0.957, 0.011, 0.0), (0.0, -0.366, 0.0), 0.056), bronzed)
        s.add(drum(7, 0.0), rot @ bar((0.54, 1.246, 0.0), (0.0, 0.746, 0.0), 0.039), bronzed)
    for n, r, z in [(16, 0.964, 0.0), (12, 0.534, 1.204)]:
        s.add(wheel(1.0 - 0.068 / r, 92), ms @ T(y=z) @ S(r, 0.157, r), darkgold)
        for y in (-0.071, 0.071):
            s.add(rim(0.032 / r, 72, 7), ms @ T(y=z + y) @ S(r), bronzed)
        m1 = (ms[:, None] @ v([Y(tau * k / n) @ T(r, z, 0.0) for k in range(n)])).reshape(-1, 4, 4)
        s.add(
            lathe(
                [
                    (0.081, -0.017),
                    (0.11, 0.082),
                    (0.068, 0.116),
                    (0.073, 0.271),
                    (0.123, 0.308),
                    (0.116, 0.339),
                ],
                12,
            ),
            m1,
            bronzed,
        )
        candlelight(s, m1 @ T(y=0.318), 1.083)
        s.add(drum(6, 0.0), m1 @ T(y=-0.215) @ S(0.009, 0.293, 0.009), bronzed)
        s.add(ball(7, 4), m1 @ T(y=-0.373) @ S(0.044, 0.109, 0.044), warmcream)
        s.add(ball(7, 4), m1 @ T(x=0.047) @ S(0.043), warmcream)


def organ(s):
    # West-end organ in carved walnut cases, on two elliptical balconies.
    parents = v([T(sign * 6.799, 0.0, 2.732) @ Y(-sign * 0.42) for sign in (-1, 1)])
    s.add(cube(0.032, 1), parents @ T(0.0, 5.418, -0.171) @ S(3.681, 10.82, 1.14), oak)
    for y, w, d, h, col in [
        (1.161, 4.111, 1.698, 0.187, nut),
        (3.678, 4.831, 2.011, 0.461, ebon),
        (3.861, 4.916, 2.06, 0.144, nut),
        (3.984, 4.872, 2.014, 0.055, gilt),
        (4.182, 4.621, 1.976, 0.219, oak),
        (5.209, 4.722, 2.023, 0.136, nut),
        (5.303, 4.793, 2.006, 0.052, bronzed),
        (5.49, 4.692, 2.003, 0.171, oak),
    ]:
        s.add(cube(0.026, 1), parents @ T(y=y) @ S(w, h, d), col)
    # Carved Gothic balcony.
    frame = (parents[:, None] @ v([T(j * 0.382, 4.207, 1.021) for j in range(-5, 6)])).reshape(
        -1, 4, 4
    )
    s.add(lancet(0.124, 1.4, 2.61), frame @ S(0.189, 0.237, 0.481), nut)
    quatrefoil(s, frame @ T(y=0.61) @ S(0.149), 0.52, gilt)
    # Pipes turn toward the nave. Each has a tapered foot, an upper lip and a dark cut-up.
    for x, w, count, height in [
        (-1.641, 0.53, 5, 6.18),
        (-0.817, 0.342, 6, 4.66),
        (0.0, 0.515, 5, 8.26),
        (0.817, 0.342, 6, 4.66),
        (1.641, 0.53, 5, 6.18),
    ]:
        ms = parents @ T(x, 5.534, 0.813 if count == 5 else 0.477)
        skin = bronzed if count == 5 else silver
        d = w / (count * 0.997)
        for j in range(count):
            u = (j - (count - 1) * 0.5) * 2.0 / count
            h = height * (1.0 - abs(u) * 0.21)
            m = ms @ T(w * u, 0, 0.17 * (1.0 - u * u)) @ S(0.939 * d, 1.0, 0.939 * d)
            s.add(
                lathe(
                    [
                        (0.123, 0.0),
                        (1.0, 0.412),
                        (1.0, 0.881),
                        (0.817, 0.919),
                        (0.947, 0.97),
                        (1.0, 1.116),
                        (1.0, h),
                        (0.919, h),
                        (0.919, h - 0.041),
                        (0.0, h - 0.041),
                    ],
                    18,
                ),
                m,
                skin,
            )
            s.add(cube(0.0), m @ T(0.0, 0.967, 0.919) @ S(0.793, 0.093, 0.027), ebon)
            for y in (0.378, 0.831, 1.112, h - 0.078):
                s.add(drum(17, 0.06), m @ T(y=y) @ S(1.043, 0.056, 1.043), gilt)
        for sign in (-1, 1):
            m = ms @ T(sign * w, 0.0, 0.1)
            s.add(drum(15, 0.0), m @ T(y=height * 0.5) @ S(0.068, height, 0.068), nut)
            s.add(finial(), m @ T(y=height) @ S(0.98, 1.031, 0.98), gilt)
        s.add(lancet(0.071, 1.773, 2.871), ms @ T(z=0.281) @ S(w, height * 0.259, 1.012), nut)
        s.add(finial(), ms @ T(y=height * 1.19) @ S(2.1, 1.281, 2.1), bronzed)
    # A carved triforium and blind arcades give the long walls depth.
    zz = np.arange(3.9, 69.0, 7.8)
    for sign in (-1, 1):
        m = series(np.c_[sign * 11.427 + zz * 0.0, 0.0 * zz, zz]) @ Y(-sign * pi / 2)
        for x in (-2.09, 0.0, 2.09):
            q = m @ T(x, 0.086, 0.051) @ S(0.871, 1.793, 0.946)
            s.add(point_glass(), q, ebon)
            s.add(lancet(0.137), q @ T(z=0.16), darkstone)
            s.add(lancet(0.026), q @ T(z=0.229) @ S(1.067, 1.082, 1.0), raised)
            s.add(lancet(0.076), q @ T(z=0.244) @ S(0.807, 0.953, 0.874), darkgold)
            quatrefoil(s, q @ T(y=3.12, z=0.281) @ S(0.47), 0.17, bronzed)
            s.add(finial(), q @ T(y=4.414, z=0.27) @ S(1.092, 0.47, 0.79), raised)
        # Double traceried rail.
        m1 = (m[:, None] @ v([T(0.446 * x, 11.917, 1.368) for x in range(-8, 9)])).reshape(-1, 4, 4)
        s.add(lancet(0.136, 0.89, 2.89, 8), m1 @ S(0.22, 0.241, 0.88), darkstone)
        s.add(drum(8, 0.0), m1 @ T(y=0.321) @ S(0.036, 0.652, 0.036), bronzed)
        s.add(cube(0.019, 1), m @ T(0.0, 12.826, 1.437) @ S(7.823, 0.127, 0.238), raised)
        s.add(cube(0.019, 1), m @ T(0.0, 12.922, 1.437) @ S(7.823, 0.057, 0.238), gilt)
    for g in (sepia, pier_lights):
        g(s)
