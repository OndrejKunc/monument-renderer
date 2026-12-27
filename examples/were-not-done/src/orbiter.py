"""Hermes II above the Alps. Local metres, camera in the Terra east/up/south frame."""

from hermes import *
from aero_body import axes_skin, glazing, point
from aero_skin import decal, redmark, lettering, patch
from aero_skin import edgecap, graphite, titanium, nickel, ringbolts, screw
from edit import Shot
from scipy.interpolate import CubicSpline
import terra


T0 = 160.13
T1 = 166.36
HEIGHT = 410.0
SUN_AZ = 104.0
HEADING = 81.0
CABIN = mat("061121", 0.67, 0.121, 0.0, 0.0, 460)
RCS = axes_skin(8.096, -0.493)
JET = RCS[:3, 3] + RCS[:3, 2] * 0.048
VECTOR = RCS[:3, 2]


def attitude(t):
    dt = t - T0
    turn = smooth(160.537, 162.937, t)
    bank = (11.0 - 1.743 * dt + turn * 0.59) * rad
    pitch = (3.0 + 0.271 * dt - 0.739 * turn) * rad
    heading = (180.0 - HEADING + 0.19 * turn) * rad
    return Y(heading) @ X(-pitch) @ Z(bank)


def service_mark(s, side, centre, angle):
    # Reaction-jet service marking. Project onto the real detachable cover.
    high = angle < 1.0
    z0 = centre - (0.322 if high else 0.377)
    w = 0.109 if high else 0.144

    def mapplate(x, y):
        return point(z0 - side * x, side * (angle - 0.009 - y), 0.023)

    decal(s, "RCS", mapplate, w, 0.042, lettering, 0.121)
    x, y = np.meshgrid(np.linspace(-0.5, 0.5, 9), np.array([-0.5, 0.5]))
    s.add(patch(mapplate(x * w, -0.037 + y * 0.009), x, y), I, redmark)
    for k in (-1, 1):
        p = mapplate(x * w * 0.441 + k * w * 0.279, 0.033 + y * 0.0037)
        s.add(patch(p, x, y), I, graphite)


def fit_ports(s):
    # The moving macro shot resolves the retaining hardware around the
    # ablative inserts. Use the actual edge-cap transforms of both banks so
    # the retaining rings centre on their jets even as the loft is adjusted.
    nose = drum(28, 0.057)
    pod = drum(24, 0.07)
    cold = wheel(0.849, 48)
    seal = wheel(0.937, 48)
    mouth = wheel(0.921, 48)
    for mesh, m, coat, gid, attr in list(s.items):
        if coat is not edgecap or mesh not in (nose, pod):
            continue
        sizes = np.linalg.norm(m[:3, :3], axis=0)
        p = m @ S(*(1.0 / sizes))
        if mesh is nose:
            r = sizes[0]
            s.add(cold, p @ T(0.0, 0.005) @ S(r * 1.168, 0.021, r * 1.168), graphite)
            s.add(seal, p @ T(0.0, 0.016) @ S(r * 1.019, 0.005, r * 1.019), titanium)
            s.add(mouth, p @ T(0.0, 0.024) @ S(r * 0.877, 0.003, r * 0.877), nickel)
            ringbolts(s, p @ T(0.0, 0.0156) @ X(-pi / 2.0), r * 1.087, 8, 0.0043, nickel)
        else:
            s.add(cold, p @ T(0.0, 0.0181) @ S(0.072, 0.0097, 0.072), graphite)
            s.add(seal, p @ T(0.0, 0.0224) @ S(0.062, 0.0041, 0.062), titanium)
            s.add(mouth, p @ T(0.0, 0.0278) @ S(0.0508, 0.0021, 0.0508), nickel)
            ringbolts(s, p @ T(0.0, 0.023) @ X(-pi / 2.0), 0.0667, 8, 0.0031, nickel)
    screws = []
    for side in (-1, 1):
        for centre, angle, du, dv in [(8.058, 0.417, 0.47, 0.273), (8.291, 1.238, 0.571, 0.214)]:
            service_mark(s, side, centre, angle)
            for k in (-1, 1):
                for f in (-0.70, -0.34, 0.0, 0.34, 0.70):
                    screws.append(axes_skin(centre + du * f, side * (angle + dv * 0.864 * k)))
                for f in (-0.44, 0.0, 0.44):
                    screws.append(axes_skin(centre + du * 0.868 * k, side * (angle + dv * f)))
    screw(s, v(screws) @ T(0.0, 0.0, 0.0224), 0.0077, titanium)


def orbital(small=False):
    s = Scene(small)
    terra.install(s)
    s.under(s.group(lambda c: attitude(c.t)))
    shuttle(s, flight=True)
    for j, (mesh, m, coat, parent, attr) in enumerate(s.items):
        if isinstance(coat, tuple) and coat[7] == 333.0:
            s.items[j] = (mesh, m, CABIN, parent, attr)
    fit_ports(s)
    s.under(0)
    return s


def pulsejet(t, start, stop, rise, fall):
    return smooth(start - rise, start + rise, t) * (1.0 - smooth(stop - fall, stop + fall, t))


def service(t):
    return pulsejet(t, 160.582, 160.717, 0.024, 0.037) + 0.63 * pulsejet(
        t, 160.943, 161.063, 0.017, 0.041
    )


def burn(t):
    return pulsejet(t, 163.51, 165.853, 0.071, 0.091)


def sunlight(t):
    return terra.horizon(HEIGHT) + 1.56 + 0.067 * (t - T0)


def lights(c):
    """Light one fresh Frame at its absolute timeline time, including the pull-away."""
    dt = c.t - T0
    c.key = (2.671, 2.317, 1.871)
    c.sky = (0.013, 0.027, 0.063)
    c.horizon = (0.061, 0.127, 0.237)
    c.fog = (0.0, 0.0, 0.0)
    c.cloud = c.stars = c.sunSize = 0.0
    c.ambient = 0.291
    c.probe = (3, 0.317, 0.113)
    c.env = 0.213
    c.bloom = 0.437
    c.exposure = 0.77
    c.contrast = 1.073
    c.warm = 0.061
    c.grit = 0.813
    c.lens_grade = 0.427
    c.blades = 2
    c.bounce = 0.377
    c.reflections = 0.269
    c.penumbra = 0.00471
    c.vignette = 0.87
    c.type = 316.0
    lat = 44.4078 + 0.0101 * dt
    lon = 5.661 + 0.0896 * dt
    terra.orbit(c, lat, lon, HEIGHT, SUN_AZ, sunlight(c.t), 0.796, 1.0, 1.0)
    a = attitude(c.t)[:3, :3]
    c.shadow = (0.0, 0.0, 0.0, 13.71)
    trim = service(c.t)
    power = burn(c.t)
    c.aux[0] = (*a[:, 0], trim)
    c.aux[1] = (*a[:, 1], power)
    c.aux[2] = (*a[:, 2], dt)
    check = pulsejet(c.t, 162.951, 163.119, 0.024, 0.047)
    c.aux[3] = (check, 0.0, 0.0, 0.0)
    c.lamp(0, a @ v([-9.731, 9.811, 9.131]), (57.0, 79.0, 117.0), 5.91, 0.0)
    c.lamp(1, a @ v([4.315, 6.937, -14.13]), (97.0, 143.0, 261.0), 4.73, 0.0)
    if trim > 0.0:
        c.lamp(2, a @ (JET + 0.161 * VECTOR), trim * v([0.251, 0.37, 0.721]), 0.091, 0.0)
    if check > 0.0:
        origin = v([-2.45137, 0.89056, -7.846])
        axis = v([-0.996897, 0.078715, 0.0])
        c.lamp(5, a @ (origin + 0.117 * axis), check * v([0.137, 0.229, 0.477]), 0.074, 0.0)
    if power > 0.0:
        for i, nozzle in enumerate(NOZZLES[-2:]):
            p = nozzle.center + nozzle.axis * 0.371
            c.lamp(i + 3, a @ p, power * v([1.13, 2.77, 6.11]), 0.349, 0.0)
    c.shade(0, 0.29, (0.0, 0.0, 0.0), 10.731)
    c.shade(1, 0.23, (0.0, 0.0, 0.0), 12.71)


def local_eye(c, eye, aim, fov, roll, iris=0.017, shift=(0.0, 0.0), focus=None, near=0.031):
    a = attitude(c.t)[:3, :3]
    c.camera(
        a @ v(eye),
        a @ v(aim),
        fov,
        roll,
        aperture=iris,
        near=near,
        far=2987.0,
        shift=shift,
        focus=focus,
    )


def lock_nose(c, angle):
    x, y, z = axes(c.eye - c.target)
    f = attitude(c.t)[:3, 2]
    c.roll = atan2(np.dot(f, y), np.dot(f, x)) - angle * rad


def arc(a, b, d, e, u):
    v0 = 1.0 - u
    return v(a) * v0**3 + 3.0 * v(b) * v0 * v0 * u + 3.0 * v(d) * v0 * u * u + v(e) * u**3


@lru_cache(12)
def eye_point(pane=2, side=-1.0, x=0.51, y=0.51):
    """Solve the first eye ray backwards from sunrise on the actual glazing."""
    s = Scene()
    glazing(s, True)
    geom = next(p[0] for p in s.items if p[4] == (pane, side, 0.0, 0.0))
    uv = geom.data[:, 6:8]
    row = geom.data[np.argmin(np.sum((uv - v([x, y])) ** 2, axis=-1))]
    hit, n = row[:3], row[3:6]
    if np.dot(hit, n) < 0:
        n = -n
    t = (round(T0 * FPS) + 0.5) / FPS
    sun = attitude(t)[:3, :3].T @ terra.direction(SUN_AZ, sunlight(t))
    return hit, 2.0 * n * np.dot(sun, n) - sun


def visor(c):
    k = int(c.tall)
    u = sat((c.t - (round(T0 * FPS) + 0.5) / FPS) / (c.end - (round(T0 * FPS) + 0.5) / FPS))
    c.shadow = (*tuple(attitude(c.t)[:3, :3] @ v([-0.791, 0.91, 6.73])), mix(5.617, 12.37, u))
    hit, V = eye_point()
    start = hit + V * (1.71 + 1.31 * k)
    f = smooth(0.013, 0.371, u)
    q = 0.731 * u + 0.269 * f
    eye = arc(
        start,
        start + v([-1.531, 1.773, 0.571]),
        (-6.017, -0.947, 9.173),
        (-11.941, 7.313, 14.517),
        q,
    )
    aim = mix(hit, v([-0.873, 0.831, 7.937]), f)
    aim = mix(aim, v([-0.473, 0.217, 0.117]), smooth(0.413, 1.093, u))
    shift = mix(v([0.342 - 0.29 * k, 0.426 - 0.194 * k]), v([-0.117, -0.101]), f)
    shift = mix(shift, v([0.073, 0.164]), smooth(0.389, 1.017, u))
    local_eye(
        c,
        eye,
        aim,
        mix(31.713 + 24.14 * k, 43.17 + 26.47 * k, u),
        0.0,
        iris=mix(0.0037, 0.027, u),
        shift=shift,
    )
    lock_nose(c, mix(11.13 + 26.1 * k, 10.47 + 21.41 * k, u))


def glide(c):
    u = c.u
    k = int(c.tall)
    c.type = 317.0
    # A low flight down the wing root. Pass between the thermal fairing
    # and the inboard face of the starboard rudder on the way aft.
    eye = arc(
        (-7.137, 3.913, 3.017),
        (-5.347, 2.447, -0.819),
        (-4.181, 1.813, -3.471),
        (-3.513, 2.717, -8.741),
        u,
    )
    aim = arc(
        (-1.871, 0.717, -0.471),
        (-1.717, 0.871, -1.831),
        (-1.83, 0.819, -3.749),
        (-1.891, 1.11, -6.431),
        u,
    )
    local_eye(
        c,
        eye,
        aim,
        mix(41.173 + 31.71 * k, 48.31 + 27.977 * k, u),
        0.0,
        iris=0.017,
        shift=(0.0, 0.141),
    )
    lock_nose(c, mix(8.13 + 26.17 * k, 11.71 + 9.37 * k, u))


def arc_path(tall):
    # A continuous flight from the thrust chambers, over the stabilisers
    # and out across the Alps. The light passes the tip of the fin at the
    # musical transition without interrupting the spacecraft's movement.
    # Each row holds time, eye, aim, field of view, roll and lens shifts.
    keys = [
        (162.91, -5.171, 3.737, -10.711, -1.661, 0.927, -8.311, 37.11, -16.0, 0.141, 0.0),
        (163.471, -2.217, 4.637, -12.631, -0.671, 0.811, -8.477, 38.41, -11.0, 0.137, 0.0),
        (163.973, -0.173, 6.17, -15.637, -0.117, 0.391, -7.737, 40.41, -4.0, 0.123, 0.0),
        (164.395, 0.391, 8.231, -18.919, 0.117, 0.417, -7.113, 41.71, 2.0, 0.119, 0.0),
        (164.991, -11.241, 8.917, -17.719, 0.0, 0.173, -0.171, 39.17, -5.17, 0.097, 0.117),
        (165.369, -18.661, 14.817, -29.677, 0.0, 0.111, 1.37, 45.771, -4.71, 0.133, 0.16),
    ]
    # Open towards Piedmont, the Po plain and the north Adriatic coast.
    # A separate portrait route keeps the Sun near the upper right.
    for t, az, el, bank, fov, shift, distance in [
        (165.851, 54.71 + 5.71 * tall, -33.347, -6.37, 56.817, 0.127, 71.73),
        (T1, 67.19 + 11.41 * tall, -36.717, -7.19, 66.71, 0.091, 143.613),
    ]:
        aim = v([0.0, 0.0, 2.317])
        eye = aim - attitude(t)[:3, :3].T @ terra.direction(az, el) * distance
        keys.append((t, *eye, *aim, fov, bank, shift, 0.167))
    values = np.asarray(keys)
    return CubicSpline(values[:, 0], values[:, 1:], axis=0, bc_type="natural")


CHASE = tuple(arc_path(k) for k in (0, 1))


def orbit_pull(c):
    """The camera spline extends through 166.66 s for the next shot."""
    k = int(c.tall)
    c.type = 318.0 + int(c.t >= 164.395)
    p = CHASE[k](c.t)
    u = smooth(164.193, 166.397, c.t)
    shift_x = p[9] + k * (0.197 * (1.0 - smooth(163.457, 163.961, c.t)) - 0.28 * u)
    roll = p[7] - k * (11.11 - 7.11 * u)
    local_eye(
        c,
        p[:3],
        p[3:6],
        p[6] + (35.731 - 11.31 * u) * k,
        roll,
        iris=0.013 + 0.026 * u,
        shift=(shift_x, p[8]),
        near=0.057 + 0.21 * u,
    )


def pass_camera(c):
    lights(c)
    views = {"hermesglass": visor, "hullpass": glide, "pairburn": orbit_pull, "alpglow": orbit_pull}
    views[c.name](c)


cut_ab = (
    [
        Shot(T0, "hermesglass", orbital, pass_camera, 15, 0.31),
        Shot(161.77, "hullpass", orbital, pass_camera, 14, 0.373),
        Shot(162.91, "pairburn", orbital, pass_camera, 14, 0.393),
        Shot(164.395, "alpglow", orbital, pass_camera, 14, 0.393),
    ],
    T1,
)
