"""Interarm camera paths in a rotating galactocentric coordinate system."""

from math import atan2, cos, pi, sin, sqrt, tan

import numpy as np
from monument import Scene, lit
from monument.geometry import ball
from monument.space import S, Z, axes, norm, rad, unit, v
from voyage_milkyway import atlas
from monument.particles import spray

RADIUS = 1000.0
HOME = v([-0.291, 0.017, 0.216]) * RADIUS
FIRST = 161.31
FLIGHT = 3.41


def distribution(rng, field, pop, n):
    """Draw a point population from the corresponding diffuse emitter."""
    luminance = field[:, :, pop].astype("f") / 255.0
    cumulative = np.cumsum(luminance * luminance, dtype="d")
    index = np.searchsorted(cumulative, rng.random(n) * cumulative[-1])
    axial = index // len(field)
    lateral = index % len(field)
    return (np.stack((lateral, axial), axis=1) + rng.random((n, 2))) * (2.0 / len(field)) - 1.0


def foreground(s, rotation, scale, origin, drift, first):
    """The local stars share a single reference frame with the dust atlas.
    Exclude close grazes, so the small stars never grow larger than a ship.
    """
    rng = np.random.default_rng(69281)
    m = atlas()
    basis = rotation * scale
    for pop, n in enumerate((29071, 53329)):
        xz = distribution(rng, m, pop, n)
        height = rng.normal(0.0, 0.021 if pop == 0 else 0.0081, n)
        p = np.stack((xz[:, 0], height, xz[:, 1]), axis=1) - origin
        closest = np.clip(p @ drift / (drift @ drift), 0.0, 1.0)
        near = np.linalg.norm(p - closest[:, None] * drift, axis=1)
        p = p[(near > 0.071) & (p @ unit(drift) > -0.041)]
        n = len(p)
        amplitude = rng.random(n) ** 6
        q = spray(
            s,
            n,
            spread=(0, 0, 0),
            vel=(0.0, 0.0, 0.0),
            variation=(0, 0, 0),
            mode=1,
            at=first - 1.0,
            life=23.0,
            seed=297 + pop,
        )
        q[:, :3] = p @ basis
        tint = v([1.0, 0.753, 0.517]) if pop == 0 else v([0.471, 0.743, 1.173])
        q[:, 8:11] = tint * (0.379 + amplitude * 2.37)[:, None]
        q[:, 11] = 0.641 + 1.53 * amplitude


def starfield(pace=1.0):
    s = Scene()
    s.atlas = atlas()
    # The nucleus includes a central geometrical source, small enough to be
    # subpixel at the far end of the move and fixed to the same origin.
    s.add(ball(24, 12), S(0.43), lit("ffeac1", 3.41))
    # Populations sampled from the face-on luminosity field in the same
    # coordinates as the ray pass. These points have their own depth.
    rng = np.random.default_rng(116)
    m = atlas()
    for pop, n in enumerate((71691, 89641)):
        xz = distribution(rng, m, pop, n)
        amplitude = rng.random(n) ** 7
        q = spray(
            s,
            n,
            spread=(0, 0, 0),
            vel=(0, 0, 0),
            variation=(0, 0, 0),
            mode=1,
            at=161.217,
            span=0.413,
            life=40.0,
            seed=518 + pop,
        )
        q[:, 0] = xz[:, 0] * RADIUS
        q[:, 2] = xz[:, 1] * RADIUS
        q[:, 1] = rng.normal(0.0, 19.7 if pop == 0 else 8.19, n)
        tint = v([1.0, 0.731, 0.519]) if pop == 0 else v([0.41, 0.63, 1.0])
        q[:, 8:11] = tint * (0.211 + amplitude * 3.17)[:, None]
        q[:, 11] = 0.111 + 0.391 * amplitude
        if pop == 1:
            first = len(s.particles)
            settlements(s, rng, q[::7, :3].copy())
            # Shorten the propagation time while preserving each light's
            # exposure and the time it remains visible after settlement.
            for stream in s.particles[first:]:
                stream[:, 3] = FIRST + pace * (stream[:, 3] - FIRST)
    return s


def settlements(s, rng, stars):
    """Outgoing wavefront of settlements. Each ignition starts on a star
    in a spiral arm. The flash yields to a steady inhabited point of light."""
    n = len(stars)
    d = np.linalg.norm(stars - HOME, axis=1) / RADIUS
    edge = rng.uniform(-0.023, 0.041, n)
    arrive = FIRST + FLIGHT * (np.maximum(0.0, d + edge) ** 0.837)
    q = spray(
        s,
        n,
        spread=(0, 0, 0),
        vel=(0, 0, 0),
        variation=(0, 0, 0),
        mode=1,
        seed=5346,
        at=0.0,
        life=1.0,
    )
    q[:, :3] = stars
    q[:, 3] = arrive
    q[:, 7] = rng.uniform(0.193, 0.351, n)
    radiance = rng.uniform(0.367, 1.31, (n, 1))
    q[:, 8:11] = v([19.1, 9.17, 2.97]) * radiance
    blue = (np.sin(stars[:, 0] * 0.103 + stars[:, 2] * 0.019) + np.cos(stars[:, 2] * 0.063)) > 1.17
    q[blue, 8:11] = v([1.37, 9.71, 23.1]) * radiance[blue]
    q[:, 11] = rng.uniform(1.53, 4.07, n)
    body = q.copy()
    body[:, 7] = 27.0
    body[:, 11] *= 0.633
    body[:, 8:11] = v([8.1, 2.71, 0.591]) * radiance
    body[blue, 8:11] = v([0.47, 2.91, 8.17]) * radiance[blue]
    s.particles.append(body)
    # Subpixel suns remain warm after the leading flash has travelled on.
    # Their unresolved neighbourhoods stay visible in a reduced full frame.
    towns = body.copy()
    towns[:, 3] += 0.077
    towns[:, 11] *= 3.73
    towns[:, 8:11] = v([0.233, 0.079, 0.0113]) * radiance
    towns[blue, 8:11] = v([0.011, 0.071, 0.213]) * radiance[blue]
    s.particles.append(towns)
    bright = q[::7].copy()
    bright[:, 7] *= 1.49
    bright[:, 11] *= 2.97
    bright[:, 8:11] *= 0.179
    s.particles.append(bright)
    crossings(s, rng, stars)


def crossings(s, rng, stars):
    """Successive generations launch from a real port in a settled arm.
    Each route is a quadratic arc above the local plane. Its leading edge
    travels between the actual ignition times at the two ends of the route.
    """
    hubs = [HOME]
    for candidate in stars:
        if not 0.147 * RADIUS < np.linalg.norm(candidate) < 0.847 * RADIUS:
            continue
        if np.min(norm(v(hubs) - candidate)) > RADIUS * rng.uniform(0.073, 0.131):
            hubs.append(candidate)
            if len(hubs) == 119:
                break
    hubs = v(hubs)
    elapsed = FLIGHT * (np.linalg.norm(hubs - HOME, axis=1) / RADIUS) ** 0.837
    order = np.argsort(elapsed)
    hubs = hubs[order]
    arrival = FIRST + elapsed[order]
    visits = np.zeros(len(hubs), "f")
    for i, port in enumerate(hubs):
        when = arrival[i]
        # A core light followed by the lower, longer-lived glow of the city.
        size = 1.61 if i == 0 else rng.uniform(0.719, 1.137)
        flare = np.zeros((5, 16), "f")
        flare[:, :3] = port
        flare[:, 3] = when + v([0.0, 0.019, 0.027, 0.039, 0.079])
        flare[:, 7] = (0.397, 0.477, 0.317, 9.0, 8.0)
        flare[:, 8:11] = (
            v(
                [
                    [21.0, 14.0, 7.7],
                    [3.17, 1.47, 0.391],
                    [0.367, 0.123, 0.039],
                    [11.7, 4.71, 0.917],
                    [0.37, 0.161, 0.047],
                ]
            )
            * size
        )
        flare[:, 11] = v([6.17, 15.77, 39.1, 4.71, 19.37]) * size
        flare[:, 15] = 1.0
        s.particles.append(flare)
        if not i:
            continue
        retreat = rng.uniform(0.189, 0.331)
        target = port - (port - HOME) * retreat
        span = np.linalg.norm(hubs[:i] - port, axis=1)
        cost = np.linalg.norm(hubs[:i] - target, axis=1) + 0.31 * span
        cost += 31.0 * visits[:i] ** 1.57 + 479.0 * np.maximum(0.0, 0.253 - (when - arrival[:i]))
        j = np.argmin(cost)
        visits[j] += 1.0
        a = hubs[j]
        delta = port - a
        length = span[j]
        bend = v([-delta[2], 0.0, delta[0]]) * rng.uniform(-0.117, 0.117)
        bend[1] = length * rng.uniform(0.213, 0.419)
        n = max(27, int(length * 1.13))
        u = np.linspace(0.0, 1.0, n, dtype="f")[:, None]
        path = np.zeros((n, 16), "f")
        path[:, :3] = a + delta * u + bend * 4.0 * u * (1.0 - u)
        path[:, 3] = arrival[j] + (when - arrival[j]) * u[:, 0]
        path[:, 7] = 0.391
        path[:, 8:11] = v([2.31, 0.913, 0.171]) * size
        path[:, 11] = 2.17 * size
        path[:, 15] = 1.0
        s.particles.append(path)
        halo = path[::3].copy()
        halo[:, 7] = 0.41
        halo[:, 8:11] *= 0.127
        halo[:, 11] *= 3.3
        s.particles.append(halo)
        wake = path.copy()
        wake[:, 7] = 3.43
        wake[:, 8:11] *= 0.143
        wake[:, 11] *= 0.713
        s.particles.append(wake)
        # A companion thread runs over and under the main arc. Both take
        # off from the same world and touch down together at the far end.
        frost = path.copy()
        offset = unit(v([-delta[2], 0.0, delta[0]]))
        normal = unit(np.cross(delta, offset))
        phase = 2.91 * pi * u + 0.917 * i
        r = min(11.71, 0.067 * length) * np.sin(pi * u)
        frost[:, :3] += r * (offset * np.cos(phase) + normal * np.sin(phase))
        frost[:, 7] = 0.347
        frost[:, 8:11] = v([0.061, 0.831, 1.93]) * size
        frost[:, 11] = 1.97 * size
        s.particles.append(frost)
        trace = frost[::3].copy()
        trace[:, 7] = 0.519
        trace[:, 8:11] *= 0.119
        trace[:, 11] *= 3.37
        s.particles.append(trace)


def align_core(c, x, y, bank):
    """Set the orientation of the disk so its nucleus clears the suit.
    This is the inverse of the three rotations in voyageAuriga.
    """
    right, up, back = axes(c.eye - c.target, c.roll)
    h = tan(0.5 * c.fov * rad)
    ray = unit(-back + (2.0 * x - 1.0) * c.ar * h * right + (1.0 - 2.0 * y) * h * up)
    target = Z(-bank)[:3, :3] @ unit(-c.aux[4, :3])
    z = -sqrt(max(0.0, 1.0 - target[1] ** 2 - ray[0] ** 2))
    pitch = atan2(z, target[1]) - atan2(ray[2], ray[1])
    yaw = atan2(target[2], target[0]) - atan2(z, ray[0])
    c.aux[2, :3] = (pitch, yaw, bank)


def galaxy(c, eye, aim, roll, fov, power):
    c.type = 650.0
    c.aux[4] = (*eye, power)
    c.camera(v(eye) * RADIUS, v(aim) * RADIUS, fov, roll=roll, near=7.0, far=9900.0)
    c.shadow = (0.0, 0.0, 0.0, 1.0)


def revelation(c):
    u = c.u
    k = int(c.tall)
    a = 0.579 + 0.747 * u
    eye = v([sin(a), 0.591 + 0.617 * u, cos(a)]) * (1.097 + 0.973 * u)
    galaxy(c, eye, v([0.0, 0.0, 0.0]), -11.0 + 3.0 * u, 34.0 + 28.0 * k, 1.13)
    c.aux[1, :3] = HOME / RADIUS
    c.aux[2, 3] = max(0.0, (c.t - FIRST) / FLIGHT) ** (1.0 / 0.837)
