"""One starting grid and a flying lap. Arc length drives the track, camera and wheels."""

from city import *
from grandprix import *
from edit import *
from functools import partial
from apex_drive import *
from apex_paddock import *
from apex_gantry import bridge
from apex_wheels import rolling_load


def layout(s, lo, hi):
    roadbed(s, lo, hi)
    forest(s, lo, hi)
    if lo <= 0.0:
        tribune(s, -72.0, 129.0, -1)
        pits(s, -78.0, 26)
        bridge(s, 12.33, True)
        bridge(s, 153.0)
    else:
        tribune(s, 162.0, 334.0, -1)
        tribune(s, 372.0, 513.0, -1)
        pits(s, 179.0, 16)
        bridge(s, 338.0)
        bridge(s, 596.0)


def race(small=False, fly=False, probe=False):
    s = Scene(small)
    if not fly:
        layout(s, -132.0, 243.0)
    else:
        layout(s, 86.0, 779.0)
    for j in range(DRIVERS):
        s.under(s.group(lambda c, j=j: body_pose(c, j), 0))
        vehicle(s, j, probe)
        s.under(0)
    rolling_load(s)
    if fly:
        from apex_skids import skid

        skid(s)
    if not fly and not probe:
        from apex_probe import visor

        s.atlas = visor()
    return s


def grid(c):
    k = int(c.tall)
    evening(c, 0.042)
    c.cloud = 0.681
    c.sky = (0.046, 0.151, 0.381)
    c.horizon = (0.851, 0.711, 0.523)
    c.density = 0.000913
    c.fog = (0.347, 0.399, 0.498)
    c.sun = (-0.351, 0.371, -1.0)
    c.key = (10.771, 7.017, 3.911)
    c.env = 0.763
    c.exposure = 0.493
    c.bloom = 0.84
    c.contrast = 1.147
    c.rays = 0.137
    c.ambient = 0.837
    c.sunSize = 1.27
    c.lens_grade = 0.171
    m = body_pose(c)
    position = m[:3, 3]
    car = lambda x: m[:3, :3] @ v(x) + position
    arm = lambda a, b: mix(v(a), v(b), c.u)
    c.shadow = (*car((0.0, 0.577, 0.43)), 7.3)
    c.type = 190.0
    data = telemetry(c, 0)
    c.aux[0] = (data[3], data[4], data[5], float(c.t < LAP))
    c.aux[4] = (
        *position,
        {"helmet": 1.0, "pass": 2.0, "torque": 3.0, "dash": 4.0}.get(c.name, 0.0),
    )
    c.aux[5, :3] = m[:3, 2]
    c.probe = (4, 0.731, 0.278)
    c.penumbra = 0.0076
    c.reflections = 0.119
    c.bounce = 0.683
    for j in range(3):
        b = body_pose(c, j)
        c.aux[j + 1] = [b[0, 3], b[2, 3], b[0, 0], b[0, 2]]
    if c.name == "lights":
        camera(
            c,
            (
                (-1.171 + 0.47 * k, 4.137, 3.617 - 4.91 * k),
                (-0.117, 6.127 + 0.11 * k, 11.67),
                29.63 + 12.37 * k,
                -3.761,
            ),
            (
                (0.283, 5.07, 4.416 - 3.54 * k),
                (0.057, 6.179 + 0.222 * k, 11.67),
                33.01 + 13.0 * k,
                0.767,
            ),
            aperture=0.049,
            near=0.236,
        )
        c.shadow = (0.0, 5.7, 12.0, 3.041)
        c.bloom = 0.979
        c.exposure = 0.421
        for i in range(5):
            c.lamp(
                i,
                ((2 - i) * 0.883, 5.67, 11.101),
                v([0.861, 0.005, 0.001]) * smooth(86.97 + i * 0.281, 86.99 + i * 0.281, c.t),
                0.311,
                0.018,
            )
    elif c.name == "helmet":
        camera(
            c,
            (
                car((0.206, 0.971, 0.444 + 0.041 * k)),
                car((0.027 + 0.033 * k, 0.834, 0.053)),
                37.0 + 16 * k,
                -5.3,
            ),
            (
                car((0.06, 0.857, 0.166 + 0.019 * k)),
                car((0.025 + 0.011 * k, 0.843, 0.057)),
                24.0 + 11 * k,
                0.4,
            ),
            u=1.61 * c.u - 0.61 * c.u * c.u,
            aperture=0.0013,
            near=0.011,
        )
        c.shadow = (*car((0.0, 0.647, 0.0)), 2.763)
        c.probe = (4, 0.561, 0.188)
        c.bloom = 0.814
        c.contrast = 1.09
    elif c.name == "torque":
        if k:
            c.camera(
                (-4.473, 0.36, -3.986),
                car(arm((-0.681, 0.381, -1.876), (0.119, 0.439, -1.741))),
                41.1 + 11.31 * c.u,
                -4.331 + 5.73 * c.u,
                aperture=0.016,
                near=0.071,
            )
        else:
            c.camera(
                (-4.34, 0.281, -3.114),
                car(arm((-0.669, 0.429, -1.796), (-0.151, 0.411, -1.51))),
                31.7 + 3.0 * c.u,
                -3.63 + 4.0 * c.u,
                aperture=0.013,
                near=0.071,
            )
        c.shadow = (*car((0.0, 0.368, -1.21)), 4.291)
    elif c.name == "dash":
        if k:
            camera(
                c,
                (car((-3.741, 0.617, 7.416)), car((0.244, 0.391, 1.321)), 48.47, 4.413),
                (car((-0.941, 0.711, 8.231)), car((0.049, 0.416, 0.981)), 42.11, -3.79),
                aperture=0.019,
                near=0.054,
            )
        else:
            camera(
                c,
                (car((-3.741, 0.617, 4.745)), car((0.174, 0.391, 0.967)), 31.7, 4.413),
                (car((-1.219, 0.617, 6.693)), car((0.211, 0.416, 0.673)), 23.7, -4.41),
                aperture=0.019,
                near=0.054,
            )
    elif c.name == "pass":
        if k:
            # The vertical chase rises to see over the rear wing, then
            # pivots to leave space for the car on the outside of the bend.
            c.camera(
                car(arm((-0.241, 1.297, -7.411), (-1.831, 3.181, -11.731))),
                car(arm((-0.147, 0.511, 0.367), (-1.484, 0.319, 0.17))),
                51.37 + 5.691 * c.u,
                mix(-7.3, 6.79, c.u),
                aperture=0.021,
                near=0.075,
            )
        else:
            c.camera(
                car(arm((0.114, 0.497, -5.491), (-1.621, 0.881, -8.631))),
                car(arm((-0.943, 0.571, 0.13), (-1.674, 0.37, 0.11))),
                35.9,
                mix(-3.79, 4.16, c.u),
                aperture=0.017,
                near=0.075,
            )
        c.focus *= 0.821 + 0.151 * c.u
        c.shadow = (*car((-1.4, 0.611, 2.1)), 10.63)
    elif c.name == "draft":
        if k:
            c.camera(
                car(arm((3.071, 1.171, 8.591), (0.721, 0.417, 9.119))),
                car(arm((-0.291, 0.413, 1.461), (-0.271, 0.419, 0.611))),
                39.19 - 2.719 * c.u,
                mix(-6.31, 1.21, c.u),
                aperture=0.014,
                near=0.075,
            )
        else:
            c.camera(
                car(arm((3.317, 0.571, 6.311), (0.943, 0.417, 6.714))),
                car(arm((-0.681, 0.543, 0.27), (-0.473, 0.471, 0.131))),
                24.71 - 2.31 * c.u,
                mix(-6.31, 1.21, c.u),
                aperture=0.014,
                near=0.075,
            )
        c.shadow = (*car((-0.814, 0.611, -1.097)), 9.861)
    elif c.name == "bend":
        if k:
            c.camera(
                car(arm((-6.831, 22.4, -4.37), (-1.316, 23.431, 8.741))),
                car(arm((-2.337, 0.4, -2.671), (-2.024, 0.36, -4.661))),
                49.13,
                roll=-14.0 + 27.0 * c.u,
                aperture=0.048,
                near=0.197,
            )
        else:
            c.camera(
                car(arm((-12.71, 14.4, -7.08), (-5.41, 21.19, 7.143))),
                car(arm((-1.634, 0.4, -1.413), (-2.143, 0.36, -4.119))),
                35.96,
                roll=9.0 - 23.0 * c.u,
                aperture=0.048,
                near=0.197,
            )
        c.shadow = (*car((-0.0, 0.571, -3.41)), 19.0)
    elif c.name == "hub":
        r = 1.0 - c.u
        # Bring the lens inside the painted kerb. Alternating red and white
        # blocks swept through a quarter of the portrait frame every two frames.
        # Hold the driver in the opening angle and keep the original optical
        # axis on the axle at the cut into the wafer or the fan.
        across, rise, along, aim = (
            (0.424, 0.366, 1.048, 0.076) if k else (0.896, 0.415, 0.698, 0.057)
        )
        c.camera(
            car((1.809 + 0.261 * k + across * r, 0.37 + rise * r, 1.712 + along * r * r)),
            car((0.997, 0.361 + aim * r, 1.708)),
            37.6 + 7.61 * c.u + 18.0 * k,
            roll=-6.7 * r,
            near=0.039,
            aperture=0.0081,
        )
        c.shadow = (*car((0.994, 0.367, 1.711)), 2.641)


flying = partial(race, fly=True)
cut_q = (
    [
        Shot(86.955, "lights", race, grid, 10),
        Shot(87.822, "helmet", race, grid, 12),
        Shot(88.773, "torque", race, grid, 13),
        Shot(89.28, "dash", race, grid, 13),
        Shot(LAP, "pass", flying, grid, 14, 0.371),
        Shot(91.013, "draft", flying, grid, 15, 0.381),
        Shot(92.19, "bend", flying, grid, 14, 0.443),
        Shot(93.353, "hub", flying, grid, 17, 0.284),
    ],
    93.94,
)
