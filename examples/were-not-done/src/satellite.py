"""AURORA. Release, unfolding, final tension, orbital reveal.

An original European observation platform and a second vehicle on a
nearby track. Local distances are metres. As with the panel deployment,
the sunrise is time-compressed. All shots share the same absolute pose.
The Terra pass owns the atlas, disk occultation and camera flare. Only
the reflections from the hardware are added in satcom_surface.wgsl.
"""

from edit import Shot
from satcom_instruments import tools, bus
from satcom_array import *
from satcom_partner import partner, location
import terra


HEIGHT_KM = 410.0
VIEW_AZ = 85.0
VIEW_EL = -29.0
BANK = 0.217
SUN_AZ = 104.0
T0 = 155.665
T1 = 160.13
REF = I.copy()
REF[:3, :3] = np.column_stack(axes(-terra.direction(VIEW_AZ, VIEW_EL), BANK))


def attitude(t):
    dt = t - 157.719
    return REF @ Y(0.017 * dt) @ X(-0.011 * dt) @ Z(-0.013 * dt)


def constellation(small=False):
    s = Scene(small)
    terra.install(s)
    s.under(s.group(lambda c: attitude(c.t)))
    bus(s)
    tools(s)
    wings(s)
    s.under(0)
    partner(s, attitude)
    return s


def track_eye(c, a, b, progress=None):
    # A local shot block is lifted into the same east-up-south frame used
    # by the Earth shader. The roll stays independent of body attitude.
    u = c.u if progress is None else progress
    eye, aim, fov, roll, iris = a
    end, goal, f2, r2, fstop = b
    p = attitude(c.t)[:3, :3]
    target = p @ mix(v(aim), v(goal), u)
    camera_world = p @ mix(v(eye), v(end), u)
    c.camera(
        camera_world,
        target,
        mix(fov, f2, u),
        mix(roll, r2, u),
        aperture=mix(iris, fstop, u),
        near=0.023,
        far=937.0,
    )


def align_frame(c, roll_deg):
    x, y, z = axes(c.eye - c.target)
    local = attitude(c.t)[:3, 0]
    c.roll = atan2(np.dot(local, y), np.dot(local, x)) + roll_deg * rad


def flight(c):
    k = int(c.tall)
    u = c.u
    t = c.t
    dt = t - T0
    phase = dt / (T1 - T0)
    c.type = 320.0
    c.key = (6.919, 5.839, 4.817)
    c.sky = (0.013, 0.027, 0.063)
    c.horizon = (0.061, 0.127, 0.237)
    c.fog = (0.0, 0.0, 0.0)
    c.cloud = 0.0
    c.stars = 0.0
    c.sunSize = 0.0
    c.ambient = 0.379
    c.probe = (3, 0.327, 0.137)
    c.env = 0.234
    c.bloom = 0.511
    c.exposure = 0.76
    c.contrast = 1.067
    c.warm = 0.061
    c.grit = 0.791
    c.lens_grade = 0.427
    c.blades = 2
    c.bounce = 0.377
    c.reflections = 0.329
    c.penumbra = 0.00471
    c.vignette = 0.83
    lat = 44.33 + 0.0174 * dt
    lon = 5.273 + 0.087 * dt
    elevation = terra.horizon(HEIGHT_KM) + 0.69 + 0.87 * phase
    terra.orbit(c, lat, lon, HEIGHT_KM, SUN_AZ, elevation, 0.796, 1.0, 1.0)
    c.aux[0] = (*attitude(t)[:3, 0], angle(t))
    c.aux[1] = (*attitude(t)[:3, 1], track(t))
    c.aux[2] = (*attitude(t)[:3, 2], phase)
    c.aux[3] = flex(angle(t))
    c.shadow = (0.0, 0.0, 0.0, 11.73)
    # Broad photographic fills retain the specular response of dark
    # incident surfaces when they are facing away from the rising Sun.
    rot = attitude(t)[:3, :3]
    c.lamp(0, rot @ v([4.711, 5.831, 8.231]), (117.0, 139.0, 174.0), 4.73, 0.0)
    c.lamp(1, rot @ v([-5.41, -4.917, 6.51]), (61.0, 87.0, 177.0), 3.941, 0.0)
    c.lamp(2, location(c) + rot @ v([4.73, 5.871, 7.23]), (139.0, 164.0, 224.0), 4.73, 0.0)
    c.shade(0, 0.271, (0.0, 0.0, 0.671), 5.31)
    if c.name == "aurora":
        c.type = 320.0
        c.shadow = (*tuple(rot @ v([0.793, 0.517, 0.737])), 2.691)
        # Pull along the captive pin to reveal the mission plate, then
        # hand the viewer's attention to the first separating leaves.
        if k:
            track_eye(
                c,
                ((2.741, 1.531, 3.164), (1.848, 1.019, 1.017), 47.854, -6.173, 0.00633),
                ((1.491, 0.417, 4.403), (0.74, 0.433, 1.147), 53.074, 6.71, 0.0173),
                u * (1.319 + 0.23 * u - 0.549 * u * u),
            )
        else:
            track_eye(
                c,
                ((2.319, 1.387, 2.093), (1.781, 0.966, 1.017), 30.571, -4.71, 0.00371),
                ((1.514, 0.476, 3.737), (0.811, 0.433, 1.127), 33.479, 6.173, 0.0171),
                u * (1.17 + 0.47 * u - 0.64 * u * u),
            )
    elif c.name == "unfurl":
        c.type = 321.0
        c.shadow = (0.0, 0.0, 0.0, 9.117)
        track_eye(
            c,
            (
                (6.713, -0.937, 5.017 + 1.317 * k),
                (1.171, 0.223, 0.341),
                40.17 + 26.31 * k,
                -11.47,
                0.041,
            ),
            (
                (5.471 + 1.343 * k, 10.171 + 1.177 * k, 5.713 + 1.031 * k),
                (0.917 + 0.677 * k, 0.117, 0.231),
                45.48 + 30.64 * k,
                12.41,
                0.054,
            ),
        )
        align_frame(c, mix(-11.47 - 12.31 * k, 12.41 - 57.63 * k, u))
        c.shift = (-0.073 * u, 0.0)
    elif c.name == "skimming":
        c.type = 322.0
        track_eye(
            c,
            (
                (-7.137, 0.217, 4.471 + 1.217 * k),
                (-4.361, 0.611, 0.321),
                32.31 + 23.17 * k,
                11.47,
                0.021,
            ),
            (
                (-2.913, 1.147, 7.611 + 1.331 * k),
                (-0.713, 0.737, 0.277),
                35.31 + 21.77 * k,
                -3.17,
                0.0213,
            ),
        )
        align_frame(c, mix(11.17 - 27.417 * k, -8.71 - 17.71 * k, u))
    else:
        c.type = 323.0
        track_eye(
            c,
            (
                (-4.733 - 0.543 * k, 0.83 - 0.066 * k, 13.371 - 0.731 * k),
                (0.0, 0.137, 0.041),
                44.04 + 35.68 * k,
                -17.47,
                0.057,
            ),
            (
                (-2.917 - 1.971 * k, -0.357, 19.171 + 0.163 * k),
                (0.0, 0.47, 0.0),
                38.747 + 29.58 * k,
                -13.37,
                0.047,
            ),
        )
        align_frame(c, mix(-17.317 - 39.683 * k, -16.71 - 37.03 * k, u))
        c.shift = (0.049 - 0.023 * u, 0.0)


cut_aa = (
    [
        Shot(T0, "aurora", constellation, flight, 14, 0.243),
        Shot(156.305, "unfurl", constellation, flight, 13, 0.414),
        Shot(157.47, "skimming", constellation, flight, 14, 0.393),
        Shot(158.57, "relay", constellation, flight, 15, 0.381),
    ],
    T1,
)
