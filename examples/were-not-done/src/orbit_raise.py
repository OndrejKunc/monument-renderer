"""Second and third staging shots. Origin rides on the centre engine.
The elliptical cut moves us past Max-Q, then past burnout of the solids.
"""

from edit import Shot, camera
from carrier import *
import ignition, terra


def separation(small=False):
    s = Scene(small)
    terra.install(s)
    loadout(s, True)
    return s


def ride(c):
    k = int(c.tall)
    u = c.u
    t = c.t
    cut = c.name == "castoff"
    c.type = 310 + int(cut)
    if cut:
        eye = mix(v((-20.191, 2.351, 60.87)), v((17.876, 25.89, 76.32)), u)
        aim = mix(v((12.616, 5.738, 0.0)), v((20.069, 9.79, 0.0)), u)
        eye += v((1.141, 0.61, 0.387)) * sin(pi * u)
        aim += v((0.947, 0.713, 0.0)) * sin(pi * u)
        fov = 45.4 + 21.77 * k + 2.921 * k * u + sin(pi * u)
        roll = 4.47 - 5.533 * u + (-53.421 + 6.368 * u) * k
    else:
        eye = mix(v((-14.77, -8.32, 42.57)), v((11.68, 29.52, 93.31)), u)
        aim = mix(v((5.71, 10.36, 0.0)), v((15.826, 19.713, 0.0)), u)
        eye += v((-1.982, 0.68, -2.613)) * sin(pi * u)
        aim += v((0.398, 1.482, 0.0)) * sin(pi * u)
        fov = 52.347 - 9.839 * u + 3.379 * sin(pi * u) + k * (15.88 + 1.991 * u)
        roll = 1.09 + 5.183 * u - (29.931 + 8.53 * u) * k
    c.camera(eye, aim, fov, roll, near=0.8, far=2623.0, aperture=0.044)
    c.key = (5.31, 3.51, 2.29)
    c.sky = (0.103, 0.241, 0.439)
    c.horizon = (0.515, 0.461, 0.383)
    c.fog = (0.51, 0.472, 0.441)
    c.exposure = 0.94
    c.env = 0.581
    c.shadow = (*(launch_pose(t)[:3, 1] * 29.131), 43.614)
    c.probe = (4, 0.44, 0.17)
    c.bloom = 0.681
    c.warm = 0.131
    c.penumbra = 0.00611
    terra.orbit(
        c, lat=5.1, lon=-52.2 + (t - AIR_SHOT) * 0.047, height=orbit_h(t), sun_az=97.0, sun_el=-3.2
    )
    ignition.light(prime_fx(c))


cut_zb = (
    [
        Shot(AIR_SHOT, "stratosphere", separation, ride, 14, 0.371),
        Shot(JETTISON_SHOT, "castoff", separation, ride, 14, 0.387),
    ],
    155.665,
)
