"""A ring of glass offices under a squall. The louvres turn on nine linked axles.
All units are metres, each bay has its own local frame and relay time.
"""

from form import *
from seal import star
from instrument import panhead, brass, sheen, stainless, alloy, gunmetal, ironblack
from embers import spray

radius = 62.67
bays = 136
storeys = 15
increment = 3.72
width = 2.0 * radius * tan(pi / bays)
aw = width * 0.50
floor0 = 7.49
level = floor0 + 6 * increment
panelDepth = 64.193
column = mat("203043", 0.613, 0.333, 0.0, 0.261, 290)
fin = mat("5b6d81", 0.749, 0.276, 0.0, 0.231, 290)
chrome = mat("9ea8b1", 0.719, 0.237, 0.0, 0.174, 290)
rubber = mat("080d16", 0.1, 0.667, 0.0, 0.395)
bracket = mat("27313d", 0.487, 0.317, 0.0, 0.219, 290)
porcelain = mat("aca391", 0.358, 0.542, 0.0, 0.318)
bronzed = mat("cab79b", 0.837, 0.309, 0.0, 0.197, 290)
rib = mat("294050", 0.711, 0.314, 0.0, 0.218, 290)
alert = mat("dfb391", 0.272, 0.291, 0.0, 0.077, 291)
office = mat("948372", 0.039, 0.589, 0.1, 0.132, 292)
slat = mat("314758", 0.699, 0.257, 0.0, 0.149, 293)
gloss = mat("102539", 0.627, 0.264, 0.04, 0.214, 294)
azure = mat("143f93", 0.417, 0.209, 0.143, 0.093, 295)
stars = mat("ffc44d", 0.786, 0.288, 0.376, 0.088, 295)
gutter = mat("171f27", 0.587, 0.453, 0.0, 0.167, 290)
tile = mat("373738", 0.334, 0.385, 0.0, 0.254, 296)
nightlight = lit("feb776", 4.72)
cool = lit("aacbf3", 3.24)


def span(ix, y=0.0, r=radius):
    return Y(ix * tau / bays) @ T(0.0, y, r)


def printed(s):
    """Sunken blue enamel, hung from the expansion joint on two rails."""
    c = v((0.0, level, panelDepth))
    root = s.group(T(c))
    s.under(root)
    for k in (-1, 1):
        m = T(k * 1.436)
        s.add(cube(0.061), m @ T(z=-0.555) @ S(0.118, 4.633, 0.131), column)
        s.add(cube(0.041), m @ T(x=-k * 0.049, z=-0.49) @ S(0.024, 4.583, 0.024), chrome)
        for j in (-1, 1):
            n = m @ T(y=2.241 * j, z=-0.629)
            s.add(cube(0.063), n @ S(0.321, 0.269, 0.318), bracket)
            s.add(cube(0.031), n @ T(z=0.16) @ S(0.316, 0.252, 0.019), fin)
            panhead(
                s,
                [
                    n @ T(dx, dy, -0.0) @ T(z=0.178) @ Z(j * 0.881) @ S(0.031)
                    for dx in (-0.104, 0.104)
                    for dy in (-0.071, 0.071)
                ],
                stainless,
            )
            s.add(
                drum(28, 0.023),
                m @ T(y=1.818 * j, z=-0.33) @ X(pi / 2) @ S(0.109, 0.487, 0.109),
                fin,
            )
    # The square has the same 3.28:1 edge-to-star-orbit ratio as the chip lid.
    for z, b, d, col in [
        (-0.242, 4.289, 0.117, bracket),
        (-0.176, 4.303, 0.071, chrome),
        (-0.122, 4.271, 0.103, column),
        (-0.067, 4.154, 0.047, bronzed),
        (-0.039, 4.096, 0.059, azure),
    ]:
        s.box((0.0, 0.0, z), (b, b, d), col, 0.046)
    for k in (-1, 1):
        s.box((k * 1.991, 0.0, -0.013), (0.017, 3.988, 0.016), bronzed, 0.03)
        s.box((0.0, k * 1.991, -0.013), (3.988, 0.017, 0.016), bronzed, 0.03)
    studs = [T(i, j, -0.005) for i in (-1.88, 1.88) for j in (-1.88, 1.88)]
    s.add(rim(0.134, 40, 9), v(studs) @ X(pi / 2) @ S(0.053), gunmetal)
    panhead(s, v(studs) @ Z(0.663) @ S(0.043), stainless)
    pl = v([T(1.47 * sin(tau * i / 12), 1.47 * cos(tau * i / 12), 0.0) for i in range(12)])
    s.add(star(), pl @ T(z=-0.006) @ S(0.303, 0.303, 0.087), brass)
    s.add(star(), pl @ T(z=0.007) @ S(0.269, 0.269, 0.145), stars)
    s.under(0)


def index(close):
    xs = np.arange(-10, 26) if close else np.arange(-bays // 2, bays // 2)
    ys = np.arange(1, 13) if close else np.arange(storeys)
    xx, yy = np.meshgrid(xs, ys)
    x, y = xx.ravel(), yy.ravel()
    n = len(x)
    a = x * tau / bays
    centers = floor0 + y * increment
    ms = series(np.c_[radius * np.sin(a), centers, radius * np.cos(a)], 1.0, a)
    # A house relay by row overtakes the individual bay closures on level seven.
    at = 99.466 + y * 0.115 + 0.00093 * np.abs(x)
    phase = np.where((y == 6) & (x >= -2) & (x < 18), 98.138 + 0.1195 * x, at)
    extras = v(
        np.c_[phase, np.mod(np.sin(1419.781 * x + 2398.117 * y + 0.04) * 783.123, 1.0), y, x]
    )
    return ms, extras


def anodized(s, ms, ex, close):
    # Sealed mullions stand forward of two separated panes. Rubber interrupted by pressure caps.
    detail = cube(0.052, 1) if close else cube(0)
    for sign in (-1, 1):
        m = ms @ T(x=sign * (aw - 0.045))
        s.add(cube(0), m @ T(z=0.027) @ S(0.088, increment, 0.97), column)
        s.add(detail, m @ T(z=0.626) @ S(0.087, increment, 0.313), bracket)
        s.add(detail, m @ T(z=0.775) @ S(0.079, increment - 0.019, 0.046), fin)
        if close:
            s.add(cube(0), m @ T(x=-sign * 0.05, z=0.746) @ S(0.036, increment, 0.024), rubber)
            s.add(detail, m @ T(x=sign * 0.036, z=0.793) @ S(0.013, increment, 0.032), chrome)
            bolts = []
            for h in (-1.633, -0.578, 0.578, 1.633):
                bolts.append(m @ T(y=h, z=0.805))
            panhead(s, np.concatenate(bolts) @ S(0.009), stainless)
    for hspan, z, h, d, pig in [
        (-1.761, 0.12, 0.246, 1.14, column),
        (1.733, 0.123, 0.241, 1.089, rib),
        (-1.73, 0.67, 0.149, 0.174, fin),
        (1.726, 0.683, 0.201, 0.172, column),
        (-1.874, 0.724, 0.139, 0.362, bracket),
        (-1.64, 0.745, 0.045, 0.112, gutter),
        (1.619, 0.732, 0.066, 0.136, gutter),
    ]:
        s.add(detail, ms @ T(y=hspan, z=z) @ S(width + 0.014, h, d), pig)
    if close:
        for i in (-1, 1):
            s.add(cube(0), ms @ T(y=i * 1.593, z=0.743) @ S(width - 0.129, 0.023, 0.062), rubber)
            s.add(detail, ms @ T(y=i * 1.791, z=0.744) @ S(width - 0.047, 0.019, 0.082), chrome)
        s.add(detail, ms @ T(y=-1.873, z=0.886) @ S(width - 0.006, 0.07, 0.092), fin)
        s.add(detail, ms @ T(y=-1.917, z=0.924) @ S(width - 0.026, 0.023, 0.021), chrome)
        s.add(cube(0), ms @ T(y=1.671, z=0.766) @ S(width - 0.413, 0.049, 0.035), rubber)
        for dx in (-1.12, -0.725, -0.427, 0.427, 0.725, 1.12):
            s.add(cube(0), ms @ T(x=dx, y=1.671, z=0.786) @ S(0.155, 0.011, 0.014), fin)
    s.add(detail, ms @ T(y=-1.738, z=0.738) @ S(width - 0.174, 0.099, 0.111), gutter)
    s.add(detail, ms @ T(y=-1.738, z=0.802) @ S(width - 0.347, 0.039, 0.037), alert, extra=ex)
    s.add(detail, ms @ T(y=1.776, z=0.782) @ S(width - 0.176, 0.018, 0.024), chrome)


@lru_cache(None)
def aerofoil(detail):
    # Curved rolled aluminium. The leading lip nests in the recess in the blade above it.
    if detail:
        prof = [
            (-0.182, 0.001),
            (-0.159, 0.006),
            (-0.153, 0.014),
            (-0.131, 0.019),
            (-0.08, 0.021),
            (-0.043, 0.022),
            (0.067, 0.018),
            (0.148, 0.01),
            (0.158, 0.006),
            (0.164, -0.002),
            (0.178, -0.003),
            (0.176, -0.009),
            (0.146, -0.015),
            (0.064, -0.018),
            (-0.043, -0.021),
            (-0.077, -0.021),
            (-0.163, -0.009),
            (-0.182, -0.006),
        ]
        return solid(prof, width - 0.33).place(Y(pi / 2) @ Z(pi / 2))
    return cube(0).place(S(width - 0.285, 0.351, 0.042))


def shutters(s, ms, ex, close):
    # All nine blades have physical journals. Rotate about the longitudinal X axis.
    for j in range(9):
        h = (j - 4) * 0.355
        m = ms @ T(y=h, z=0.469)
        ext = ex.copy()
        ext[:, 3] = j
        s.add(aerofoil(close), m, slat, extra=ext)
        if close:
            for k in (-1, 1):
                ax = m @ T(k * (aw - 0.149)) @ Z(-k * pi * 0.5)
                s.add(drum(12, 0.0), ax @ S(0.029, 0.149, 0.029), brass)
                s.add(drum(14), ax @ S(0.058, 0.034, 0.058), chrome)
    for sign in (-1, 1):
        m = ms @ T(x=sign * (aw - 0.133), z=0.469)
        s.add(cube(0), m @ S(0.038, 3.237, 0.419), gutter)
        if close:
            s.add(cube(0.046, 1), m @ T(z=0.068) @ S(0.057, 3.172, 0.163), fin)
            s.add(cube(0.076, 1), m @ T(y=-1.37, z=0.03) @ S(0.078, 0.391, 0.226), column)
            s.add(
                cube(0.077, 1), m @ T(y=-1.386, z=0.162) @ S(0.032, 0.067, 0.028), alert, extra=ex
            )


# Interior highlights are baked into the luminaire and wall pigments. All light relays
# receive their timing, tint and storey number from the exact same instance as the blinds.
def inside(rgb, em=0.17, kind=0, power=1.0):
    return mat(rgb, 0.083, 0.46, em, 0.061, 292, kind, power)


floorTile = inside("444956", 0.08, 1, 0.367)
ceiling = inside("bfc8d1", 0.16, 2, 1.041)
lighting = inside("f4f3e7", 1.0, 3, 8.7)
office0 = inside("828179", 0.087, 1, 0.81)
band = inside("434b54", 0.067, 1, 0.64)
led = inside("8cd9e5", 0.57, 3, 2.13)


def rooms(s, ms, ex, close):
    ceilingBox = cube(0.051, 1) if close else cube(0)
    s.add(cube(0), ms @ T(z=-5.84) @ S(width, 3.68, 0.22), office0, extra=ex)
    s.add(cube(0), ms @ T(y=1.428, z=-2.71) @ S(width, 0.324, 6.17), ceiling, extra=ex)
    s.add(cube(0), ms @ T(y=-1.744, z=-2.683) @ S(width, 0.427, 6.26), floorTile, extra=ex)
    s.add(cube(0), ms @ T(y=0.154, z=-5.649) @ S(width, 0.743, 0.018), band, extra=ex)
    s.add(cube(0), ms @ T(x=0.0, z=-0.129) @ S(0.054, 3.592, 0.264), column)
    # A fire wall every three bays, ceiling fixtures at different depths.
    keep = ex[:, 3].astype(int) % 3 == 0
    s.add(cube(0), ms[keep] @ T(x=1.31, z=-2.94) @ S(0.129, 3.474, 5.63), office0, extra=ex[keep])
    for h in (-1.377, -4.21):
        s.add(ceilingBox, ms @ T(y=1.203, z=h) @ S(1.937, 0.137, 0.417), column)
        s.add(ceilingBox, ms @ T(y=1.13, z=h) @ S(1.821, 0.029, 0.319), lighting, extra=ex)
    for x in (-1.123, 0.421):
        s.add(cube(0), ms @ T(x=x, y=-0.103, z=-5.563) @ S(0.042, 2.78, 0.044), column)
    if not close:
        return
    near = ex[:, 2].astype(int)
    prime = ((near >= 4) & (near <= 8)) & (ex[:, 3] > -7) & (ex[:, 3] < 22)
    m, e = ms[prime], ex[prime]
    s.add(
        cube(0.06, 1),
        m @ T(y=-1.017, z=-2.15) @ S(2.611, 0.092, 0.811),
        inside("bda68c", 0.127, 1, 0.74),
        extra=e,
    )
    s.add(cube(0.03, 1), m @ T(y=-1.294, z=-2.325) @ S(2.466, 0.549, 0.088), band, extra=e)
    for h in (-0.5, -1.34, -2.16, -2.98, -3.9, -4.7):
        s.add(cube(0), m @ T(y=1.264, z=h) @ S(width, 0.018, 0.015), column)
    for dx in (-1.021, -0.233, 0.62):
        s.add(cube(0), m @ T(x=dx, y=1.261, z=-2.72) @ S(0.015, 0.023, 6.161), column)
    # Filing shelves, books and blinds break up the warm light behind the foreground slats.
    lib = m[::2]
    le = e[::2]
    s.add(cube(0), lib @ T(x=-0.31, y=-0.411, z=-4.89) @ S(1.647, 2.36, 0.41), band, extra=le)
    rng = np.random.default_rng(11639)
    for j in range(6):
        s.add(
            cube(0),
            lib @ T(x=-0.318, y=-1.513 + 0.443 * j, z=-4.813) @ S(1.716, 0.045, 0.619),
            inside("baaa91"),
            extra=le,
        )
        for i in range(18):
            col = inside(
                ["a28159", "47484a", "b9b8ad", "74473d", "4a5d6e"][int(rng.integers(5))],
                0.48,
                1,
                0.887,
            )
            h = rng.uniform(0.276, 0.382)
            layer = lib @ T(x=-1.047 + 0.0857 * i, y=-1.489 + 0.443 * j + 0.5 * h, z=-4.582)
            s.add(cube(0), layer @ S(0.079, h, 0.178), col, extra=le)
            s.add(cube(0), layer @ T(y=0.066, z=0.092) @ S(0.052, 0.031, 0.011), ceiling, extra=le)
    seats = m @ T(x=-0.474, y=-1.541, z=-2.911)
    s.add(cube(0.199, 2), seats @ T(y=0.5) @ S(0.55, 0.186, 0.52), band, extra=e)
    s.add(
        cube(0.253, 2),
        seats @ T(y=0.894, z=-0.193) @ X(-0.093) @ S(0.51, 0.717, 0.148),
        band,
        extra=e,
    )
    s.add(drum(10), seats @ T(y=0.23) @ S(0.051, 0.419, 0.051), chrome)
    screens = m @ T(x=-0.487, y=-0.61, z=-2.19) @ Y(0.314)
    s.add(cube(0.057, 2), screens @ S(0.814, 0.491, 0.064), column)
    s.add(cube(0.041, 2), screens @ T(z=0.032) @ S(0.772, 0.443, 0.008), led, extra=e)
    s.add(cube(0), screens @ T(y=-0.304) @ S(0.053, 0.133, 0.097), chrome)
    s.add(cube(0.16), screens @ T(y=-0.359) @ S(0.228, 0.016, 0.205), column)
    for i in range(6):
        s.add(
            cube(0),
            screens
            @ T(x=-0.124, y=0.166 - 0.059 * i, z=0.039)
            @ S(0.277 + 0.201 * sin(2.9 * i), 0.024, 0.009),
            office0,
            extra=e,
        )
    s.add(
        cube(0),
        m @ T(x=0.533, y=-0.787, z=-2.123) @ S(0.445, 0.377, 0.411),
        inside("dac3ab", 0.33, 1, 0.876),
        extra=e,
    )
    for j in range(7):
        s.add(
            cube(0),
            m @ T(x=0.541, y=-0.912 + j * 0.045, z=-1.91) @ S(0.443, 0.021, 0.029),
            office0,
            extra=e,
        )


def birdseye_court(close, small=False):
    s = Scene(small)
    ms, ex = index(close)
    rooms(s, ms, ex, close)
    shutters(s, ms, ex, close)
    anodized(s, ms, ex, close)
    printed(s)
    if close:
        spray(
            s,
            5404,
            pos=(11.0, 36.0, 67.3),
            spread=(30.0, 6.96, 9.87),
            vel=(-1.91, -8.5, -0.88),
            variation=(0.537, 1.04, 0.126),
            r=0.0029,
            life=1.757,
            mode=2,
            color=(0.611, 1.089, 1.527),
            seed=4471,
        )
    return s
