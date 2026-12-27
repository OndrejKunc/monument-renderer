"""Short-lived hot fragments where the titanium plate passes over a joint."""

from form import *
from apex_drive import *


def strikes():
    # The sampling rate here is independent of shutter sampling. Release
    # energy follows lost clearance and emission occurs at the actual joint.
    rows = []
    for sec in np.arange(90.081, 90.315, 0.000281):
        f = Frame(sec, 0.0, 1.0)
        data = telemetry(f, 0)
        x, u, yaw = data[:3]
        body = chassis(f)
        for z, h in SKIDS:
            p = body @ v([0.0, h, z, 1.0])
            u0 = u + p[2]
            x0 = x + sin(yaw) * p[2]
            overlap = joint(u0, x0) - p[1]
            if overlap > 0.0:
                rows.append([sec, u0, x0, data[3], overlap])
    return np.asarray(rows)


def skid(s, count=336):
    records = strikes()
    if not len(records):
        return
    rng = np.random.default_rng(128312)
    weights = records[:, 4] ** 0.5
    index = rng.choice(len(records), count, p=weights / weights.sum())
    born, u, x, speed, energy = records[index].T
    x += rng.uniform(-0.109, 0.109, count)
    height = joint(u, x)
    position, right, normal, forward = ribbon_frame(u, x, height + 0.0021)
    hot = rng.uniform(0.276, 1.0, count)
    radius = rng.uniform(0.00091, 0.0023, count) * (0.697 + 0.671 * hot)
    side = rng.normal(0.0, 4.918, count)
    lift = rng.uniform(0.41, 2.77, count) * (0.431 + 0.647 * hot)
    drift = rng.uniform(0.041, 0.61, count) * speed
    drag = rng.uniform(3.84, 8.71, count)
    velocity = side[:, None] * right + drift[:, None] * forward
    lifetime = 0.03 + 0.147 * hot
    air = rng.uniform(0.017, 0.041, count)
    # Deflected fragments scatter clear of the underfloor lip. Their
    # tangent changes with air drag and the first bounce at the surface.
    s.add(
        drum(5, 0),
        series(np.tile([0.0, -33.0, 0.0], (count, 1)), 0.001),
        mat("fff033", 0.0, 0.88, 0.0, 0.0, 199),
    )
    slots = None

    def move(c, b, base):
        nonlocal slots
        if slots is None:
            slots = np.flatnonzero(base[:, 5, 3] == 199.0)
        b[slots, :4] = base[slots, :4]
        if c.t < born.min() or c.t > born.max() + 0.201:
            return
        dt = c.t - born
        ok = (dt > 0.0) & (dt < lifetime)
        if not ok.any():
            return
        idx = slots[ok]
        t = dt[ok]
        k = drag[ok]
        v0 = lift[ok]
        drop = (1.0 - np.exp(-k * t)) / k
        height = v0 * drop - 4.905 * t * t
        dy = v0 * np.exp(-k * t) - 9.81 * t
        bounce = height < 0.0
        height = np.where(bounce, -0.31 * height, height)
        dy = np.where(bounce, -0.31 * dy, dy)
        p = position[ok] + velocity[ok] * drop[:, None] + normal[ok] * height[:, None]
        d = velocity[ok] * np.exp(-k * t)[:, None] + normal[ok] * dy[:, None]
        a = p - d * (0.00037 + air[ok, None] * 0.013)
        b[idx, :4] = bar(a, p, radius[ok]).transpose(0, 2, 1)
        b[idx, 6, 0] = t / lifetime[ok]
        b[idx, 6, 1] = hot[ok]

    s.events.append(move)
