"""Distant industry at the edge of the wet savanna.

The envelope, outlets and silhouette are made in metres. Only regularly
spaced, sub-pixel corrugation, roof joins and glazing use material detail.
"""

from form import (
    I,
    S,
    T,
    X,
    Y,
    Z,
    ball,
    bar,
    cos,
    cube,
    drum,
    lathe,
    lit,
    mat,
    np,
    pi,
    series,
    sin,
    solid,
    tau,
    v,
)
from typefoundry import incise

THERMAL = mat("cad2d4", 0.43, 0.44)
PORCELAIN = mat("e4e6df", 0.16, 0.411)
PIPE = mat("b1b5b6", 0.81, 0.393)
ALLOY = mat("667684", 0.66, 0.362)
INK = mat("142433", 0.3, 0.52)
SHADOW = mat("343c40", 0.14, 0.91)
SAPPHIRE = mat("13427c", 0.27, 0.421)
BLUE = mat("205e92", 0.38, 0.47)
OCHRE = mat("e79a24", 0.23, 0.52)
SCARLET = mat("cb3b22", 0.31, 0.514)
GLASS = mat("38546a", 0.51, 0.19, wear=0.02, kind=509)
DECK = mat("bdc7cd", 0.56, 0.418, wear=0.081, kind=508)
TAN = mat("bba482", 0.086, 0.81)
LAMP = lit("ffc37e", 3.3)
BEACON = lit("ff4811", 5.2)
FLUOR = lit("efeadd", 1.597)


class Yard:
    """Static instances relative to one assembly or vehicle, sharing indices."""

    def __init__(self, s, x, y, z, yaw=0.0):
        self.s = s
        self.base = T(x, y, z) @ Y(yaw)

    def mesh(self, mesh, pos, surf):
        self.s.add(mesh, self.base @ pos, surf)

    def box(self, x, y, z, w, h, d, surf, rot=I):
        self.mesh(cube(0), T(x, y, z) @ rot @ S(w, h, d), surf)

    def row(self, pos, size, surf, rot=I):
        self.mesh(cube(0), series(pos) @ rot @ S(size), surf)

    def rod(self, a, b, w, surf):
        self.mesh(cube(0), bar(a, b, w), surf)

    def shaft(self, x, y, z, r, h, surf, rot=I, n=10):
        self.mesh(drum(n, 0), T(x, y, z) @ rot @ S(r, h, r), surf)

    def word(self, text, x, y, z, w, surf, rot=I):
        shape = self.base @ T(x, y, z) @ rot
        center = shape[:3, 3].copy()
        shape[:3, 3] = 0.0
        incise(
            self.s,
            text,
            center,
            w,
            0.087,
            surf,
            spacing=0.107,
            rot=shape,
            name="BarlowCondensed-Bold",
        )


def blower(yard, x, y, z):
    body = yard.box
    shaft = yard.shaft
    body(x, y + 0.12, z, 3.98, 0.21, 2.83, INK)
    body(x, y + 0.69, z, 3.79, 1.27, 2.55, THERMAL)
    body(x, y + 1.249, z, 3.89, 0.12, 2.63, ALLOY)
    for dx in (-0.81, 0.81):
        shaft(x + dx, y + 1.33, z, 0.77, 0.31, THERMAL)
        shaft(x + dx, y + 1.49, z, 0.64, 0.04, INK)
        shaft(x + dx, y + 1.53, z, 0.184, 0.11, PIPE, n=6)
        body(x + dx, y + 1.524, z, 0.093, 0.074, 1.22, PIPE, Y(0.71))
        body(x + dx, y + 1.524, z, 0.093, 0.074, 1.22, PIPE, Y(-0.71))


def aperture(yard, w, d, h, large):
    # Recessed access, roll-up door, guide rails and loading zones.
    body = yard.box
    count = 1 if large else max(1, int(w / 18.0))
    pitch = w / (count + 0.27)
    height = 0.779 * h if large else min(7.8, 0.64 * h)
    width = min(w * 0.518, 34.8) if large else min(8.7, pitch * 0.68)
    z = d * 0.5
    for i in range(count):
        x = pitch * (i - 0.5 * count + 0.5)
        body(x, height * 0.5, z + 0.091, width + 0.94, height + 0.263, 0.32, INK)
        body(x, height * 0.5, z + 0.264, width, height - 0.18, 0.23, ALLOY)
        for side in (-1, 1):
            t = x + side * (width * 0.5 + 0.413)
            body(t, height * 0.512, z + 0.41, 0.648, height * 1.024, 0.82, SAPPHIRE)
            body(t, height * 0.451, z + 0.867, 0.392, height * 0.902, 0.099, OCHRE)
            body(t, height * 0.5 + 0.834, z + 0.54, 0.83, 0.37, 0.721, INK)
            body(t, 1.17, z + 1.73, 0.311, 2.34, 0.318, OCHRE)
            body(t, 1.48, z + 1.73, 0.343, 0.76, 0.35, INK)
            body(t, 0.044, z + 7.13, 0.296, 0.071, 11.44, TAN)
            if large:
                body(t + side * 2.0, 1.62, z + 0.083, 1.69, 3.241, 0.321, INK)
                body(t + side * 2.0, 1.532, z + 0.262, 1.444, 3.036, 0.227, BLUE)
                body(t + side * 2.0, 2.278, z + 0.401, 1.16, 0.892, 0.114, GLASS)
                body(t + side * 2.0, 3.623, z + 0.447, 2.046, 0.428, 0.898, PIPE)
                body(t + side * 2.0, 3.544, z + 0.917, 1.74, 0.146, 0.234, LAMP)
        rows = max(3, int(height / 0.87))
        slits = [(x, (j + 0.51) * height / rows, z + 0.413) for j in range(rows)]
        yard.row(slits, (width, 0.133, 0.107), PIPE)
        body(x, 2.42, z + 0.475, width, 0.91, 0.153, INK)
        body(x, 2.42, z + 0.566, width - 0.24, 0.651, 0.152, GLASS)
        ribs = max(3, int(width / 3.3))
        yard.row(
            [(x + width * ((j + 0.5) / ribs - 0.5), height * 0.5, z + 0.669) for j in range(ribs)],
            (0.132, height, 0.177),
            PIPE,
        )
        body(x, height + 0.313, z + 0.491, width + 1.78, 0.74, 1.21, BLUE)
        body(x, height + 0.177, z + 1.016, width + 0.9, 0.121, 0.34, FLUOR)


def hangar(s, x, z, w, d, h, large=False, number=None, yaw=0.0):
    yard = Yard(s, x, 0.043, z, yaw)
    body = yard.box
    slope = 0.063 if h > 21 else 0.083
    rise = w * 0.5 * slope
    a, b = w * 0.5, d * 0.5
    shell = mat("ccd5d9" if large else "b2bec6", 0.22, 0.517, wear=0.115, kind=507, p1=h)
    loop = [(-a, 0.0), (a, 0.0), (a, h), (0, h + rise), (-a, h)]
    yard.mesh(solid(loop, d), I, shell)
    # Rain screen with a continuous blue service band and roof-level lights.
    body(0.0, 0.236, 0.0, w + 0.677, 0.494, d + 0.718, ALLOY)
    body(0.0, 1.612, 0.0, w + 0.251, 2.724, d + 0.231, BLUE)
    body(0.0, h * 0.868, 0.0, w + 0.361, h * 0.071, d + 0.353, SAPPHIRE)
    body(0.0, h * 0.918, 0.0, w + 0.38, h * 0.015, d + 0.39, BLUE)
    spacing = int(d / 6.7)
    for side in (-1, 1):
        angle = -side * np.arctan(slope)
        roof = lambda dx: h + rise - abs(dx) * slope + 0.249
        plumb = Z(angle)
        body(side * a * 0.5, roof(a * 0.5), 0.0, a * 1.018 + 0.747, 0.386, d + 1.126, DECK, plumb)
        body(side * (a + 0.59), h + 0.06, 0.0, 0.298, 0.851, d + 1.39, ALLOY)
        body(side * (a + 0.768), h + 0.131, 0.0, 0.219, 0.263, d + 1.44, THERMAL)
        body(side * (a + 0.121), h * 0.689, 0.0, 0.226, h * 0.046, d - 0.27, GLASS)
        body(side * (a + 0.164), h * 0.653, 0.0, 0.47, 0.226, d - 0.23, PIPE)
        spine = [
            (side * (a + 0.204), h * 0.5, k) for k in np.linspace(-b + 0.4, b - 0.4, spacing + 1)
        ]
        yard.row(spine, (0.47, h, 0.39), THERMAL)
        # Entire roof glazed strips are actually raised above flashing.
        for fraction in (0.28, 0.713) if large else (0.407,):
            rx = side * a * fraction
            height = roof(rx)
            glazingWidth = min(3.0, w * 0.087)
            body(rx, height + 0.32, 0.0, glazingWidth + 0.527, 0.483, d * 0.851, ALLOY, plumb)
            body(rx, height + 0.55, 0.0, glazingWidth, 0.23, d * 0.84, GLASS, plumb)
            n = max(3, int(d / 5.1))
            beams = [(rx, height + 0.712, t) for t in np.linspace(-b * 0.838, b * 0.838, n)]
            yard.row(beams, (glazingWidth + 0.07, 0.11, 0.182), THERMAL, plumb)
        for end in (-1, 1):
            body(
                side * a * 0.5,
                roof(a * 0.5),
                end * (b + 0.569),
                a * 1.016 + 0.524,
                0.66,
                0.23,
                THERMAL,
                plumb,
            )
            body(side * a, h * 0.5, end * (b - 0.011), 0.82, h, 0.91, BLUE)
            body(side * (a - 0.214), h + 0.926, end * (b - 0.093), 0.261, 1.39, 0.283, PIPE)
            body(side * (a - 0.214), h + 1.653, end * (b - 0.093), 0.397, 0.297, 0.359, BEACON)
            for k in np.arange(3.0, a * 0.46, 6.41):
                body(side * (a - k), h * 0.503, end * (b + 0.164), 0.329, h, 0.443, THERMAL)
        if large:
            t = side * (a + 0.59)
            for end in (-1, 1):
                # Surge arrestors and their diagonal stays.
                az = end * (b - 2.133)
                yard.shaft(t, h + 2.617, az, 0.112, 6.781, ALLOY, n=6)
                yard.rod((t, h + 3.99, az), (t, h, az - end * 3.1), 0.072, THERMAL)
                yard.rod((t, h + 3.99, az), (t - side * 3.2, h + 0.477, az), 0.072, THERMAL)
    body(0.0, h + rise + 0.318, 0.0, 0.881, 0.492, d + 1.323, THERMAL)
    for k in range(2 if large else 1):
        bx = a * 0.781
        blower(yard, bx, roof(bx) + 0.213, (-0.61 + 0.27 * k) * b)
        blower(yard, -bx, roof(bx) + 0.213, (0.14 + 0.27 * k) * b)
    aperture(yard, w, d, h, large)
    if large:
        # The access door and the blue fascia both face a working apron.
        az = 10.0
        body(a + 0.65, h * 0.73, az, 0.74, 10.5, 50.0, SAPPHIRE)
        body(a + 1.048, h * 0.73 - 5.3, az, 0.26, 0.293, 50.362, THERMAL)
        yard.word("EUROPE", a + 1.136, h * 0.73, az - 5.8, 31.0, PORCELAIN, Y(pi * 0.5))
        from seal import star

        for j in range(12):
            phi = j * tau / 12.0
            yard.mesh(
                star(),
                T(a + 1.126, h * 0.73 + 3.41 * cos(phi), az + 17.73 + 3.41 * sin(phi))
                @ Y(pi * 0.5)
                @ S(0.752),
                OCHRE,
            )
        yard.word(number, a * 0.747, h * 0.671, b + 0.59, 6.771, SAPPHIRE)
        body(-a * 0.73, h * 0.725, b + 0.587, 5.483, 0.743, 0.308, OCHRE)
        body(-a * 0.73, h * 0.696, b + 0.587, 5.483, 0.32, 0.308, SAPPHIRE)
        body(-a * 0.73, h * 0.675, b + 0.587, 5.483, 0.32, 0.308, SAPPHIRE)


def administration(s):
    yard = Yard(s, -257.0, 0.041, 197.0)
    body = yard.box
    body(0.0, 5.8, 0.0, 77.0, 11.6, 34.0, THERMAL)
    for storey in range(3):
        y = storey * 3.87
        body(0.0, y + 1.95, 0.0, 77.27, 2.417, 34.316, GLASS)
        body(0.0, y + 0.524, 0.0, 78.073, 0.728, 35.0, PORCELAIN)
        body(0.0, y + 0.21, 0.0, 77.567, 0.19, 34.717, SAPPHIRE)
        body(0.0, y + 3.394, 0.0, 77.97, 0.412, 34.861, ALLOY)
    for side in (-1, 1):
        yard.row(
            [(dx, 5.741, side * 17.357) for dx in np.arange(-37.0, 38.0, 3.7)],
            (0.137, 11.491, 0.374),
            PIPE,
        )
        yard.row(
            [(side * 38.617, 5.741, dz) for dz in np.arange(-15.0, 16.0, 3.75)],
            (0.412, 11.491, 0.12),
            PIPE,
        )
        body(0.0, 12.146, side * 17.0, 78.302, 0.827, 0.681, THERMAL)
        body(side * 38.833, 12.146, 0.0, 0.684, 0.827, 34.0, THERMAL)
    body(0.0, 11.624, 0.0, 79.04, 0.706, 35.9, DECK)
    body(-15.0, 6.214, 17.713, 12.0, 12.487, 3.164, SAPPHIRE)
    body(-15.0, 2.912, 21.226, 16.321, 0.437, 8.084, THERMAL)
    body(-15.0, 2.689, 24.997, 12.152, 0.18, 0.485, FLUOR)
    body(-15.0, 1.837, 19.351, 9.81, 3.677, 0.25, GLASS)
    for dx in (-20.0, -10.0):
        body(dx, 1.37, 24.36, 0.282, 2.74, 0.282, PIPE)
    body(22.0, 13.377, 5.0, 14.0, 3.122, 12.0, ALLOY)
    for j in range(6):
        blower(yard, -31.0 + j * 7.82, 11.98, -7.0)
    # Access bridge above the plant's personnel lane.
    body(-44.0, 5.214, 6.372, 13.4, 1.83, 3.784, GLASS)
    body(-44.0, 4.276, 6.372, 13.64, 0.315, 4.087, SAPPHIRE)
    body(-44.0, 6.301, 6.372, 13.64, 0.372, 4.224, PORCELAIN)
    hangar(s, -326.0, 207.0, 36.0, 46.0, 8.37)


def met_mast(s, x, z, height):
    """Tapered weather and countdown mast on an isolated square footing."""
    yard = Yard(s, x, 0.041, z)
    yard.box(0.0, 0.217, 0.0, 6.1, 0.531, 6.1, SHADOW)
    t = np.arange(3) * tau / 3.0 + 0.741
    ends = np.stack([np.cos(t), np.zeros_like(t), np.sin(t)], axis=-1)
    steps = int(height / 3.1)

    def ring(u):
        return ends * (1.67 - 1.11 * u) + v([0.0, height * u, 0.0])

    for j in range(steps):
        p, q = ring(j / steps), ring((j + 1) / steps)
        color = SCARLET if (steps - j - 1) // 2 % 2 == 0 else PORCELAIN
        for a, b, w in [
            (p, q, 0.239),
            (p, np.roll(q, 1, axis=0), 0.116),
            (q, np.roll(q, 1, axis=0), 0.149),
        ]:
            yard.mesh(cube(0), bar(a, b, w), color)
    yard.shaft(0.0, height + 1.65, 0.0, 0.137, 4.36, PIPE, n=6)
    yard.shaft(0.0, height + 3.99, 0.0, 0.238, 0.53, BEACON, n=8)
    for j in range(3):
        y = height * (0.841 - j * 0.116)
        sign = (-1) ** j
        yard.box(0.81 * sign, y, 0.0, 3.45, 0.21, 0.23, ALLOY)
        yard.shaft(2.36 * sign, y + 0.371, 0.0, 0.239, 0.933, THERMAL, n=7)
        yard.box(2.36 * sign, y + 0.263, 0.0, 1.02, 0.16, 0.149, SCARLET)


def tracking(s, x, z, height):
    # The radome's exposed lower service walk sits over outriggers.
    yard = Yard(s, x, 0.041, z)
    skirt = height - 4.1
    yard.shaft(0.0, 0.36, 0.0, 6.13, 0.731, ALLOY, n=14)
    yard.shaft(0.0, skirt * 0.5, 0.0, 1.681, skirt, THERMAL, n=12)
    yard.shaft(0.0, skirt + 0.52, 0.0, 4.037, 1.181, GLASS, n=20)
    yard.shaft(0.0, skirt - 0.08, 0.0, 4.833, 0.486, SAPPHIRE, n=20)
    yard.shaft(0.0, skirt + 1.214, 0.0, 4.34, 0.353, PIPE, n=20)
    yard.mesh(ball(20, 12), T(0.0, height + 1.111, 0.0) @ S(5.78), PORCELAIN)
    for j in range(8):
        t = tau * j / 8.0
        a, b = cos(t), sin(t)
        yard.rod((4.94 * a, 0.52, 4.94 * b), (3.86 * a, skirt, 3.86 * b), 0.581, THERMAL)
        yard.rod(
            (4.31 * a, 0.36, 4.31 * b),
            (3.31 * cos(t + 0.785), skirt, 3.31 * sin(t + 0.785)),
            0.211,
            PIPE,
        )
    yard.shaft(0.0, height + 6.926, 0.0, 0.237, 0.38, BEACON, n=8)


def plant(s):
    hangar(s, 230.0, -132.0, 44.0, 59.0, 15.0)
    hangar(s, 179.0, -149.0, 27.0, 31.0, 9.0)
    pipe = Yard(s, 178.0, 0.041, -103.0)
    body = pipe.box
    vessel = lathe(
        [
            (0.0, -9.16),
            (0.92, -9.04),
            (1.72, -8.56),
            (1.95, -7.59),
            (1.95, 7.59),
            (1.72, 8.56),
            (0.92, 9.04),
            (0.0, 9.16),
        ],
        14,
        smoothness=True,
    )
    for j in range(4):
        x = -12.0 + 6.8 * j
        for sign in (-1, 1):
            body(x, 0.611, sign * 4.881, 4.153, 1.731, 2.211, ALLOY)
            pipe.shaft(x, 3.122, sign * 4.881, 2.038, 0.333, PIPE, X(pi / 2), 14)
        pipe.mesh(vessel, T(x, 3.122, 0.0) @ X(pi / 2), PORCELAIN)
        pipe.shaft(x, 3.122, 0.0, 1.989, 0.91, SAPPHIRE, X(pi / 2), 14)
        pipe.shaft(x, 3.122, -10.433, 0.198, 3.77, PIPE, X(pi / 2))
        pipe.shaft(x, 4.456, -11.791, 0.217, 3.16, PIPE)
        pipe.shaft(x, 6.11, -11.791, 0.391, 0.23, BLUE)
        pipe.shaft(x, 3.53, -10.554, 0.144, 1.436, PIPE)
        pipe.shaft(x, 4.38, -10.554, 0.452, 0.154, SCARLET)
    # Ducts bridge the two buildings and the tank manifold.
    for j in range(3):
        y = 2.094 + j * 0.78
        pipe.shaft(6.0, y, -13.264, 0.309, 51.041, THERMAL, Z(pi / 2))
        pipe.shaft(13.661, y, -22.0, 0.267, 17.886, PIPE, X(pi / 2))
    for k in range(6):
        body(-17.517 + k * 8.985, 2.011, -13.437, 0.397, 4.511, 1.197, ALLOY)
    for k in range(4):
        x = 261.0
        z = -154.0 + k * 13.657
        yard = Yard(s, x, 0.041, z)
        yard.shaft(0.0, 0.45, 0.0, 5.264, 0.933, ALLOY, n=14)
        yard.shaft(0.0, 5.147, 0.0, 4.877, 9.455, THERMAL, n=16)
        yard.shaft(0.0, 8.367, 0.0, 4.92, 1.21, BLUE, n=16)
        yard.mesh(ball(16, 8), T(0.0, 9.76, 0.0) @ S(4.884, 1.281, 4.884), PORCELAIN)
        yard.shaft(-7.197, 3.177, 0.0, 0.447, 5.467, ALLOY, Z(pi / 2))
        yard.shaft(1.6, 10.976, 0.0, 0.493, 0.78, ALLOY, n=6)
    met_mast(s, 160.0, -181.0, 29.0)


def logistics(s):
    # Ground service equipment remains stowed against the loading bays.
    for cx, cz, count in [
        (-411.0, -119.0, 4),
        (-285.0, -145.0, 2),
        (194.0, 213.0, 4),
        (-81.0, 561.0, 3),
    ]:
        bay = Yard(s, cx, 0.041, cz)
        for j in range(count):
            x = j * 3.94
            skin = [SAPPHIRE, PIPE, THERMAL, SCARLET][j]
            bay.box(x, 0.143, 0.0, 3.293, 0.261, 13.114, INK)
            bay.box(x, 1.642, 0.0, 2.74, 2.77, 12.137, skin)
            bay.box(x, 3.054, 0.0, 2.823, 0.197, 12.376, THERMAL)
            bay.row(
                [(x + k, 1.662, 6.137) for k in (-1.24, -0.62, 0.62, 1.24)],
                (0.091, 2.783, 0.127),
                ALLOY,
            )
            for side in (-1, 1):
                bay.row(
                    [(x + side * 1.377, 1.61, dz) for dz in np.arange(-5.84, 5.853, 0.93)],
                    (0.104, 2.764, 0.145),
                    skin,
                )


def campus(s):
    hangar(s, -347.0, -188.0, 69.0, 100.0, 39.0, True, "04")
    hangar(s, -396.0, -188.0, 24.0, 72.0, 18.0)
    hangar(s, -291.0, -196.0, 33.0, 69.0, 14.0)
    hangar(s, 0.0, 537.0, 88.0, 102.0, 51.0, True, "02", pi)
    hangar(s, -627.0, 104.0, 108.0, 51.0, 14.0)
    hangar(s, 225.0, 183.0, 62.0, 34.0, 11.0)
    administration(s)
    plant(s)
    logistics(s)
    met_mast(s, -414.0, -241.0, 48.0)
    met_mast(s, 72.0, 473.0, 56.0)
    tracking(s, -203.0, 235.0, 20.4)
    tracking(s, -573.0, 148.0, 14.1)
