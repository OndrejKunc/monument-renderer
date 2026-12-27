"""Macro dolly on the sunshade of an orbital work suit. All local units are metres."""

from form import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from homeward import MIRROR
import terra
from edit import Shot

# Relative to the orbit, +Z in the work bay faces the night side of Earth.
# The scene, optical path and actual reflected rays all use this exact frame.
SIGHT = terra.direction(-1.3, -72.6)
R, U, B = axes(-SIGHT, 0.473 * rad)
BAY = I.copy()
BAY[:3, :3] = np.stack((-R, U, -B), axis=1)
BASE = BAY[:3, :3]
SHADE = 0.201
GATE = MIRROR
FACE = 169.595
PATCH = 170.77
END = 171.925


def geography(t):
    dt = t - GATE
    return (
        32.837 + 0.011 * dt,
        11.347 + 0.044 * dt,
        3180.0 + 5.0 * dt,
        26.37 - 0.049 * dt,
        -47.45 + 0.051 * dt,
        0.526,
        1.42,
        0.77,
    )


def local_sun(t):
    return BASE.T @ terra.direction(*geography(t)[3:5])


def stance(t):
    from evasuit_arms import AXIS_Y, AXIS_Z

    # In weightlessness a pull with both hands allows the pressure garment
    # to coast through a small arc. Its axis is exactly the centre of the
    # grab bar. The little counter-pressure at the end arrests the motion.
    arc = -3.11 * smooth(169.13, 170.73, t) + 0.536 * smooth(170.44, 171.86, t)
    return T(0, AXIS_Y, AXIS_Z) @ X(rad * arc) @ T(0, -AXIS_Y, -AXIS_Z)


def turn(t):
    # The locked neck bearing follows the horizon while the hands stay fixed.
    return Y(rad * (-8.46 + 12.7 * smooth(168.734, 170.74, t) + 0.573 * (t - 170.281)))


def on_ball(yaw, pitch):
    return (Y(yaw * rad) @ X(-pitch * rad))[:3, 2]


def optical_track(tall=False):
    k = int(tall)
    # seconds, azimuth, elevation, lens-to-centre distance, aim in suit space,
    # vertical field, bank, rack focus offset relative to suit core
    points = [
        (
            168.435,
            -24.193 + 8.77 * k,
            1.97 + 1.963 * k,
            0.241,
            0.0,
            0.0,
            0.0,
            29.03 + 16.9 * k,
            51.45 - 4.81 * k,
            -0.201,
        ),
        (
            168.708,
            -18.41 + 4.81 * k,
            1.27,
            0.268,
            0.0,
            0.0,
            0.0,
            30.73 + 15.37 * k,
            34.41 - 4.11 * k,
            -0.2005,
        ),
        (169.095, -3.27, 0.37, 0.373 + 0.067 * k, 0.0, -0.002, 0.0, 31.0 + 19.0 * k, 3.83, -0.197),
        (
            169.345,
            -2.91,
            -1.13,
            0.57 + 0.12 * k,
            0.0,
            -0.004,
            0.0,
            31.31 + 20.73 * k,
            -1.13,
            -0.164,
        ),
        (
            169.595,
            -1.73,
            -1.74,
            0.91 + 0.247 * k,
            -0.007,
            -0.048,
            0.0,
            31.74 + 19.0 * k,
            0.71,
            -0.147,
        ),
        (
            170.195,
            6.371,
            0.55,
            1.867 + 0.3 * k,
            -0.016,
            -0.301 + 0.103 * k,
            0.0,
            35.87 + 14.97 * k,
            3.141,
            -0.103,
        ),
        (
            170.771,
            14.37,
            3.17,
            1.937 + 0.419 * k,
            -0.024,
            -0.317 + 0.084 * k,
            0.0,
            37.31 + 14.41 * k,
            4.76,
            -0.123,
        ),
    ]
    p = np.asarray(points)
    cam = CubicSpline(p[:, 0], p[:, 1:], axis=0, bc_type="natural")
    distance = PchipInterpolator(p[:, 0], p[:, 3])
    return cam, distance


TRACKS = [optical_track(k) for k in (0, 1)]


def rig(t, tall=False):
    cam, dist = TRACKS[int(tall)]
    dt = t - GATE
    t -= dt * exp(-((dt / 0.144) ** 2)) * 0.945
    az, el, _, x, y, z, fov, roll, foc = cam(t)
    gap = float(dist(t))
    return on_ball(az, el) * gap, v([x, y, z]), float(fov), float(roll), gap + float(foc)


def patch_path(c):
    import evasuit

    m, w, h = evasuit.patch_frame()
    m = stance(c.t) @ m
    u = c.u
    k = int(c.tall)
    a = m[:3, 0]
    b = m[:3, 1]
    n = m[:3, 2]
    o = m[:3, 3]
    # Pull from a three-quarter view of the sleeve into an axial macro.
    # Rotate to the actual weft, so the twelve stars meet the twelve on the die.
    phase = mix(1.0 - (1.0 - u) ** 1.691, u, 0.277)
    x = mix(-0.631, 0.0, phase)
    d = mix(0.347 + 0.152 * k, 0.147 + 0.1164 * k, 0.249 * phase + 0.751 * u)
    eye = o + (n + a * x - b * mix(-0.071, 0.0, phase)) * d
    aim = o + a * mix(-0.061 + 0.014 * k, 0.0, phase) + b * mix(0.019, 0.0, phase)
    ax, ay, _ = axes(eye - aim)
    align = atan2(float(a @ ay), float(a @ ax)) / rad
    roll = mix(-3.13, align, phase)
    return eye, aim, mix(34.0 + 5.31 * k, 29.0, phase), roll, float(norm(eye - o)[0]) + 0.0029


def camera(c):
    t = c.t
    if t < PATCH:
        eye, aim, fov, roll, focus = rig(t, c.tall)
    else:
        eye, aim, fov, roll, focus = patch_path(c)
    iris = mix(0.00061, 0.0037, smooth(0.05, 0.46, focus)) + 0.00819 * smooth(0.5, 1.78, focus)
    right = BASE @ axes(eye - aim, roll * rad)[0]
    a, b, _ = axes(BASE @ (eye - aim))
    theta = atan2(float(right @ b), float(right @ a))
    c.camera(
        BASE @ eye, BASE @ aim, fov, theta / rad, aperture=iris, focus=focus, near=0.008, far=266.0
    )
    c.type = 328
    c.key = (1.351, 1.227, 1.173)
    c.sky = (0.013, 0.027, 0.063)
    c.horizon = (0.061, 0.127, 0.237)
    c.fog = (0.0, 0.0, 0.0)
    c.cloud = c.stars = c.sunSize = 0.0
    c.ambient = 0.241
    c.probe = (3, 0.217, 0.151)
    c.env = 0.187
    c.bloom = 0.527 + 0.521 * exp(-(((t - GATE) / 0.084) ** 2))
    c.exposure = 0.807
    c.contrast = 1.109
    c.warm = 0.061
    c.grit = 0.813
    c.lens_grade = 0.427
    c.blades = 2
    c.bounce = 0.377
    c.reflections = 0.269
    c.penumbra = 0.00471
    c.vignette = 0.87
    terra.orbit(c, *geography(t))
    c.aux[0] = (*BASE[:, 0], 481.0)
    c.aux[1] = (*BASE[:, 1], 0.0)
    c.aux[2] = (*BASE[:, 2], 0.0)
    c.aux[3] = (c.pulse, c.t - GATE, 0.0, 481.0)
    centre = BASE @ (aim if t >= PATCH else v((0.0, -0.17, 0.0)))
    c.shadow = (*tuple(centre), mix(0.374, 1.13, smooth(0.03, 0.81, focus)))
    c.lamp(0, BASE @ v((-0.957, 0.47, -0.776)), (4.19, 7.27, 13.18), 0.441)
    c.lamp(1, BASE @ v((0.814, 0.551, -0.471)), (7.624, 4.413, 1.697), 0.417)
    c.lamp(2, BASE @ v((0.18, -1.29, 0.817)), (0.101, 0.177, 0.449), 0.517)
    c.lamp(3, BASE @ v((-1.15, -0.41, 0.379)), (0.317, 0.497, 0.817), 0.611)
    c.shade(0, 0.271)
    c.shade(1, 0.379)
