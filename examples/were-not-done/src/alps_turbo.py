"""Axial high-bypass assembly. Local +Z points into the free stream.
The rotor, the stationary acoustic casing and the test-cell carriage are separate.
"""

from form import *
from scipy.interpolate import PchipInterpolator
from typefoundry import incise
from embers import spray

edge = mat("c5d6e5", 0.93, 0.246, 0.0, 0.035, 141)
rimmed = mat("919995", 0.91, 0.331, 0.0, 0.034, 141, 0.0, 1.0)
phosphor = mat("bfa680", 0.87, 0.271, 0.0, 0.29, 141)
blade = mat("38414d", 0.56, 0.393, 0.0, 0.032, 140)
rotor = mat("121823", 0.43, 0.327, 0.0, 0.042, 142)
smoke = mat("0d1722", 0.33, 0.541, 0.0, 0.23, 143)
liner = mat("36444b", 0.48, 0.418, 0.0, 0.23, 143)
blue_coat = mat("102c52", 0.41, 0.331, 0.0, 0.026, 144)
oxford = mat("061529", 0.39, 0.328, 0.0, 0.12, 144)
dark = mat("1e222b", 0.81, 0.446, 0.0, 0.17)
shadow = mat("090a0d", 0.673, 0.57, 0.0, 0.24)
alloy = mat("6a747a", 0.91, 0.296, 0.0, 0.073)
machined = mat("bcc4c4", 0.94, 0.286, 0.0, 0.079)
rubber = mat("121821", 0.44, 0.534, 0.0, 0.37)
brass = mat("b37945", 0.82, 0.319, 0.0, 0.13)
chip = mat("677070", 0.92, 0.337, 0.0, 0.391)
hazard = mat("e29634", 0.35, 0.373, 0.0, 0.361)
frame = mat("26333c", 0.66, 0.431, 0.0, 0.401)
gray = mat("595f61", 0.74, 0.387, 0.0, 0.33)
conduct = mat("272936", 0.37, 0.463, 0.0, 0.23)


def radial(angles, z, radius, phase=0.0):
    a = angles + phase
    return series(np.c_[radius * np.cos(a), radius * np.sin(a), z + 0.0 * a])


@lru_cache(60)
def ring(n, r, d, z, phi=0.0):
    return v([Z(j * tau / n + phi) @ T(r, 0, z) @ X(pi / 2) @ S(d) for j in range(n)])


@lru_cache(6)
def composite(hero):
    # Pressure and suction surfaces meet at the leading edge. A thin titanium
    # erosion shield follows the same cambered section through the radial twist.
    n = 72 if hero else 23
    t = np.linspace(0.0, 1.0, n)[:, None]
    u = np.linspace(0.0, tau, 72 if hero else 24, endpoint=False)[None, :]
    u = u + 0.000001
    h = 0.5 - 0.5 * np.cos(u)
    r = 0.3195 + 0.9967 * t
    sweep = 0.412 * t - 0.145 * t * t - 0.189 * t**5 + 0.017 * np.sin(t * 5.12)
    chord = 0.437 - 0.19 * t + 0.105 * t * t - 0.125 * t**5
    depth = 0.511 - 0.082 * t + 0.209 * t**5
    # A finite trailing edge and a swept, curved, protected leading edge.
    thick = (
        (0.196 - 0.113 * t)
        * (0.2969 * np.sqrt(h) - 0.126 * h - 0.3516 * h * h + 0.2843 * h**3 - 0.1015 * h**4)
        * np.sign(np.sin(u))
    )
    thick += 0.00186 * np.sin(u)
    slope = chord * r
    f = np.hypot(slope, depth)
    arc = sweep + chord * (h - 0.43) + (0.118 - 0.04 * t) * np.sin(pi * h) + thick * depth / (r * f)
    z = -0.463 + 0.143 * np.cos(t * 2.087 - 1.11) - 0.254 * t**4 - depth * h
    z += 0.032 * np.sin(pi * h) * t + thick * slope / f
    co = np.stack(np.broadcast_arrays(h, t), axis=2)
    nn = np.stack([np.cos(arc), np.sin(arc), np.zeros_like(arc)], axis=-1)
    sh = surface(r * np.cos(arc), r * np.sin(arc), z, uv=co, closed=True)
    return sh


@lru_cache(10)
def collar(hero):
    points = [
        [1.581, -0.331],
        [1.581, -0.204],
        [1.559, -0.038],
        [1.529, 0.039],
        [1.476, 0.094],
        [1.439, 0.096],
        [1.387, 0.068],
        [1.349, 0.007],
        [1.331, -0.072],
        [1.328, -0.16],
        [1.328, -0.277],
    ]
    a = PchipInterpolator(np.arange(len(points)), points)(
        np.linspace(0.0, len(points) - 1, 62 if hero else 28)
    )
    return lathe(a, 192 if hero else 94, smoothness=True)


@lru_cache(6)
def cone(hero):
    t = np.linspace(0.0, 1.0, 67 if hero else 24)
    r = 0.3261 * np.cos(0.5 * pi * t)
    z0 = -0.566 + 0.576 * np.sin(t * pi * 0.5) ** 1.53
    return lathe(np.stack([r, z0], axis=1), 147 if hero else 78, smoothness=True)


@lru_cache(6)
def nacelle(hero):
    rows = np.array(
        [
            [1.419, -4.422],
            [1.459, -4.352],
            [1.515, -4.067],
            [1.597, -3.565],
            [1.657, -2.671],
            [1.644, -1.47],
            [1.581, -0.214],
        ]
    )
    curve = PchipInterpolator(rows[:, 1], rows[:, 0])
    z = np.linspace(-4.422, -0.214, 113 if hero else 45)
    return lathe(np.stack([curve(z), z], axis=1), 184 if hero else 91, smoothness=True)


def inlet(s, detail=False, shiny=False):
    axis = X(pi / 2)
    count = 20
    # The nacelle lip is one continuous turned section with a drainage slot.
    s.add(collar(detail), axis, edge)
    s.add(nacelle(detail), axis, blue_coat)
    s.add(
        lathe(
            [(1.328, -0.266), (1.327, -0.489), (1.327, -0.881), (1.331, -1.36), (1.316, -1.84)],
            171 if detail else 72,
            smoothness=True,
        ),
        axis,
        liner,
    )
    s.add(lathe([(1.32, -1.721), (1.349, -2.187), (1.422, -4.427)], 88), axis, shadow)
    s.add(
        lathe(
            [
                (1.322, -2.0),
                (0.866, -2.0),
                (0.831, -1.71),
                (0.744, -1.41),
                (0.581, -1.354),
                (0.553, -1.692),
                (0.332, -1.681),
                (0.289, -1.533),
                (0.0, -1.522),
            ],
            76,
        ),
        axis,
        dark,
    )
    # Deep bypass duct, exhaust plug and core. Stators are fixed to the case,
    # leaving a visible gap to the moving fan tips and a dark rear well.
    s.add(
        lathe([(1.426, -4.392), (1.417, -4.457), (1.362, -4.478), (1.354, -4.311)], 84), axis, alloy
    )
    s.add(
        lathe(
            [
                (1.361, -3.814),
                (0.946, -3.873),
                (0.931, -4.622),
                (0.711, -5.478),
                (0.675, -5.509),
                (0.654, -5.457),
                (0.814, -4.651),
                (0.0, -4.651),
            ],
            78,
        ),
        axis,
        alloy,
    )
    s.add(
        lathe(
            [(0.0, -6.164), (0.047, -6.16), (0.177, -6.032), (0.386, -5.384), (0.391, -4.433)],
            56,
            smoothness=True,
        ),
        axis,
        chip,
    )
    for z, r, h, d, m in [
        (-0.229, 1.581, 0.017, 0.007, dark),
        (-0.249, 1.586, 0.012, 0.007, phosphor),
        (-1.88, 1.66, 0.011, 0.016, gun),
        (-3.286, 1.622, 0.021, 0.036, gun),
        (-4.221, 1.487, 0.073, 0.021, alloy),
        (-5.447, 0.726, 0.031, 0.023, chip),
        (-5.008, 0.843, 0.043, 0.039, rimmed),
        (-4.744, 0.911, 0.037, 0.058, dark),
    ]:
        s.add(wheel(1.0 - d / r, 112 if detail else 72), T(z=z) @ axis @ S(r, h, r), m)
    # Removable cowl safety latches and the engine number tile.
    for side in (-1, 1):
        for j in range(4):
            z = -3.41 + j * 0.754
            s.add(
                cube(0.08, 1),
                T(1.09 * side, -1.179, z) @ Z(0.751 * side) @ S(0.336, 0.087, 0.134),
                alloy,
            )
            s.add(
                cube(0.05, 1),
                T(1.096 * side, -1.214, z) @ Z(0.751 * side) @ S(0.16, 0.073, 0.095),
                dark,
            )
        s.add(cube(0.13, 2), T(1.653 * side, 0.0, -2.537) @ S(0.037, 0.129, 0.367), dark)
        s.add(cube(0.1, 2), T(1.664 * side, 0.0, -2.535) @ S(0.026, 0.066, 0.32), silver)
        curve = [
            (-3.071, 0.184),
            (-3.049, 0.293),
            (-2.914, 0.312),
            (-2.854, 0.246),
            (-2.844, 0.131),
        ]
        s.add(solid(curve, 0.046), T(1.631 * side, 0.0, 0.0) @ Y(-pi / 2), alloy)
    if detail:
        # Drainage ridges, double rows of button heads and seated hex cap bolts.
        # All are oriented radially on the cowl, not floating above it.
        for j in range(4):
            r = 1.332 if j else 1.33
            z = (-0.286, -0.602, -0.927, -1.214)[j]
            s.add(wheel(0.992, 169), T(z=z) @ axis @ S(r, 0.012, r), alloy if j < 2 else dark)
        for i in range(2):
            retainer = ring(133, 1.445 + i * 0.049, 0.0062, 0.097 - i * 0.0171, 0.031 * i)
            s.add(drum(8, 0.142), retainer @ S(1.0, 0.317, 1.0), rimmed)
            s.add(drum(6, 0), retainer @ T(y=0.293) @ S(0.529, 0.047, 0.529), dark)
        for k in range(2):
            g = v(
                [Z(tau * j / 24 + 0.11 * k) @ T(1.324, 0.0, -0.418 - 0.279 * k) for j in range(24)]
            )
            s.add(cube(0), g @ S(0.008, 0.0037, 0.247), dark)
            s.add(cube(0), g @ T(y=0.006) @ S(0.008, 0.004, 0.237), alloy)
        p0 = ring(42, 1.004, 1.0, -1.624)
        s.add(cube(0.071, 1), p0 @ Y(0.328) @ Z(-0.423) @ S(0.668, 0.34, 0.037), dark)
        p1 = ring(54, 0.438, 1.0, -1.38)
        s.add(cube(0.058, 1), p1 @ Y(0.512) @ S(0.241, 0.249, 0.036), alloy)
        for a, b in [(1.224, 1.32), (0.686, 0.753)]:
            s.add(wheel(a / b, 121), T(z=-1.372) @ axis @ S(b, 0.119, b), dark)
        m = ring(12, 1.508, 1.0, -0.092)
        s.add(cube(0), m @ S(0.07, 0.013, 0.0031), dark)

    # Rotor bearings and the spinner are on the same transform as the fan.
    def spool(c):
        elapsed = max(0.0, c.t - 26.59)
        if detail:
            return Z(0.351 + 0.243 * elapsed + 0.752 * elapsed**2 + 1.531 * elapsed**3)
        return Z((c.t - 28.104) * 149.261)

    parent = s.parent
    s.under(s.group(spool))
    m = v([Z(tau * j / count) for j in range(count)])
    s.add(composite(detail), m, blade)
    s.add(cone(detail), axis, rotor)
    s.add(
        lathe(
            [
                (0.332, -0.427),
                (0.332, -0.501),
                (0.343, -0.522),
                (0.34, -0.579),
                (0.331, -0.624),
                (0.347, -0.887),
                (0.364, -0.927),
                (0.365, -1.171),
                (0.0, -1.171),
            ],
            126 if detail else 65,
        ),
        axis,
        dark,
    )
    for z, r, h, col in [
        (-0.423, 0.324, 0.009, alloy),
        (-0.443, 0.333, 0.017, shadow),
        (-0.483, 0.333, 0.008, edge),
        (-0.513, 0.339, 0.019, chip),
        (-0.524, 0.347, 0.013, shadow),
        (-0.862, 0.352, 0.023, dark),
    ]:
        s.add(wheel(0.971, 126 if detail else 63), T(z=z) @ axis @ S(r, h, r), col)
    if detail:
        # Rivets and the cooling openings between each blade shank.
        s.add(cube(0.13, 1), m @ T(0.332, 0.018, -0.671) @ X(0.232) @ S(0.028, 0.114, 0.366), alloy)
        s.add(cube(0.083, 1), m @ T(0.339, 0.024, -0.531) @ X(0.305) @ S(0.019, 0.074, 0.137), dark)
        p = m @ T(0.346, 0.027, -0.47) @ Y(pi / 2) @ X(pi / 2)
        s.add(drum(9, 0.08), p @ S(0.011, 0.013, 0.011), dark)
        s.add(drum(10, 0.08), p @ T(y=0.005) @ S(0.007, 0.006, 0.007), edge)
    s.under(parent)


def cell(s):
    """Test shaft and maintenance tracks, modelled about the intake centre."""
    # The only high-power sources are recessed lamps and the monitor bank.
    cool = lit("c7ddff", 2.41)
    white = lit("e4eef7", 3.13)
    warm = lit("ffa745", 2.77)
    torch = lit("ff4824", 6.26)
    worn = mat("4e575e", 0.52, 0.411, 0.0, 0.634, 17)
    metalwork = mat("424857", 0.79, 0.511, 0.0, 0.318)
    shell = mat("252c33", 0.17, 0.723, 0.0, 0.48)
    axis = X(pi / 2)
    s.add(lathe([(5.82, -27.0), (5.82, 8.35)], 98), axis, shell)
    s.add(lathe([(5.76, -27.0), (1.82, -27.0), (1.82, -31.0), (0.0, -31.0)], 72), axis, rubber)
    rails = np.arange(-25.0, 8.31, 1.14)
    places = np.arange(-25.0, 8.31, 2.28)
    ms = series(np.stack([rails * 0.0, rails * 0.0, rails], axis=1))
    s.add(wheel(0.978, 103), ms @ axis @ S(5.744, 0.046, 5.744), dark)
    s.add(wheel(0.981, 103), ms @ T(z=0.008) @ axis @ S(5.628, 0.049, 5.628), gray)
    q = series(np.c_[places * 0, places * 0, places])
    s.add(wheel(0.987, 103), q @ axis @ S(5.492, 0.094, 5.492), alloy)
    s.add(wheel(0.958, 103), q @ T(z=-0.076) @ axis @ S(5.59, 0.099, 5.59), frame)
    # Long absorptive triangular wedges leave the curved profile legible.
    lining = solid(
        [(-0.297, 0.0), (0.297, 0.0), (0.196, -0.96), (0.0, -1.27), (-0.193, -0.96)], 0.118
    )
    angles = np.linspace(-2.212, 2.212, 43)
    archway = v([Z(t) @ T(y=5.81) for t in angles])
    z = np.arange(-24.44, 6.0, 0.163)
    mounts = series(np.c_[z * 0, z * 0, z])
    s.add(lining, archway[:, None] @ mounts[None], worn)
    for k in (-1, 1):
        a = np.arange(0.0, 2.211, 0.261)
        pillars = v([Z(i * k) @ T(0.0, 5.41, -9.6) for i in a])
        s.add(cube(0), pillars @ S(0.118, 0.19, 32.0), frame)
        s.add(cube(0), pillars @ T(y=-0.118) @ S(0.051, 0.046, 32.0), chip)
        frames = v([Z(t * k) for t in [0.219, 0.719, 1.226, 1.688, 1.981]])
        lamp = frames[:, None] @ q[None] @ T(y=4.47)
        s.add(cube(0.017, 1), lamp @ S(0.267, 0.124, 1.91), dark)
        s.add(cube(0.016, 1), lamp @ T(y=-0.078) @ S(0.192, 0.089, 1.763), alloy)
        s.add(cube(0.021, 1), lamp @ T(x=0.047, y=-0.121) @ S(0.048, 0.038, 1.679), cool)
        s.add(cube(0.021, 1), lamp @ T(x=-0.047, y=-0.121) @ S(0.043, 0.038, 1.679), white)
        s.add(cube(0), lamp @ T(z=0.947, y=-0.111) @ S(0.22, 0.071, 0.061), warm)
        # Multiple service trays with bent corners, pressure pipes and joints.
        for j in range(7):
            x0 = k * (4.221 + 0.062 * cos(0.9 * j))
            y = -1.372 + j * 0.191
            s.link((x0, y, -24.0), (x0, y, 5.0), 0.068, chip if j % 2 else frame, n=12)
            m = q @ T(x0, y, 0.0)
            s.add(drum(10, 0), m @ axis @ S(0.099, 0.097, 0.099), brass if j % 3 == 0 else alloy)
        for i in range(5):
            y = 0.63 - 0.15 * i
            rail = v(
                [
                    (k * 4.391, y, -19.2),
                    (k * 4.391, y, -5.62),
                    (k * 4.161, y - 0.12, -5.25),
                    (k * 3.316, -0.887, -4.76),
                    (k * 3.129, -1.924, -4.27),
                    (k * 3.286, -1.926, -0.73),
                    (k * 4.14, y - 0.21, 1.245),
                ]
            )
            rail[:, 2] += i * 0.07
            s.add(ribbon(rail, 0.066 - 0.004 * i, 11), I, conduct if i % 2 else brass)
        # Railings, drive housings, valves, flight recorders and heat shields.
        s.add(cube(0), T(3.82 * k, -2.262, -7.16) @ S(2.42, 0.124, 31.0), frame)
        s.add(cube(0), T(2.986 * k, -1.13, -8.69) @ S(0.058, 0.052, 28.28), chip)
        s.add(cube(0), T(2.986 * k, -1.73, -8.69) @ S(0.032, 0.036, 28.28), gray)
        s.add(cube(0), ms @ T(2.98 * k, -1.67, 0.0) @ S(0.056, 1.19, 0.051), chip)
        s.add(cube(0), q @ T(2.98 * k, -2.146, 0.0) @ S(0.096, 0.227, 0.332), hazard)
        for j in range(4):
            p1 = T((2.986 + 0.331 * j) * k, -2.134, -7.4)
            s.add(cube(0), p1 @ S(0.082, 0.036, 29.0), worn)
        v0 = T(3.87 * k, -1.078, -6.7)
        s.add(cube(0.033, 2), v0 @ S(1.043, 2.25, 4.46), gray)
        s.add(cube(0.034, 1), v0 @ T(-k * 0.511, 0.0, 0.0) @ S(0.176, 1.878, 4.16), blue_coat)
        for i in range(19):
            s.add(
                cube(0), v0 @ T(-k * 0.614, 0.24, -1.882 + i * 0.196) @ S(0.028, 0.824, 0.072), dark
            )
            s.add(
                cube(0),
                v0 @ T(-k * 0.614, -0.38, -1.882 + i * 0.196) @ S(0.029, 0.033, 0.062),
                warm if i % 3 == 0 else cool,
            )
        for i in range(2):
            box = T(k * 2.561, -0.49, -4.27 - 3.71 * i)
            s.add(cube(0.037, 2), box @ S(0.53, 3.54, 0.381), frame)
            s.add(cube(0.025, 1), box @ T(z=0.217) @ S(0.436, 2.853, 0.071), worn)
            h = np.arange(-1.274, 0.93, 0.091)
            fins = box @ series(np.c_[h * 0.0, h, h * 0.0 + 0.246])
            s.add(cube(0), fins @ S(0.336, 0.041, 0.046), dark)
            s.add(cube(0.017, 1), box @ T(y=1.53, z=0.203) @ S(0.247, 0.145, 0.096), metalwork)
            s.add(cube(0.036, 1), box @ T(y=1.536, z=0.254) @ S(0.16, 0.047, 0.046), torch)
        # Acoustic sections at the buttress.
        for z0 in [-4.6, -7.317, -11.963]:
            p0 = T(0.0, 0.0, z0) @ axis
            s.add(wheel(0.932, 112), p0 @ S(3.066, 0.29, 3.066), worn)
            s.add(wheel(0.977, 112), p0 @ T(y=0.18) @ S(3.03, 0.15, 3.03), dark)
            s.add(wheel(0.992, 112), p0 @ T(y=0.269) @ S(2.933, 0.031, 2.933), chip)
            s.add(wheel(0.983, 112), p0 @ T(y=0.176) @ S(2.823, 0.061, 2.823), alloy)
    # Service deck and transverse grate bars below the engine.
    s.add(cube(0), T(0.0, -2.912, -8.0) @ S(11.72, 0.24, 32.87), metalwork)
    y0 = -2.785
    z = np.arange(-22.0, 7.0, 0.116)
    m = series(np.c_[z * 0.0, z * 0 + y0, z])
    s.add(cube(0), m @ S(8.617, 0.071, 0.033), chip)
    for x in (-3.15, -2.32, -1.95, -0.91, -0.794, 0.794, 0.91, 1.95, 2.32, 3.15):
        s.add(cube(0.003, 1), T(x, -2.742, -8.0) @ S(0.116, 0.097, 32.0), metalwork)
        s.add(
            cube(0), T(x, -2.692, -8.0) @ S(0.053, 0.014, 32.0), hazard if abs(x) > 0.84 else alloy
        )
    # Four canted yokes support radial bearings and dampers, keeping the
    # frontal silhouette circular. Cross bracing remains behind the fan disk.
    for sign in (-1.0, 1.0):
        x = sign
        for z0 in (-1.767, -3.47):
            p0 = v([x * 1.697, -0.287, z0])
            p1 = v([x * 1.913, -2.47, z0])
            s.add(cube(0.021, 2), bar(p0, p1, 0.281, 0.377), dark)
            s.add(cube(0.036, 1), T(z=0.165) @ bar(p0, p1, 0.246, 0.06), gray)
            s.add(cube(0.017, 1), T(z=0.208) @ bar(p0, p1, 0.148, 0.037), metalwork)
            s.add(cube(0.03, 2), T(x * 1.937, -2.558, z0) @ S(0.94, 0.31, 0.741), frame)
            for u in (-1, 1):
                s.add(
                    drum(6, 0.041),
                    T(x * 1.937 + 0.323 * u, -2.347, z0) @ S(0.087, 0.139, 0.087),
                    chip,
                )
            p2 = v([x * 2.351, -2.47, z0])
            s.link(p0, p2, 0.091, chip, n=16)
            s.link(mix(p0, p2, 0.431), p2, 0.124, oxford, n=23)
            s.link(mix(p0, p2, 0.412), mix(p0, p2, 0.473), 0.161, alloy, n=23)
            p = T(p0) @ axis
            s.add(drum(32, 0.07), p @ S(0.317, 0.691, 0.317), chip)
            s.add(drum(26, 0.07), p @ T(y=0.375) @ S(0.232, 0.111, 0.232), oxford)
            s.add(drum(14, 0.14), p @ T(y=0.427) @ S(0.114, 0.112, 0.114), brass)
            g = ring(9, 0.226, 0.041, z0 + 0.429)
            s.add(drum(6, 0.047), T(x * 1.697, -0.287, 0.0) @ g, alloy)
        s.add(cube(0.031, 2), T(sign * 1.954, -2.384, -2.34) @ S(0.554, 0.247, 3.693), oxford)
        s.add(cube(0.041, 2), T(sign * 1.954, -2.371, -0.411) @ S(0.497, 0.18, 0.228), gray)
        s.add(cube(0.023, 2), T(sign * 1.954, -2.367, -0.301) @ S(0.391, 0.067, 0.067), hazard)
        for j in range(4):
            trail = v(
                [
                    (1.273, -0.932, -1.626),
                    (1.54, -1.14, -1.313),
                    (1.64, -1.371, -1.33),
                    (1.84, -1.726, -1.239),
                    (2.24, -1.84, -1.29),
                    (2.32, -1.89, -1.751),
                    (2.53, -2.072, -2.712),
                ]
            )
            trail[:, 0] *= sign
            trail[:, 2] += j * 0.061
            s.pipe(trail, 0.024, brass if j == 1 else rubber, n=12)
    z = np.arange(-22.0, -7.0, 2.97)
    off = series(np.c_[z * 0.0, z * 0, z])
    s.add(wheel(0.823, 119), off @ axis @ S(2.86, 0.312, 2.86), shadow)
    s.add(wheel(0.964, 119), off @ T(z=-0.226) @ axis @ S(2.71, 0.172, 2.71), alloy)
    s.add(wheel(0.997, 119), off @ T(z=0.262) @ axis @ S(2.59, 0.069, 2.59), warm)


def turbine(small=False):
    s = Scene(small)
    s.under(s.group(T(0, 2.77, 0)))
    cell(s)
    inlet(s, True, True)
    s.under(0)
    return s


def begin(c):
    # The two light banks ramp and the scissor of their shadows crosses the hub.
    t = c.t - 26.59
    x = smooth(0.0, 1.62, t)
    c.sun = (-0.61, 0.71, 0.297)
    c.sunSize = 0.0
    c.key = (0.061, 0.132, 0.231)
    c.interior = 1.0
    c.sky = (0.007, 0.016, 0.034)
    c.horizon = (0.064, 0.153, 0.211)
    c.fog = (0.008, 0.021, 0.037)
    c.density = 0.061
    c.exposure = 0.516
    c.ambient = 0.246
    c.rays = 0.061
    c.bloom = 0.693
    c.probe = (3, 0.461, 0.107)
    c.yaw = 0.201
    c.env = 0.445
    c.bounce = 0.99
    c.shadow = (0.0, 2.77, -0.411, 4.731)
    c.lamp(0, (-1.679, 4.192, 0.801), v([6.161, 12.41, 18.79]) * (0.86 + 0.261 * x), 0.483, 0.00184)
    c.lamp(1, (2.21, 1.94, 0.317), v([29.0, 13.41, 4.99]) * (1.053 - 0.214 * x), 0.44, 0.00237)
    c.lamp(2, (-0.703, 1.343, 1.741), (1.54, 4.36, 9.816), 0.227, 0.00137)
    c.lamp(
        3,
        (-1.893 + 3.62 * x, 4.81, 1.317),
        v([5.113, 8.47, 12.95]) * (0.72 + 0.38 * x),
        0.476,
        0.00041,
    )
    c.lamp(4, (0.417, 2.712, 1.713), (1.34, 1.991, 2.213), 0.381)
    c.lamp(5, (0.126, 3.537, -5.76), (11.0, 36.0, 72.0), 0.93, 0.071)
    c.shade(0, 0.61, (0.0, 2.77, -0.316), 1.983)
    c.shade(1, 0.51, (0.0, 2.77, -0.316), 1.984)
    c.warm = 0.131
    c.contrast = 1.179
    c.vignette = 1.324
    c.glow = 0.931
