"""Confetti cannons, stage fountains, roof salvos and a single closing flare."""

from choral_stage import *
from etoile_pyro import fireflower
from embers import spray

# Shared final projection with the contact point of the next weld.
MATCH = v([1.41324, 61.0, 17.822731])
BURST = 134.813
SHOTS = (129.617, 131.091, 132.871, 133.917)
SKY = (
    (-71.1, 64.7, -71.1, 130.417, 23.1),
    (-39.3, 73.7, -81.4, 130.747, 27.7),
    (10.3, 66.1, -74.7, 130.917, 21.3),
    (-99.7, 53.1, -31.7, 131.101, 23.7),
    (61.3, 63.7, -83.3, 131.171, 24.7),
    (-19.7, 71.7, -84.7, 131.611, 31.9),
    (91.7, 61.3, -32.1, 131.713, 19.7),
    (27.7, 64.7, -57.7, 130.513, 20.7),
    (73.71, 83.7, -58.3, 130.771, 25.3),
)
APERTURES = tuple(
    (x, k * 36.031) for x in (-31.917, -23.17, -7.137, 7.137, 23.17, 31.917) for k in (-1, 1)
)


def paper(s):
    # A separate line of compressed-air cannons. Bore, folded paper and
    # burst velocity all share this coordinate system.
    rng = np.random.default_rng(128117)
    frames = []
    pieces = []
    dyes = []
    motion = []
    for j, (x, z) in enumerate(APERTURES):
        aim = unit(v([-0.137 * np.sign(x), 1.0, -0.471 * np.sign(z)]))
        origin = v([x, 0.531, z])
        frames.append(bar(origin - 0.417 * aim, origin + 0.317 * aim, 0.171))
        start = origin + 0.331 * aim
        for t in (129.657, 131.061, 132.793):
            n = 411 if t < 132.0 else 297
            birth = t + rng.uniform(0.0, 0.317, n) + 0.071 * (j % 3)
            m = series(start + rng.uniform(-0.041, 0.041, (n, 3)))
            rate = aim * rng.uniform(22.73, 29.411, (n, 1)) + rng.normal(
                0.0, [1.937, 1.017, 1.071], (n, 3)
            )
            field = rng.random(n)
            palette = v([mat(x)[:3] for x in ("ffe7b9", "ffb737", "d9831f", "d4e7ff", "315cc4")])
            index = np.digitize(field, [0.177, 0.517, 0.71, 0.917])
            paint = v([mat("e4ac59", 0.713, 0.297, 0.0, 0.017, 363)]).repeat(n, axis=0)
            paint[:, :3] = palette[index]
            paint[:, 8] = birth
            paint[:, 9] = rng.uniform(0.0, tau, n)
            paint[:, 10] = rng.uniform(4.713, 12.137, n)
            paint[:, 11] = rng.uniform(0.023, 0.071, n)
            extra = np.c_[rate, paint[:, 11] * rng.uniform(1.671, 3.717, n)]
            pieces.append(m)
            dyes.append(paint)
            motion.append(extra)
    s.add(drum(11, 0.031), v(frames), FACIA)
    s.add(drum(11, 0.0), v(frames) @ T(y=0.497) @ S(0.937, 0.037, 0.937), SHADOW)
    s.add(panel(2, 4), np.vstack(pieces), np.vstack(dyes), extra=np.vstack(motion))


def jets(s):
    rng = np.random.default_rng(7391)
    for k, t in enumerate(SHOTS):
        for j, (x, z) in enumerate(JETS):
            ix = j // 2 - 4
            if k in (0, 1) and z > 0:
                continue
            if k == 1 and ix % 2:
                continue
            if k == 2 and ix % 2 == 0 and z > 0:
                continue
            if k == 3 and ix % 2:
                continue
            start = t + abs(ix) * 0.027
            origin = v([x, 0.653, z])
            direction = np.sign(x) * (0.731 + 0.841 * abs(ix))
            n = (151, 263, 331, 267)[k]
            height = (17.93, 19.71, 23.17, 21.317)[k]
            colour = v([39.31, 18.171, 3.31]) if (ix + k) % 3 else v([31.17, 27.0, 19.71])
            # The central lances are tighter. Outer lances fan toward
            # the open service lane with a controlled transverse spread.
            q = spray(
                s,
                n,
                at=start,
                pos=origin,
                spread=(0.037, 0.041, 0.037),
                variation=(0.0, 0.0, 0.0),
                g=(0.397, -13.731, -0.419),
                color=colour,
                r=0.061,
                life=1.317,
                mode=3,
                seed=691 + 17 * j + k * 377,
                span=0.319,
            )
            q[:, 4] = direction + rng.normal(0.0, 1.17, n)
            q[:, 5] = height * rng.uniform(0.571, 1.131, n)
            q[:, 6] = np.sign(z) * rng.uniform(-0.397, 1.173, n)
            q[:, 11] = np.clip(q[:, 11], 0.017, 0.087)
            q[:, 7] = np.minimum(q[:, 7], 0.117 * q[:, 5])
            q[: n // 4, 5] *= 0.473
            q[: n // 4, 7] *= 0.457
            # Persistent very fine incandescent heads at the centre.
            a = 13
            b = 17
            tau0 = rng.uniform(0.0, 0.417, (a, 1))
            times = np.repeat(tau0, b, axis=1) + np.linspace(0.0, 0.211, b)[None]
            intensity = np.linspace(1.0, 0.181, b) ** 1.37
            head = spray(
                s,
                a * b,
                at=start,
                pos=origin,
                spread=(0.013, 0.017, 0.013),
                variation=(0.0, 0.0, 0.0),
                g=(0.397, -13.731, -0.419),
                color=colour,
                r=0.037,
                life=1.237,
                mode=3,
                seed=97 + 11 * j + 317 * k,
                span=0.211,
            )
            velocity = np.c_[
                direction + rng.normal(0.0, 1.11, a),
                rng.uniform(0.811, 1.071, a) * height,
                rng.uniform(-0.177, 0.331, a) * np.sign(z),
            ]
            head[:, 3] = start + times.ravel()
            head[:, 4:7] = np.repeat(velocity, b, axis=0)
            head[:, 7] = np.repeat(rng.uniform(0.711, 1.39, a), b)
            head[:, 8:11] *= np.tile(intensity, a)[:, None]
            head[:, 11] = np.clip(head[:, 11], 0.027, 0.049)


def close_flash(s):
    # A low comet originates just above the inner roof edge. Aim its burst
    # in the clear central opening so that the cameras see the same point.
    rng = np.random.default_rng(4437)
    origin = v([-11.67, 42.791, 75.417])
    run = 1.373
    g = v([0.0, -9.81, 0.0])
    velocity = (MATCH - origin - 0.5 * g * run * run) / run
    q = spray(
        s,
        21,
        at=BURST - run,
        pos=origin,
        spread=(0.041, 0.031, 0.047),
        vel=velocity,
        variation=(0.011, 0.013, 0.011),
        g=g,
        color=(6.71, 3.31, 0.731),
        r=0.053,
        life=run,
        mode=3,
        seed=117,
        span=0.037,
    )
    q[:, 7] = run + 0.013
    # Fragments drop away as the comet crosses the flight path.
    n = 691
    a = rng.uniform(0.0, run, n)
    trace = spray(
        s, n, at=BURST - run, mode=3, r=0.041, life=0.471, color=(31.31, 13.417, 1.37), seed=897
    )
    trace[:, 3] = BURST - run + a
    trace[:, :3] = origin + a[:, None] * (velocity + 0.5 * a[:, None] * g)
    trace[:, 4:7] = (
        rng.normal(0.0, [0.731, 1.97, 0.931], (n, 3)) + (velocity + a[:, None] * g) * 0.131
    )
    trace[:, 12:15] = g
    # Bias the fan toward camera-left to continue the next motion.
    n = 237
    angle = rng.normal(-0.571, 1.071, n)
    speed = rng.uniform(19.73, 117.31, n)
    q = spray(
        s,
        n,
        at=BURST,
        pos=MATCH,
        spread=(0.039, 0.039, 0.037),
        g=g,
        color=(61.71, 24.37, 3.93),
        r=0.093,
        life=0.713,
        mode=3,
        seed=371,
        span=0.063,
    )
    q[:, 4] = speed * np.sin(angle)
    q[:, 5] = speed * np.cos(angle) * 0.411
    q[:, 6] = -speed * np.cos(angle) * 0.937
    q[:, 11] = np.clip(q[:, 11], 0.037, 0.113)
    # Narrow tracers persist in the direction of the faster grains.
    active = np.where(speed > 67.0)[0][::2]
    n = 13
    follow = np.repeat(q[active], n, axis=0)
    delay = np.tile(np.linspace(0.0, 0.051, n), len(active))
    follow[:, 3] += delay
    follow[:, 8:11] *= (0.41 + 0.541 * (1.0 - delay / 0.051))[:, None]
    follow[:, 11] *= 0.813
    follow[:, 12:15] = g
    s.particles.append(follow)


def pyrotechnics(s, setting):
    if setting not in ("canopy", "choir", "wide"):
        return
    paper(s)
    jets(s)
    if setting == "wide":
        for j, (x, y, z, t, speed) in enumerate(SKY):
            tint = (27.731, 13.11, 1.717) if j % 3 != 1 else (19.717, 19.991, 25.137)
            fireflower(s, (x, y, z), t, speed, 721 + j * 7, tint, 0.107, 133 + j % 3 * 13)
    if setting == "wide":
        close_flash(s)
