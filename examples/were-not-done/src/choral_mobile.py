"""One small light in the upper stand. All construction dimensions in metres."""

from form import *
from scipy.interpolate import CubicSpline
from seam_cut import Dress, Cloth, threadway, binding, f, bell, roll, welt, grid, pair, loft

METAL = mat("4a5968", 0.85, 0.233, 0.0, 0.013, 351)
SILVER = mat("bfc7d4", 0.913, 0.179, 0.0, 0.009, 351)
RUBBER = mat("131821", 0.14, 0.591, 0.0, 0.039, 351)
RIM = mat("1e2936", 0.731, 0.341, 0.0, 0.031, 351)
OBSIDIAN = mat("071320", 0.53, 0.129, 0.0, 0.0, 350)
OPTICS = mat("101a33", 0.683, 0.139, 0.0, 0.0, 350, 1.0)
BULB = mat("e5f3ff", 0.011, 0.227, 0.0, 0.0, 352)
WELT = mat("181d27", 0.09, 0.591, 0.0, 0.05, 353, 1.0)
NUBUCK = mat("29303c", 0.037, 0.734, 0.0, 0.033, 353)
GRIP = mat("1a1f2c", 0.151, 0.449, 0.0, 0.041, 353, 2.0)
STITCH = mat("455461", 0.073, 0.717, 0.0, 0.031, 353, 3.0)
CUFF = mat("303750", 0.011, 0.711, 0.0, 0.017, 353, 4.0)
BEAD = mat("917247", 0.047, 0.541, 0.0, 0.019, 353, 3.0)
LAYERS = mat("25395a", 0.017, 0.647, 0.0, 0.047, 353, 5.0)


def bevel(w, h, r, profile, res=25):
    """Constant physical corner radius, even on a very thin plate."""
    t = np.linspace(0.0, 0.5 * pi, res)[None] + np.arange(4)[:, None] * pi * 0.5
    b = v([[1.0, 1.0], [-1.0, 1.0], [-1.0, -1.0], [1.0, -1.0]])[:, None, :] * v(
        [w / 2 - r, h / 2 - r]
    )
    q = v(np.stack([np.cos(t), np.sin(t)], axis=-1))
    rings = []
    for z, o in profile:
        rim = (b + q * (r - o)).reshape(-1, 2)
        rings.append(np.c_[rim, np.full(len(rim), z)])
    rings = v(rings)
    sleeve = Shape(rings, gridcols(len(rings[0]), len(rings), True))
    pieces = [sleeve]
    for k, j in ((-1, 0), (1, -1)):
        edge = rings[j]
        p = np.vstack([edge, v([[0.0, 0.0, edge[0, 2]]])])
        ii = np.arange(len(edge))
        tri = np.c_[ii, np.roll(ii, -k), np.full(len(ii), len(edge))]
        pieces.append(Shape(p, tri, np.broadcast_to(v([0.0, 0.0, k]), p.shape)))
    return join(*pieces)


def housing(s):
    # Split metal rail, a rubber expansion joint, and the rear glass.
    profile = [
        (-0.00441, 0.0017),
        (-0.00421, 0.0012),
        (-0.0038, 0.00061),
        (-0.0031, 0.00014),
        (-0.0027, 0.0),
        (0.0027, 0.0),
        (0.0031, 0.00014),
        (0.0038, 0.00061),
        (0.00421, 0.0012),
        (0.00441, 0.0017),
    ]
    s.add(bevel(0.074, 0.154, 0.0117, profile), I, METAL)
    s.add(bevel(0.0717, 0.1517, 0.0105, [(0.00408, 0.0), (0.00447, 0.00041)]), I, RUBBER)
    s.add(
        bevel(0.0707, 0.1507, 0.0101, [(0.004397, 0.0), (0.004543, 0.00013), (0.004613, 0.00041)]),
        I,
        OBSIDIAN,
    )
    # Opaque display on the other side. There is no graphic or interface.
    s.add(bevel(0.0717, 0.1517, 0.0105, [(-0.00451, 0.00051), (-0.00411, 0.0)]), I, RIM)
    for k in (-1, 1):
        for y in (-0.05937, 0.05937):
            s.box((k * 0.03691, y, 0.0), (0.000213, 0.00097, 0.0057), RUBBER)
    for k, y, h in ((1, 0.029, 0.015), (-1, 0.036, 0.009), (-1, 0.024, 0.009)):
        s.add(
            bevel(0.00331, h, 0.00141, [(0.0, 0.0), (0.00053, 0.00007), (0.00071, 0.00023)], 9),
            T(0.036941 * k, y, 0.0) @ Y(k * pi / 2.0),
            SILVER,
        )
    for k in (-1, 1):
        for j in range(5):
            s.cyl((k * (0.00971 + 0.00243 * j), -0.07697, 0.0), 0.000651, 0.00021, RUBBER, n=12)
    s.add(
        bevel(0.009, 0.00267, 0.001211, [(0.0, 0.0), (0.00041, 0.000297)], 9),
        T(y=-0.07677) @ X(pi / 2),
        RUBBER,
    )
    # Two objectives in a recessed oblong carrier. Their separate milled
    # retainers have concentric annuli and an internal aperture.
    mount = T(-0.0197, 0.049, 0.00459)
    s.add(
        bevel(0.0227, 0.04571, 0.0107, [(0.0, 0.0), (0.00073, 0.00017), (0.001181, 0.00067)]),
        mount,
        RIM,
    )
    s.add(bevel(0.0215, 0.04451, 0.0101, [(0.00103, 0.0), (0.00121, 0.00033)]), mount, OBSIDIAN)
    for j in (-1, 1):
        q = mount @ T(0.0, j * 0.01091, 0.00121) @ X(pi / 2)
        s.add(
            lathe(
                [
                    (0.0, -0.00015),
                    (0.009, -0.00015),
                    (0.00929, 0.000157),
                    (0.009214, 0.000619),
                    (0.008831, 0.001031),
                    (0.00713, 0.001031),
                    (0.00679, 0.000693),
                    (0.0, 0.00047),
                ],
                80,
            ),
            q,
            SILVER,
        )
        s.add(wheel(0.819, 81), q @ T(y=0.00109) @ S(0.008791, 0.000241, 0.008791), RIM)
        s.add(drum(73, 0.01), q @ T(y=0.00092) @ S(0.007111, 0.000411, 0.007111), RUBBER)
        for k, r in enumerate((0.00713, 0.00667, 0.00593, 0.00511, 0.00471)):
            s.add(
                rim(0.014, 87, 6), q @ T(y=0.001133 + k * 0.000037) @ S(r), RIM if k % 2 else METAL
            )
        s.add(drum(67, 0.01), q @ T(y=0.001257) @ S(0.004617, 0.000227, 0.004617), RUBBER)
        s.add(ball(61, 27), q @ T(y=0.001413) @ S(0.004717, 0.000517, 0.004717), OPTICS)
        for k in range(24):
            s.add(
                cube(0.0),
                q
                @ Y(k * tau / 24.0)
                @ T(0.0, 0.000459, 0.009239)
                @ S(0.000246, 0.000441, 0.000163),
                METAL,
            )
    q = T(0.000971, 0.05131, 0.00449) @ X(pi / 2.0)
    s.add(drum(51, 0.039), q @ T(y=0.000191) @ S(0.00383, 0.000661, 0.00383), SILVER)
    s.add(drum(51, 0.027), q @ T(y=0.000493) @ S(0.003337, 0.00013, 0.003337), RIM)
    s.add(ball(56, 24), q @ T(y=0.000479) @ S(0.002971, 0.000331, 0.002971), BULB)
    for k in range(1, 7):
        a = k * tau / 6.0
        s.add(
            ball(17, 8),
            q @ T(0.00183 * cos(a), 0.000733, 0.00183 * sin(a)) @ S(0.00079, 0.00011, 0.00079),
            BULB,
        )
    s.add(drum(27, 0.029), q @ T(0.0, 0.000241, 0.008417) @ S(0.000811, 0.000371, 0.000811), RUBBER)


def tendon(dress, control, radius, phase, thumb=False):
    """Padded finger with a flattened tip, gussets and separate lockstitches.
    A transported cross section keeps the seams parallel around both joints.
    """
    control = v(control) * 0.001
    u = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(control, axis=0), axis=-1))]
    total = u[-1]
    u = u / total
    t = np.linspace(0.0, 1.0, 93)
    p = CubicSpline(u, control, bc_type="natural")(t)
    a = unit(np.gradient(p, axis=0))
    n = v([0.0, 1.0, 0.0])
    side = []
    for d in a:
        n = unit(n - d * np.dot(n, d))
        side.append(n)
    side = v(side)
    up = np.cross(a, side)
    theta = np.linspace(-pi, pi, 57)[None, :]
    j = t[:, None]
    signal = theta + 0.067 * np.sin(14.117 * j + phase) + 0.081 * np.sin(6.411 * j + phase)
    unit_radius = radius * 0.001
    xx = np.cos(signal)
    yy = np.sin(signal)
    # Rounded tip and distinct compression folds either side of the PIP.
    finish = np.clip((j - 0.869) / 0.131, 0.0, 1.0)
    taper = np.sqrt(1.0 - finish**2)
    bulk = 1.0 - 0.077 * j + 0.141 * bell((j - 0.381) / 0.089) + 0.044 * bell((j - 0.811) / 0.103)
    bulk = (
        bulk
        + 0.088 * roll((j - 0.437 + 0.033 * xx) / 0.036)
        + 0.063 * roll((j - 0.723 - 0.037 * yy) / 0.034)
    )
    bulk += 0.017 * np.sin(41.0 * j + 3.0 * theta + phase) + 0.013 * np.sin(
        67.0 * j - 2.117 * theta
    )
    seam = np.minimum(abs(theta - 0.841), abs(theta + 1.141))
    bulk += 0.081 * welt(seam / 0.171)
    radius = unit_radius * taper * bulk
    shift = (
        side[:, None, :] * (xx * radius * 1.011)[..., None]
        + up[:, None, :] * (yy * radius * 0.927)[..., None]
    )
    body = p[:, None, :] + shift
    # Broad contact with the rear glass. Changes in cloth thickness are
    # absorbed by the underside, leaving the dorsal contour intact.
    if not thumb:
        mask = f(0.023, 0.011, body[:, :, 0]) * f(0.317, 0.571, j)
        body[:, :, 2] = body[:, :, 2] * (1.0 - mask) + np.maximum(0.004627, body[:, :, 2]) * mask
    uv = pair(theta * unit_radius + (phase * 0.03), j * total)
    pressure = 0.831 + 0.151 * np.cos(2.0 * theta) * np.sin(pi * j)
    occlusion = np.clip((0.19 + 0.81 * f(0.017, 0.441, j)) * pressure, 0.271, 1.0)
    piece = Cloth(body, uv, occlusion)
    # The collapsed tip shares one outward normal along the last axis.
    piece.mesh.data[-body.shape[1] :, 3:6] = a[-1]
    dress.add(NUBUCK, piece.mesh)
    for theta0 in (0.841, -1.141):
        ix = np.argmin(abs(theta[0] - theta0))
        route = piece.p[5:-8, ix]
        normal = piece.n[5:-8, ix]
        dress.add(WELT, binding(route, 0.000354))
        dress.add(
            STITCH,
            threadway(route + normal * 0.000236, 0.000173, normal, 0.000193, 0.002811, 0.679),
        )


def gauntlet(dress):
    # A tapered palm behind the phone. The thenar and thumb cup the
    # opposite side. Index through pinky follow independent bent paths.
    fingers = (
        (
            10.13,
            [
                (35.0, -0.1, -24.0),
                (49.0, 13.0, -14.0),
                (49.0, 16.0, 1.0),
                (42.0, 19.0, 12.0),
                (25.0, 21.3, 16.0),
                (11.0, 22.4, 15.3),
                (-1.3, 24.7, 14.4),
            ],
        ),
        (
            10.77,
            [
                (38.0, -17.0, -23.0),
                (51.0, -8.0, -13.0),
                (51.5, -5.0, 1.0),
                (43.0, -3.0, 12.4),
                (23.0, -1.0, 15.9),
                (5.0, 1.1, 15.2),
                (-6.9, 1.1, 14.2),
            ],
        ),
        (
            9.67,
            [
                (36.0, -35.0, -23.0),
                (48.0, -28.0, -16.0),
                (49.7, -26.0, 1.0),
                (42.0, -24.0, 12.0),
                (25.0, -22.0, 15.3),
                (14.0, -21.0, 14.7),
                (1.0, -21.1, 13.7),
            ],
        ),
        (
            8.21,
            [
                (32.0, -47.0, -23.0),
                (45.0, -44.0, -12.0),
                (47.0, -43.0, 1.0),
                (42.0, -43.0, 11.3),
                (32.0, -42.0, 14.1),
                (26.0, -41.9, 13.3),
                (17.0, -40.1, 12.7),
            ],
        ),
        (
            11.137,
            [
                (11.0, -56.0, -24.0),
                (-11.0, -44.0, -21.0),
                (-22.0, -28.0, -18.0),
                (-37.0, -18.0, -11.0),
                (-45.0, -7.0, -4.0),
                (-46.0, 3.0, 1.0),
                (-45.0, 13.0, 3.0),
            ],
        ),
    )
    for i, (r, p) in enumerate(fingers):
        tendon(dress, p, r, 1.427 * i, i == 4)
    profile = loft(
        [
            (-0.146, 0.035, -0.033, 0.036, 0.027),
            (-0.107, 0.031, -0.032, 0.037, 0.026),
            (-0.082, 0.021, -0.031, 0.039, 0.028),
            (-0.061, 0.014, -0.029, 0.041, 0.027),
            (-0.039, 0.009, -0.026, 0.047, 0.024),
            (-0.011, 0.013, -0.024, 0.043, 0.0211),
            (0.011, 0.017, -0.021, 0.034, 0.0177),
            (0.024, 0.017, -0.017, 0.011, 0.0081),
        ],
        79,
    )
    y, x, z, rx, rz = (q[:, None] for q in profile.T)
    t = np.linspace(0.0, tau, 71)[None, :]
    wrinkles = 0.059 * roll((y + 0.077 + 0.009 * np.sin(t + 0.3)) / 0.0057) + 0.035 * np.sin(
        223.0 * y + 4.0 * t
    )
    p = grid(x + rx * np.cos(t) * (1.0 + wrinkles), y, z - rz * np.sin(t) * (1.0 + wrinkles))
    piece = Cloth(p, pair(t * 0.03, y), 0.817)
    dress.add(NUBUCK, piece.mesh)
    for i in (0, 15, 53):
        route = piece.p[23:71, i]
        normal = piece.n[23:71, i]
        dress.add(WELT, binding(route, 0.00097))
        dress.add(STITCH, threadway(route + normal * 0.00073, 0.000313, normal, 0.000371, 0.00323))
    # Ribbed cuffs and heavier coat folds. Give the sleeve a natural arm
    # angle, away from the straight axis of the phone.
    t = np.linspace(0.0, tau, 231)[None, :]
    y = np.linspace(-0.193, -0.084, 93)[:, None]
    rib = 0.000797 * np.cos(t * 53.0 + 4.21 * y)
    edge = 0.001137 * roll((y + 0.087) / 0.00137) + 0.000583 * roll((y + 0.091) / 0.00117)
    offset = np.sin(113.31 * y - 6.0 * t) * 0.001331
    ox = 0.025 + 0.221 * (-0.08 - y)
    p = grid(
        ox + (0.047 + rib + edge + offset) * np.cos(t),
        y + 0.004 * np.cos(t),
        -0.031 - (0.037 + rib + edge + offset) * np.sin(t),
    )
    cuff = Cloth(p, pair(t * 0.043, y), 0.943)
    dress.add(CUFF, cuff.mesh)
    for i in (-4, -17, -21):
        dress.add(BEAD if i == -21 else WELT, binding(cuff.p[i], 0.001017))
    t = np.linspace(0.0, tau, 101)[None, :]
    h = np.linspace(0.0, 1.0, 127)[:, None]
    c = -0.131 - 0.421 * h
    volume = f(0.0, 0.081, h) * 0.023 + 0.047 + f(0.091, 0.231, h) * 0.009
    fold = 0.011 * roll((h - 0.133 - 0.033 * np.sin(t)) / 0.024) + 0.009 * roll(
        (h - 0.317 + 0.061 * np.sin(t)) / 0.033
    )
    fold += 0.006 * np.sin(t * 7.0 - h * 17.0) + 0.003 * np.sin(t * 11.0 + h * 31.0)
    fold *= f(0.0, 0.093, h)
    width = volume + fold
    p = grid(
        0.037 + 0.133 * h + width * np.cos(t),
        c + 0.0071 * np.cos(t),
        -0.03 - 0.053 * h - width * 0.941 * np.sin(t),
    )
    coat = Cloth(p, pair(t * 0.061, c), 0.941)
    dress.add(LAYERS, coat.mesh)
    for i in (0, 3, 7, 28):
        dress.add(WELT, binding(coat.p[i], 0.001231))
    for ix in (3, 55, 91):
        dress.add(WELT, binding(coat.p[:, ix], 0.00117))
        dress.add(
            STITCH, threadway(coat.p[:, ix + 1], 0.00037, coat.n[:, ix + 1], 0.00041, 0.004771)
        )


@lru_cache(None)
def winter():
    gl = Dress()
    gauntlet(gl)
    return gl.finish()


# The palm is raised in block H, lower tier. A single transform carries the
# phone, every finger seam and the reference point used by the lens.
SEAT = T(12.369, 6.871, 54.266) @ Y(pi)
TORCH = v([0.000971, 0.05131, 0.005359])
GLINT = v([0.01194, 0.05617, 0.004613])


def poise(t):
    x = t - 120.975
    u = smooth(0.03, 1.237, x)
    rise = 0.157 * u - 0.031 * sin(4.171 * x) * u
    pitch = 0.041 + 0.113 * sin(2.17 * x)
    turn = -0.183 + 0.061 * sin(3.1 * x) - 0.109 * u
    lean = 0.091 + 0.037 * cos(4.317 * x) + 0.091 * u
    return SEAT @ T(0.059 * sin(2.41 * x), rise, 0.061 * u) @ X(pitch) @ Y(turn) @ Z(lean)


def raised(s):
    previous = s.parent
    s.under(s.group(lambda c: poise(c.t), previous))
    housing(s)
    for paint, piece in winter():
        s.add(piece, I, paint)
    s.under(previous)


def macro(c):
    k = int(c.tall)
    x = c.t - 120.975
    u = sat(x / 1.411)
    q = 0.29 * u + 0.71 * u**1.713
    hand = poise(c.t)
    sight = mix(GLINT, v([0.011, -0.049, 0.011]), q)
    gaze = unit(v([0.161 - 0.397 * u, 0.107 - 0.297 * u, 1.0]))
    distance = (0.117 + 0.011 * k) + (0.617 + 0.119 * k) * q
    delta = distance * gaze
    target = (hand @ T(sight))[:3, 3]
    eye = (hand @ T(sight + delta))[:3, 3]
    c.camera(
        eye,
        target,
        29.3 + 6.17 * u,
        -3.47 + 6.97 * u,
        aperture=0.004731 + 0.00917 * q,
        focus=distance + 0.00063,
        near=0.013,
        far=491.0,
    )
    # Keep isolated point lights as soft discs at portrait and UHD heights.
    # An excessively large circle of confusion clips the colour channels
    # independently when the half-resolution splats are accumulated.
    c.aperture = min(c.aperture, 0.03946 * np.tan(0.5 * rad * c.fov) * c.focus)
    c.type = 350.0
    c.key = (0.017, 0.041, 0.093)
    c.sun = (0.7, 0.177, 0.63)
    c.sky = (0.00027, 0.00053, 0.00231)
    c.horizon = (0.0013, 0.0033, 0.0111)
    c.sunSize = 0.0
    c.fog = (0.0013, 0.0033, 0.0089)
    c.density = 0.00147
    c.cloud = 0.117
    c.stars = 0.0
    c.ambient = 0.061
    c.env = 0.109
    c.exposure = 0.493
    c.rays = 0.0
    c.bloom = 0.731
    c.contrast = 1.073
    c.shadow = (*target, 0.351)
    initial = poise((round(120.98 * FPS) + 0.5) / FPS)
    light = initial[:3, :3] @ unit(v([-0.1563, -0.1035, 1.0]))
    c.aux[1, :3] = light
    c.aux[3, :3] = (hand @ T(0.0, 0.0, 0.004613))[:3, 3]
    c.aux[4, :3] = hand[:3, 2]
    c.aux[2, :3] = (hand @ T(TORCH))[:3, 3]

    def source(i, p, rgb, radius=0.031):
        pos = (SEAT @ T(0.0, target[1] - SEAT[1, 3], 0.0) @ T(p))[:3, 3]
        c.lamp(i, pos, rgb, radius, 0.0)

    source(0, (0.347, 0.227, -0.227), (0.427, 0.813, 1.411), 0.051)
    source(1, (-0.177, 0.131, -0.413), (0.791, 0.427, 0.167), 0.041)
    source(2, (0.171, 0.317, 0.113), (0.071, 0.109, 0.177), 0.051)
    source(3, (-0.177, 0.113, 0.057), (0.071, 0.097, 0.171), 0.041)
    c.shade(0, 0.039, target, 0.211)
    c.shade(1, 0.031, target, 0.211)


def first_voice(s):
    """The owner is visible as we pull back beyond the arm's length."""
    from abbey_vigil import torso, helmet_hair, armrest

    base = T(12.369, 4.582, 54.266) @ Y(-0.097) @ S(1.071)
    collar = mat("203651", 0.011, 0.741, 0.0, 0.059, 353, 4.0)
    steel = mat("354771", 0.031, 0.561, 0.0, 0.097, 353, 5.0)
    skin = mat("bc8062", 0.031, 0.653, 0.0, 0.119, 354)
    palette = dict(
        coat=LAYERS, hat=collar, scarf=steel, skin=skin, jeans=GRIP, hair=WELT, edge=STITCH
    )

    def add(role, shape, m=I, arm=0.0):
        s.add(shape, base @ m, palette[role])

    torso(add, 2, 3)
    helmet_hair(add, 2, T(0.0, 1.642, -0.033) @ Y(-0.177) @ X(0.141), 3)
    armrest(add, 2, 3, 1, 0)
    # The upper arm joins directly to the forearm carried by the handset
    # rig, even during the last small turn of the wrist.
    shoulder = (base @ T(-0.181, 1.431, 0.0))[:3, 3]
    sleeve = lathe(
        [
            (0.0, -0.731),
            (0.743, -0.691),
            (0.973, -0.573),
            (1.113, -0.439),
            (1.117, -0.191),
            (0.971, 0.073),
            (1.013, 0.191),
            (0.91, 0.391),
            (0.741, 0.637),
            (0.471, 0.671),
            (0.0, 0.691),
        ],
        21,
    )

    def elbow(c):
        q = poise(c.t) @ T(0.17, -0.552, -0.083)
        return bar(shoulder, q[:3, 3], 0.093)

    s.add(sleeve, elbow, LAYERS)
