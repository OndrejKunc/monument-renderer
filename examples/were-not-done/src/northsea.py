"""Monopiles and offshore direct-drive rotors. Local Z faces the wind.
The survey launch and Atlantic spectrum use the same metre grid as the farm.
"""

from form import *
from tide import sea
from alps_launch import tender, service
from look import boreal
from scipy.interpolate import PchipInterpolator

white = mat("e5e9e9", 0.126, 0.31, 0.0, 0.059, 157)
nickel = mat("bec6ca", 0.63, 0.365, 0.0, 0.137, 157)
gasket = mat("17242c", 0.48, 0.49, 0.0, 0.18)
paint = mat("eceeea", 0.164, 0.331, 0.0, 0.041, 156)
gelcoat = mat("ebece7", 0.18, 0.337, 0.0, 0.052, 157, 1.0)
sheet = mat("e0e4e6", 0.211, 0.363, 0.0, 0.078, 157, 2.0)
enamel = mat("e1e6e8", 0.22, 0.31, 0.0, 0.061, 158)
safety = mat("f4ae18", 0.27, 0.45, 0.029, 0.263, 158, 1.0)
high_vis = mat("ffae12", 0.41, 0.4, 0.037, 0.158)
axis = T(0.0, 135.0, 8.44) @ X(-4.7 * rad)
shaft = axis @ X(pi / 2)


@lru_cache(None)
def aerofoil(quality):
    """Circular root -> 44% thick lifting section -> 18% laminar tip.
    Span stations carry chord, thickness, pitch, aft sweep and upwind precurve.
    Cosine spacing keeps a round nose down to the last few centimetres.
    """
    loft = v(
        [
            [3.28, 3.54, 3.54, 27.1, 0.0, 0.0],
            [4.12, 3.54, 3.54, 26.8, 0.0, 0.0],
            [8.11, 3.87, 3.48, 24.7, -0.191, 0.0],
            [14.43, 5.25, 2.97, 19.1, -0.632, 0.041],
            [19.08, 5.99, 2.37, 14.4, -0.781, 0.094],
            [24.32, 5.91, 1.91, 11.9, -0.731, 0.137],
            [41.16, 4.14, 1.11, 6.1, -0.37, 0.257],
            [62.37, 2.95, 0.591, 3.3, -0.17, 0.746],
            [75.71, 2.09, 0.371, 1.8, -1.02, 1.327],
            [82.64, 1.29, 0.223, 1.1, -2.61, 2.63],
            [85.36, 0.651, 0.133, 1.1, -3.91, 3.27],
            [85.85, 0.342, 0.071, 1.1, -4.21, 3.33],
            [85.96, 0.034, 0.014, 1.1, -4.31, 3.34],
        ]
    )
    count, width = [(24, 16), (40, 22), (108, 56)][quality]
    span = np.unique(
        np.r_[np.linspace(3.28, 85.96, count), [3.28, 4.12, 85.25, 85.8, 85.92, 85.96]]
    )[:, None]
    chord, height, pitch, sweep, bend = PchipInterpolator(loft[:, 0], loft[:, 1:], axis=0)(
        span
    ).transpose(2, 0, 1)
    theta = np.arange(width) * tau / width
    u = 0.5 - 0.5 * np.cos(theta)
    thick = 5.0 * (
        0.2969 * np.sqrt(u) - 0.1260 * u - 0.3516 * u * u + 0.2843 * u**3 - 0.1015 * u**4
    )
    blend = np.clip((span - 4.12) / 12.6, 0.0, 1.0)
    blend = ease(blend)
    face = np.where(theta < pi, 1.0, -1.0)
    camber = chord * blend * 0.113 * u * (1.0 - u)
    dz = height * mix(0.5 * np.sin(theta), thick * face, blend) + camber
    dx = chord * (0.5 - u)
    x = sweep + dx * np.cos(pitch * rad) - dz * np.sin(pitch * rad)
    z = bend + dz * np.cos(pitch * rad) + dx * np.sin(pitch * rad)
    q = surface(
        x, span, z, closed=True, flip=True, uv=np.stack(np.broadcast_arrays(span, u), axis=-1)
    )
    q.data[:, 8] = np.repeat(0.57 + 0.43 * ease(np.clip((span - 3.27) / 1.44, 0.0, 1.0)), width)
    return q


@lru_cache(None)
def spinner(level):
    depth = v(
        [-2.81, -2.66, -2.24, -1.75, -0.53, 0.1, 1.23, 1.88, 2.49, 2.951, 3.23, 3.34, 3.37, 3.39]
    )
    radii = v(
        [
            2.371,
            2.632,
            2.91,
            3.19,
            3.455,
            3.452,
            3.214,
            2.89,
            2.444,
            1.886,
            1.377,
            0.913,
            0.806,
            0.0,
        ]
    )
    h = np.linspace(depth[0], depth[-2], [13, 22, 44][level])
    r = PchipInterpolator(depth, radii)(h)
    return lathe([*zip(r, h), (0.0, 3.37)], [24, 40, 112][level], smoothness=True)


def root_sets(s, level):
    # The pitch bearings sit inside the spinner. A rubber seal forms the joint
    # to the composite skin, clear of the rotor's three rotating shell panels.
    axle = X(pi / 2)
    s.add(spinner(level), axle, gelcoat)
    mounts = v([Z(i * tau / 3) for i in range(3)])
    s.add(aerofoil(level), mounts, paint)
    if not level:
        return
    s.add(drum(40, 0.032), mounts @ T(y=2.882) @ S(2.039, 1.096, 2.039), white)
    s.add(drum(40, 0.02), mounts @ T(y=3.423) @ S(1.913, 0.121, 1.913), gasket)
    s.add(drum(32, 0.01), mounts @ T(y=3.524) @ S(1.788, 0.111, 1.788), nickel)
    if level < 2:
        return
    s.add(wheel(0.928, 96), mounts @ T(y=3.439) @ S(1.982, 0.105, 1.982), nickel)
    s.add(rim(0.014, 96, 8), mounts @ T(y=3.495) @ S(1.774), gasket)
    s.add(rim(0.0057, 96, 8), mounts @ T(y=3.615) @ S(1.774), nickel)
    s.add(rim(0.0064, 96, 8), mounts @ T(y=3.291) @ S(2.043), sheet)
    screws = v([Y(i * tau / 48) @ T(1.91, 3.498, 0) @ S(0.034, 0.031, 0.034) for i in range(48)])
    s.add(drum(6, 0.031), mounts[:, None] @ screws[None, :], gun)
    s.add(
        drum(10, 0.071),
        mounts[:, None] @ screws[None, :] @ T(y=0.58) @ S(0.681, 0.621, 0.681),
        silver,
    )
    # Front service hatch with a raised composite glazing bead and recessed
    # fasteners. The shape intersects the fairing but leaves a visible gasket.
    s.cyl((0.0, 0.0, 3.368), 0.877, 0.086, gasket, axle, 112)
    s.cyl((0.0, 0.0, 3.413), 0.849, 0.076, nickel, axle, 112)
    s.add(
        lathe(
            [(0.804, 3.431), (0.791, 3.467), (0.74, 3.498), (0.631, 3.521), (0.0, 3.544)],
            112,
            smoothness=True,
        ),
        axle,
        white,
    )
    s.hoop((0.0, 0.0, 3.455), 0.73, 0.012, white, axle)
    bolts = v([Z((i + 0.5) * tau / 24) @ T(x=0.816, z=3.454) @ axle for i in range(24)])
    s.add(drum(18, 0), bolts @ S(0.018, 0.014, 0.018), gun)
    s.add(drum(6, 0.018), bolts @ T(y=0.008) @ S(0.012, 0.012, 0.012), silver)
    # Small probes at the three flashing junctions, recessed in an oval pad.
    s.add(ball(22, 12), mounts @ T(0.0, 2.472, 2.472) @ S(0.147, 0.254, 0.067), nickel)
    s.add(ball(18, 12), mounts @ T(0.0, 2.479, 2.513) @ S(0.065, 0.083, 0.061), gun)
    s.add(drum(16, 0), mounts @ T(0.0, 2.48, 2.613) @ axle @ S(0.028, 0.114, 0.028), silver)


def monopiles(s, base, level):
    # Circular concrete and steel transition, weathered splash zone, landing,
    # cranked access ladders and the compressive tower sections above it.
    n = [16, 36, 96][level]
    s.add(lathe([(5.0, -12.0), (5.0, 5.96), (4.86, 7.77), (4.86, 16.91)], n), base, safety)
    s.add(lathe([(4.7, 16.77), (4.496, 20.5), (2.263, 130.9), (2.247, 132.14)], n), base, enamel)
    for y, r, h, surf in [
        (5.9, 5.16, 0.41, gun),
        (16.44, 6.136, 0.871, safety),
        (16.91, 6.173, 0.178, steel),
        (19.0, 4.67, 0.461, safety),
        (130.18, 2.36, 1.42, gun),
    ]:
        s.add(drum(n, 0), base @ T(y=y) @ S(r, h, r), surf)
    if not level:
        return
    for y in (22.0, 46.3, 73.1, 100.16, 128.1):
        radius = 4.496 - (y - 20.5) * 0.020226
        s.add(drum(n, 0.01), base @ T(y=y) @ S(radius + 0.067, 0.089, radius + 0.067), nickel)
    for y in (17.096, 17.625, 18.112):
        s.add(rim(0.0083, n, 6), base @ T(y=y) @ S(6.084), high_vis)
    radials = v([Y(i * tau / 28) for i in range(28)])
    s.add(
        drum(6, 0), base[:, None] @ radials @ T(0, 17.573, 6.077) @ S(0.051, 1.163, 0.051), high_vis
    )
    braces = bar((0.0, 14.361, 4.7), (0.0, 16.297, 5.909), 0.151, 0.212)
    s.add(cube(0), base[:, None] @ radials[::2] @ braces, high_vis)
    for sign in (-1, 1):
        s.add(drum(10, 0), base @ T(sign * 1.41, 3.0, 5.34) @ S(0.25, 10.0, 0.25), gasket)
        s.add(drum(10, 0), base @ T(sign * 0.417, 9.273, 5.774) @ S(0.081, 17.0, 0.081), high_vis)
    if level < 2:
        return
    for y in np.arange(1.0, 17.0, 0.313):
        s.link((-0.42, y, 5.761), (0.42, y, 5.761), 0.041, steel, 8)
    for sign in (-1, 1):
        for y in (3.99, 6.21, 8.28, 12.41, 15.46):
            s.link((0.414 * sign, y, 4.61), (0.414 * sign, y, 5.78), 0.071, high_vis, 8)
    s.box((0.0, 18.27, 4.543), (1.896, 2.681, 0.334), gasket)
    s.box((0.0, 18.247, 4.637), (1.723, 2.59, 0.281), white)
    s.box((0.58, 18.34, 4.811), (0.11, 0.41, 0.13), steel)
    s.cyl((2.72, 18.91, 4.631), 0.181, 3.82, high_vis)
    s.link((2.72, 20.764, 4.631), (2.72, 20.721, 7.691), 0.11, high_vis)
    s.link((2.72, 19.933, 4.631), (2.72, 20.721, 6.66), 0.063, high_vis)
    s.link((2.72, 20.73, 7.691), (2.72, 18.66, 7.691), 0.026, gun)
    s.box((2.72, 18.612, 7.691), (0.26, 0.281, 0.26), gun)
    s.cyl((-2.94, 17.93, 4.51), 0.111, 1.95, high_vis)
    s.cyl((-2.94, 19.081, 4.51), 0.191, 0.39, lit("ffae42", 18.0))


def housing(s, base, level):
    body = base @ T(0.0, 134.43, -2.551) @ X(-4.7 * rad)
    power = base @ shaft
    s.add(cube(0.178, 3 if level else 1), body @ S(6.821, 6.84, 16.131), sheet)
    s.add(cube(0.145, 2), body @ T(z=-8.01) @ S(5.68, 5.271, 0.53), gun)
    for y, r, h, surf in [
        (-4.839, 3.921, 3.973, white),
        (-2.992, 3.733, 0.433, gasket),
        (-2.764, 2.94, 0.571, nickel),
    ]:
        s.add(drum(52 if level else 21, 0.091), power @ T(y=y) @ S(r, h, r), surf)
    s.add(
        ball(14, 7),
        body @ T(0.0, 4.349, -4.36) @ S(0.174, 0.238, 0.174),
        mat("ff3810", 0.09, 0.34, 1.0, 0.0, 159),
    )
    s.add(drum(10, 0), body @ T(0.0, 3.827, -4.36) @ S(0.089, 0.92, 0.089), gun)
    if not level:
        return
    for y, r, h, surf in [
        (-6.48, 3.949, 0.12, gasket),
        (-6.34, 3.967, 0.13, nickel),
        (-3.39, 3.979, 0.28, nickel),
        (-3.27, 3.989, 0.07, gasket),
        (-3.14, 3.916, 0.061, silver),
        (-2.636, 2.969, 0.126, gun),
    ]:
        s.add(drum(72, 0.028), power @ T(y=y) @ S(r, h, r), surf)
    # Large finned heat exchangers and louver banks. The marker lamps stay
    # fixed to the roof while the spinner and anemometer cups turn separately.
    s.add(cube(0.061, 2), body @ T(y=3.57, z=-0.317) @ S(5.21, 1.09, 6.51), nickel)
    s.add(cube(0.024, 1), body @ T(y=4.11, z=-0.317) @ S(4.891, 0.084, 6.27), gun)
    s.add(cube(0.011, 1), body @ T(y=4.184, z=-0.317) @ S(0.241, 0.137, 6.38), white)
    for sign in (-1.0, 1.0):
        s.add(cube(0.077, 2), body @ T(x=3.371 * sign, z=-2.83) @ S(0.18, 3.334, 6.371), nickel)
        s.add(cube(0.046, 1), body @ T(x=3.476 * sign, z=-2.83) @ S(0.062, 2.988, 6.143), gasket)
    if level < 2:
        return
    s.add(
        cube(0.04, 1),
        body @ v([T(y=4.16, z=z) @ S(4.9, 0.091, 0.121) for z in np.arange(-3.42, 2.81, 0.206)]),
        steel,
    )
    for sign in (-1.0, 1.0):
        slats = v(
            [
                T(x=3.503 * sign, y=y, z=-2.83) @ Z(sign * 0.26) @ S(0.16, 0.103, 6.126)
                for y in np.arange(-1.39, 1.46, 0.221)
            ]
        )
        s.add(cube(0.015, 1), body @ slats, nickel)
        s.add(cube(0.015, 1), body @ T(x=3.581 * sign, z=-2.83) @ S(0.059, 2.99, 0.16), white)
        s.add(cube(0.06, 3), body @ T(x=sign * 3.369, z=1.617) @ S(0.174, 3.821, 1.612), nickel)
        s.add(cube(0.04, 2), body @ T(x=sign * 3.451, z=1.617) @ S(0.113, 3.681, 1.461), white)
        for z in (-6.14, -3.21, -0.19, 2.81, 4.131):
            s.add(drum(8, 0), body @ T(sign * 2.821, 3.831, z) @ S(0.039, 1.481, 0.039), white)
        for y in (3.96, 4.551):
            s.add(
                drum(8, 0),
                body @ T(sign * 2.821, y, -1.041) @ X(pi / 2) @ S(0.04, 10.36, 0.04),
                white,
            )
        mast = T(sign * 1.619, 4.38, -5.529)
        s.add(drum(12, 0), body @ mast @ S(0.061, 2.391, 0.061), steel)
        s.add(cube(0.121, 1), body @ mast @ T(y=0.841) @ S(0.214, 0.541, 0.214), white)

        def spin(c, m=body[0] @ mast):
            return m @ T(y=1.19) @ Y(-19.1 * c.t)

        cups = s.group(spin)
        for j in range(3):
            s.add(
                drum(8, 0),
                Y(j * tau / 3) @ T(x=0.241) @ Z(pi / 2) @ S(0.021, 0.493, 0.021),
                steel,
                cups,
            )
            s.add(ball(12, 6), Y(j * tau / 3) @ T(x=0.443) @ S(0.116, 0.111, 0.063), gasket, cups)
    # Ventilated stator housing. Two turned rims stand proud of the dark
    # airway. Each swept blade sits between them in the fixed housing.
    for r0, r1 in ((2.93, 3.019), (3.616, 3.677)):
        s.add(wheel(r0 / r1, 124), power @ T(y=-2.731) @ S(r1, 0.121, r1), nickel)
    ribs = v(
        [
            Y(k * tau / 188) @ T(x=3.313, y=-2.737) @ Y(0.227) @ S(0.647, 0.088, 0.034)
            for k in range(188)
        ]
    )
    s.add(cube(0.012, 1), power @ ribs, mat("647686", 0.62, 0.363, wear=0.131))
    # Flat clamp nuts at the flange, fine radial joints under the spinner.
    bolts = v([Y(k * tau / 72) @ T(x=3.717, y=-2.818) @ S(0.034, 0.12, 0.034) for k in range(72)])
    s.add(drum(8, 0.03), power @ bolts, nickel)


def wind(small=False):
    s = Scene(small)
    sea(s, scale=0.35, radius=6700, n=646)
    # Retain this asymmetric wind corridor in the spectral foam field too.
    origin = v(
        [
            (x * 431.0, 0.0, z * 459.0)
            for x in range(-4, 5)
            for z in range(-5, 2)
            if z < 1 or x not in (-1, 0, 1)
        ]
    )
    ps = series(origin, 1.0)
    level = np.where(norm(origin)[:, 0] < 10, 2, np.where(norm(origin)[:, 0] < 911, 1, 0))
    for lod in range(3):
        base = ps[level == lod]
        monopiles(s, base, lod)
        housing(s, base, lod)
    rng = np.random.default_rng(16)
    for near, pos in zip(level, origin):
        angle, speed = rng.uniform(-pi, pi), rng.uniform(0.723, 0.884)
        if near == 2:
            angle, speed = 0.101, 0.837

        def turn(c, a=angle, w=speed, m=T(pos) @ axis):
            return m @ Z(a - w * (c.t - 37.99))

        s.under(s.group(turn))
        root_sets(s, near)
        s.under(0)
    tender(s)
    return s


def breeze(c):
    boreal(c)
    c.type = 142.0
    service(c)
    c.sun = (-0.912, 0.145, -1.0)
    c.horizon = (0.644, 0.431, 0.351)
    c.sky = (0.032, 0.121, 0.254)
    c.fog = (0.161, 0.221, 0.324)
    c.key = (12.97, 6.45, 2.60)
    c.ambient = 0.89
    c.density = 0.000434
    c.sunSize = 1.46
    c.cloud = 1.302
    c.shadow = (0, 97, 0, 141.0)
    c.rays = 0.161
    c.env = 0.73
    c.exposure = 0.438
    c.bloom = 0.84
    c.probe = (6, 0.58, 0.279)
    c.contrast = 1.163
    c.warm = 0.011
    c.lens_grade = 0.299
