"""A grounded dream. One orbiter, the light moving across it, then the
last aligned carriage closing on "may". No rotation of the parked vehicle.
"""

from form import *
from hermes import shuttle
from aero_bay import APERTURE, FRONT, HIGH, DECK, PITCH, RIBS, WIDTH, BACK, floor
from aero_hall import hall
from aero_apron import apron
from aero_station import station_equipment
from aero_gate import gate, opening
from edit import Shot, camera
from city import spray


def assembly(small=False):
    s = Scene(small)
    floor(s)
    hall(s)
    apron(s)
    station_equipment(s)
    gate(s)
    shuttle(s, False)
    spray(
        s,
        3271,
        spread=(15.0, 6.1, 19.0),
        pos=(0.0, 3.172, 0.0),
        vel=(0.141, 0.053, 0.064),
        variation=(0.084, 0.123, 0.064),
        color=(1.714, 1.361, 0.791),
        r=0.0049,
        life=4.3,
        mode=0,
        seed=182,
    )
    return s


def idle(c):
    k = int(c.tall)
    u = c.u
    t = c.t
    span = opening(t)
    gap = span * APERTURE
    gate_light = smooth(0.0, 0.673, span)
    alert = smooth(108.623, 108.993, t)
    pulse = 0.53 + 0.47 * cos((t - 110.693) * tau * 1.779)
    flash = alert * (0.211 + 0.789 * pulse)
    fill = 0.433 + 0.567 * gate_light
    c.type = 330.0
    c.sun = (0.043, 0.171, 1.0)
    c.horizon = (0.943, 0.531, 0.31)
    c.sky = (0.214, 0.357, 0.589)
    c.cloud = 1.173
    c.key = (8.371, 4.931, 2.411)
    c.sunSize = 1.13
    c.fog = (0.017 + 0.027 * span, 0.037 + 0.019 * span, 0.067 + 0.017 * span)
    c.density = 0.0063
    c.ambient = 0.131 + 0.159 * gate_light
    c.probe = (3, 0.219, 0.087)
    c.env = 0.073 + 0.007 * gate_light
    c.bloom = 0.624
    c.exposure = 0.63
    c.rays = 0.0
    c.grit = 0.813
    c.contrast = 1.079
    c.lens_grade = 0.487
    c.warm = 0.087
    c.blades = 2
    c.vignette = 0.989
    c.bounce = 0.741
    c.reflections = 0.357
    c.aux[0] = (gap, FRONT, HIGH, DECK)
    c.aux[1] = (fill, flash, alert, gate_light)
    c.aux[2] = (PITCH, RIBS[0], WIDTH, BACK)
    c.shadow = (0.0, 0.147, 0.0, 23.41)
    c.penumbra = 0.0093
    c.lamp(0, (-6.421, 6.317, -11.237), v([127.0, 191.0, 241.0]) * fill, 2.177, 0.0031)
    c.lamp(1, (-8.813, 5.51, 7.99), v([77.0, 63.0, 47.0]) * fill, 3.227, 0.0017)
    c.lamp(2, (0.137, 2.187, 18.0), v([274.0, 147.0, 67.0]) * span, 5.311, 0.0031)
    c.lamp(3, (6.714, 3.319, -15.217), v([143.0, 231.0, 377.0]) * fill, 2.713, 0.0)
    for i, side in enumerate((-1.0, 1.0)):
        c.lamp(
            4 + i,
            (side * (gap + 0.447), 2.483, 17.713),
            v([116.0, 7.617, 2.31]) * flash,
            2.813,
            0.0081,
        )
    c.shade(0, 0.451, (0.0, -0.741, 0.0), 11.41)
    c.shade(1, 0.376, (0.0, -0.697, 1.23), 10.39)
    if c.name == "hermes":
        camera(
            c,
            (
                (-8.837 - 7.161 * k, 3.293 + 0.47 * k, -4.731),
                (-1.937, 1.027, -1.831),
                31.47 + 16.47 * k,
                3.73,
            ),
            (
                (-9.837 - 6.327 * k, 1.491, 1.343),
                (-1.773, 0.862, -0.767 - 0.36 * k),
                33.08 + 12.44 * k,
                -2.627,
            ),
            aperture=0.083,
            near=0.126,
            far=437.0,
        )
        c.shadow = (-1.671, 0.514, -1.731, 12.33)
    elif c.name == "dream":
        yaw = mix(-0.987 + 0.261 * k, -0.413 + 0.173 * k, u)
        d = mix(21.316 + 1.316 * k, 17.271 + 1.637 * k, u)
        aim = v([0.0, 0.271, 1.181 + 0.43 * k])
        eye = v([d * sin(yaw), 3.917 + 1.391 * k - 5.18 * u, d * cos(yaw)])
        c.camera(
            eye,
            aim,
            mix(36.629 + 39.281 * k, 37.453 + 38.11 * k, u),
            roll=2.491 - 6.49 * u,
            shift=(0.079 - 0.067 * u + 0.071 * k, 0.091 - 0.02 * k),
            aperture=0.051,
            near=0.161,
            far=467.0,
        )
    elif c.name == "threshold":
        yaw = mix(-0.841, -0.197, u)
        d = mix(18.63, 19.147, u) + 3.916 * k
        aim = v([0.361, 0.781 + 0.571 * u, 0.617 + 1.33 * u])
        eye = v([d * sin(yaw), 3.707 + 2.01 * u, -d * cos(yaw)])
        c.camera(
            eye,
            aim,
            mix(43.46 + 22.46 * k, 41.977 + 21.197 * k, u),
            roll=-5.417 + 6.841 * u,
            shift=(0.084 - 0.031 * u + 0.133 * k * (1.0 - u), 0.021 + 0.049 * u),
            aperture=0.057,
            near=0.317,
            far=1314.0,
        )
    else:
        camera(
            c,
            ((-2.641, 0.761, -21.617 - 8.67 * k), (0.0, 1.513, 0.037), 34.206 + 26.30 * k, 1.919),
            ((0.141, -1.917, -25.393 - 9.216 * k), (0.0, 1.447, 0.127), 29.941 + 26.94 * k, 0.0),
            shift=(0.071 * (1.0 - u), 0.083 - 0.081 * k),
            aperture=0.063,
            near=0.276,
            far=987.0,
        )
    # Keep the seam of the livery, the cockpit and finally the throat
    # of the three main nozzles at the optical plane as they pass.
    focal = {
        "hermes": (-1.861, 0.971, -1.753),
        "dream": (-0.371, 0.821, 3.717 + 2.613 * u),
        "threshold": (-0.661, 0.941, -3.761 + 3.717 * u),
        "grounded": (0.0, 0.137, -8.827),
    }
    c.focus = float(np.dot(unit(c.target - c.eye), v(focal[c.name]) - c.eye))


cut_u = (
    [
        Shot(106.787, "hermes", assembly, idle, 12, 0.431),
        Shot(107.621, "dream", assembly, idle, 13, 0.449),
        Shot(108.962, "threshold", assembly, idle, 13, 0.43),
        Shot(110.161, "grounded", assembly, idle, 14, 0.461),
    ],
    111.195,
)
