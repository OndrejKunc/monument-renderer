"""Arc-length centreline, banking and independent wheel motion in SI units.
The grid and the passing sequence are separated by an editorial time cut.
"""

from space import *
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline

TRACK = 152.0
CUSP = 321.0
CURVE = pi * 0.486
BREAK = CUSP + CURVE * TRACK
GO = 88.665
LAP = 89.863
RADIUS = 0.3585
FRONT = 1.708
REAR = -1.873
AXLES = (FRONT, REAR)
TRACK_HALF = (0.839, 0.7995)
WIDTH = (0.318, 0.397)
DRIVERS = 5
SKIDS = ((-1.331, 0.0246), (-0.141, 0.0261), (0.963, 0.0307))


def blend(x, start, stop):
    r = np.clip((x - start) / (stop - start), 0.0, 1.0)
    return r * r * (3.0 - 2.0 * r)


def ease_join(x, center, width):
    # Integral of smoothstep. The constant-curvature sector starts with
    # zero steering rate and ends in a tangent of exactly CURVE radians.
    a = x - center + width * 0.5
    q = np.clip(a / width, 0.0, 1.0)
    return width * q**3 * (1.0 - 0.5 * q) + np.maximum(0.0, a - width)


def turn(u):
    return (ease_join(u, CUSP, 51.0) - ease_join(u, BREAK, 51.0)) / TRACK


def curvature(u):
    return (blend(u, CUSP - 25.5, CUSP + 25.5) - blend(u, BREAK - 25.5, BREAK + 25.5)) / TRACK


def altitude(u):
    return (
        3.73 * blend(u, 127.0, 363.0) - 5.31 * blend(u, 369.0, 593.0) + 3.1 * blend(u, 589.0, 821.0)
    )


def camber(u):
    return -0.049 * (blend(u, 278.0, 367.0) - blend(u, 527.0, 603.0))


@lru_cache(None)
def path():
    u = np.arange(-387.0, 938.0, 0.125)
    yaw = turn(u)
    x = cumulative_trapezoid(np.sin(yaw), u, initial=0)
    z = u[0] + cumulative_trapezoid(np.cos(yaw), u, initial=0)
    return CubicSpline(u, np.stack((x, altitude(u), z), axis=-1))


def ribbon_frame(u, x=0.0, y=0.0):
    u, x, y = np.broadcast_arrays(np.asarray(u), x, y)
    q = path()
    center = q(u)
    d = q(u, 1)
    right = unit(np.stack((d[..., 2], 0.0 * u, -d[..., 0]), axis=-1))
    tangent = unit(d)
    top = np.cross(tangent, right)
    b = camber(u)[..., None]
    right, normal = right * np.cos(b) + top * np.sin(b), top * np.cos(b) - right * np.sin(b)
    pos = center + x[..., None] * right + y[..., None] * normal
    return pos, right, normal, tangent


def spine(u, x=0.0, y=0.0):
    return ribbon_frame(u, x, y)[0], turn(np.asarray(u))


def basis(u, x=0.0, y=0.0):
    p, right, normal, tangent = ribbon_frame(u, x, y)
    m = np.empty((*p.shape[:-1], 4, 4), "f")
    m[..., :3, :] = np.stack((right, normal, tangent, p), axis=-1)
    m[..., 3, :] = (0.0, 0.0, 0.0, 1.0)
    return m


def grid_offset(i):
    # #26 starts on pole, ahead of the blue #12 at the camera origin.
    # Keep a 15.4 m pitch between rows and stagger each pair just enough
    # to leave the leader's front wing short of the checker at z=6.83 m.
    rank = 1 - i if i < 2 else i
    row, side = divmod(rank, 2)
    return (-2.706 if side else 2.706), (0.0 if side else 3.56) - 15.4 * row


def grid_pos(t, i):
    # Clutch take-up is integrated from rest. The wheel slip below is
    # additional travel at the rear contact patch, not forward translation.
    q = max(0.0, t - GO - (0.091, 0.143, 0.151, 0.117, 0.134)[i])
    x, u = grid_offset(i)
    return x, u + (7.54 - 0.173 * i) * q * q - 0.129 * q**3


def fast_pos(t, i):
    dt = t - LAP
    progress = (
        256.0 + 75.67 * dt - 11.82 * ease_join(dt, 0.831, 1.44) + 8.97 * ease_join(dt, 3.239, 1.44)
    )
    gap = (
        0.0,
        5.537 - 4.61 * dt + 0.71 * blend(dt, 1.47, 3.41),
        -11.71 - 2.67 * dt,
        -25.13 - 2.8 * dt,
        -31.44 - 3.54 * dt,
    )[i]
    b = blend(dt, 0.383, 3.733)
    lane = mix((-0.871, -4.126, 2.671, -1.46, 2.741)[i], (5.831, 0.843, 3.17, -0.37, 3.481)[i], b)
    lane -= 0.63 * blend(dt, 3.471, 4.631)
    return lane, progress + gap


def joint(u, x):
    # Three shallow transverse ridges in the approach to turn one.
    a = np.exp(-(((u - 276.7) / 1.491) ** 2))
    b = np.exp(-(((u - 281.2) / 1.681) ** 2))
    c = np.exp(-(((u - 285.8) / 1.237) ** 2))
    return (0.0186 * a + 0.0228 * b + 0.0199 * c) * np.exp(-(((x + 0.913) / 1.87) ** 2))


def road_state(t, i=0):
    return grid_pos(t, i) if t < LAP else fast_pos(t, i)


@lru_cache(None)
def flying_motion(i):
    """Integrate each rolling path, including the inside/outside differential.
    Rear wheels follow the vehicle heading and the two front steering angles
    follow the local tangents of the corresponding tyre trajectories.
    """
    t = np.linspace(LAP - 0.05, 94.0, 1024)
    lane, u = fast_pos(t, i)
    p, right, normal, forward = ribbon_frame(u, lane, 0.0)
    velocity = np.gradient(p, t, axis=0)
    speed = norm(velocity)[:, 0]
    projected = lambda a, b: np.sum(a * b, axis=1)
    slip = np.arctan2(projected(velocity, right), projected(velocity, forward))
    omega = np.gradient(turn(u) + slip, t)
    yaw = slip + np.arctan(REAR * omega / speed)
    across = right * np.cos(yaw[:, None]) - forward * np.sin(yaw[:, None])
    along = forward * np.cos(yaw[:, None]) + right * np.sin(yaw[:, None])
    table = [lane, u, yaw, speed, omega, np.gradient(speed, t)]
    for j, z in enumerate(AXLES):
        for side in (-1.0, 1.0):
            x = TRACK_HALF[j] * side
            pad = p + x * across + z * along
            du = (z * np.cos(yaw) - x * np.sin(yaw)) / (1.0 - lane * curvature(u))
            span = lane + x * np.cos(yaw) + z * np.sin(yaw) - 0.5 * curvature(u) * du**2
            # A local road height for each contact corrects the residual
            # pitch and roll error where the track starts to bank.
            road = ribbon_frame(u + du, span, 0.0)[0]
            rise = projected(road - pad, normal) + joint(u + du, span)
            d = np.gradient(pad, t, axis=0)
            dist = cumulative_trapezoid(norm(d)[:, 0], t, initial=0.0)
            steer = np.arctan2(projected(d, across), projected(d, along))
            table.extend((dist, steer, rise))
    return CubicSpline(t, np.stack(table, axis=1))


@lru_cache(40)
def telemetry(c, i):
    if c.t >= LAP:
        return flying_motion(i)(c.t)
    x, u = grid_pos(c.t, i)
    start = GO + (0.091, 0.143, 0.151, 0.117, 0.134)[i]
    dt = max(0.0, c.t - start)
    acceleration = (15.08 - 0.346 * i - 0.774 * dt) * smooth(0.0, 0.053, dt)
    slip = 0.173 * (1.0 - exp(-dt * 5.13)) ** 2
    distance = u - grid_offset(i)[1]
    row = [x, u, 0.0, dt * (15.08 - 0.346 * i - 0.387 * dt), 0.0, acceleration]
    for j in range(4):
        row.extend((distance + (slip if j >= 2 else 0.0), 0.0, 0.0))
    return row


@lru_cache(40)
def body_pose(c, i=0):
    x, u, a = telemetry(c, i)[:3]
    return basis(u, x, 0.0) @ Y(a)


def chassis(c, i=0):
    _, _, _, speed, omega, accel = telemetry(c, i)[:6]
    gain = min(1.0, speed / 68.0)
    ripple = gain * (0.00143 * sin(72.81 * c.t + 0.31 * i) + 0.00073 * sin(109.1 * c.t))
    if c.t >= LAP:
        x, u = telemetry(c, i)[:2]
        # The sprung mass follows the long-wave part of the track. The
        # dampers take up the sharp edge before that displacement reaches
        # the cockpit and skid plate.
        ripple += 0.0023 * exp(-(((u - 282.4) / 6.43) ** 2) - ((x + 0.913) / 1.94) ** 2)
    roll = 0.000201 * omega * speed
    squat = -0.000361 * accel + 0.000268 * gain * sin(58.1 * c.t)
    return T(y=-0.0091 * gain**2 + ripple) @ X(squat) @ Z(roll)


@lru_cache(40)
def suspension(c, i=0):
    base = chassis(c, i)
    if i or not 90.08 < c.t < 90.315:
        return base
    x, u, yaw = telemetry(c, i)[:3]
    height = 0.0
    for z, h in SKIDS:
        p = base @ v([0.0, h, z, 1.0])
        gap = joint(u + p[2], x + sin(yaw) * p[2]) - p[1]
        height = max(height, gap)
    return T(y=height) @ base


@lru_cache(100)
def steering(c, i, side, axle):
    slot = 6 + 3 * (2 * axle + int(side > 0))
    dist, angle, ride = telemetry(c, i)[slot : slot + 3]
    toe = angle if not axle else 0.0
    return T(side * TRACK_HALF[axle], RADIUS + ride, AXLES[axle]) @ Y(toe), dist


def mileage(c, i=0):
    return telemetry(c, i)[6]


def wheel_pose(c, i, side, axle):
    base, d = steering(c, i, side, axle)
    return base @ Z(-side * pi / 2.0) @ Y(side * (d / RADIUS + 0.344 * i + 0.63 * axle))
