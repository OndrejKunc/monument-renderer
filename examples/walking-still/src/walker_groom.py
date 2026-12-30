"""Walking Still • a dressed scalp and directional hair guides.

The guide curve of each clump follows its own scalp meridian. The outer
fibres stay attached to the same parting, then leave it with varying
length, curl, cross-sectional shape and tip direction.
"""

from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

from monument.geometry import Shape, gridcols, join
from monument.space import unit, v
from walker_form import HEAD, ramp
from walker_mesh import select, strands


def hairline(p):
    x, y, z = p.T
    h = y
    az = abs(z)
    # A small widow's peak. The full swept section starts above the temple,
    # leaving a break for the ear and turning down onto the nape.
    line = np.interp(
        x,
        [-0.043, -0.021, 0.001, 0.025, 0.048, 0.062, 0.083, 0.101, 0.118, 0.128, 0.139, 0.149],
        [1.50, 1.52, 1.557, 1.586, 1.58, 1.566, 1.591, 1.614, 1.633, 1.636, 1.63, 1.634],
    )
    line += 0.002 * np.sin(78 * z + 13 * x) + 0.0012 * np.sin(168 * z) + 0.0027 * np.tanh(51 * z)
    line += 0.0031 * np.sin(193 * x + 73 * z + 4) * ramp(0.132, 0.082, x)
    peak = np.exp(-(((z - 0.007) / 0.011) ** 2))
    arch = np.exp(-(((z - 0.041) / 0.013) ** 2))
    break0 = 0.00187 * np.sin(441 * z + 219 * x) + 0.00092 * np.sin(697 * z - 353 * x)
    line += ramp(0.065, 0.108, x) * (0.00389 * arch - 0.00617 * peak + break0)
    return h - line - 0.039 * ramp(0.081, 0.088, az)


def guides(roots, rng, u, family):
    """Normalised elliptical coordinates follow the head at rest. The depth
    remains in metres so the ends of the locks can stand clear of the temple.
    """
    centre = v([0.026, 1.581, 0.0])
    radii = v([0.112, 0.105, 0.078])
    x, y, z = roots.T
    h = y
    N = len(x)
    wave = 0.6 * np.sin(x * 77.0 + z * 112.0 + 37.0 * h) + 0.4 * np.sin(
        z * 243.0 + x * 42.0 - h * 69.0
    )
    lifting = ramp(1.57, 1.643, h)
    top = lifting * ramp(-0.032, 0.094, x)
    side = ramp(1.656, 1.598, h)
    forward = ramp(0.035, 0.112, x)
    near = ramp(-0.017, 0.084, z)
    temple = side * forward
    nape = ramp(0.043, -0.026, x)
    # The frontal locks give the crown height, the sides sweep back closer
    # to the skin. A loose wave turns down on the right, ahead of the ear.
    curl = top * (0.62 + 0.23 * wave) * ramp(-0.017, 0.039, z)
    dirx = -0.99 + 0.13 * wave + 0.19 * curl
    diry = (
        -0.13
        + 0.201 * wave
        - 0.48 * nape
        - 0.14 * side
        + 1.267 * forward * lifting
        + 0.29 * temple
        - 0.22 * near * top
    )
    dirz = 0.23 + 0.74 * top - 0.37 * side * np.sign(z) - 0.39 * nape * np.sign(z)
    dirz -= 1.176 * ramp(0.01, -0.046, z) * ramp(1.60, 1.646, h)
    direction = np.stack((dirx, diry, dirz), axis=1)
    direction += rng.normal(0, 0.121 if family < 2 else 0.162, (N, 3))
    radius = (roots - centre) / radii
    magnitude = np.linalg.norm(radius, axis=1)
    normal = unit(radius / radii)
    tangent = unit(direction - normal * (direction * normal).sum(1, keepdims=True))
    binormal = np.cross(normal, tangent)
    length = 0.035 + 0.033 * lifting + 0.036 * forward * lifting - 0.006 * temple + 0.007 * wave
    length *= rng.uniform(0.739, 1.343, N)
    length *= 1.0 - 0.49 * nape - 0.18 * side * (1.0 - nape)
    scatter = rng.uniform(-0.012, 0.012, N)
    phase = rng.uniform(0.0, 2 * np.pi, N)
    angle = u * length[:, None] / 0.091

    def outer(q, t):
        return q[:, None, :] * t[:, :, None]

    advance = outer(tangent, 0.093 * np.sin(angle))
    drift = outer(binormal, scatter[:, None] * u**2)
    curved = outer(radius, np.cos(angle)) + (advance + drift) / radii
    surface = unit(curved) * radii
    bend = centre + surface * magnitude[:, None, None]
    norm = unit(surface / (radii * radii))
    bin2 = unit(np.cross(norm, np.gradient(bend, axis=1)))
    # Layered height with an occasional high lip at the front. Under-fibres
    # lie in a softer, darker pile. Strays clear the surface by a few mm.
    rise = 0.0042 + 0.006 * lifting + 0.011 * top + 0.008 * wave * top + 0.0018 * near
    rise *= 1.0 - 0.27 * nape
    rise *= rng.uniform(0.718, 1.285, N)
    rise += family * (0.00061 + 0.00139 * top)
    moving = (1.0 - np.exp(-7.3 * u)) * (1.14 - 0.37 * u)
    lift = rise[:, None] * moving - 0.0007 * np.exp(-22.0 * u)
    lift += 0.0023 * lifting[:, None] * np.sin(10.0 * u + phase[:, None]) * u
    # Long wisps can depart from the silhouette in the last third.
    tip = np.power(u, 2.4)
    ripple = np.sin(6.7 * u + phase[:, None]) + 0.41 * np.sin(12.37 * u - 0.67 * phase[:, None])
    wave_width = (0.00138 + 0.001 * family) * u + 0.002 * tip
    path = bend + norm * lift[:, :, None] + bin2 * (wave_width * ripple)[:, :, None]
    path[:, :, 1] -= (
        (0.002 + 0.008 * nape + 0.035 * curl + 0.003 * family) * rng.uniform(0.52, 1.58, N)
    )[:, None] * tip
    path[:, :, 0] += (0.014 * curl + 0.011 * top * wave)[:, None] * np.sin(3.43 * u)
    path[:, :, 2] -= 0.0046 * top[:, None] * np.sin(7.23 * u + phase[:, None]) * u
    path[:, :, 0] -= (0.001 + 0.0031 * family) * tip
    path[:, :, 2] -= 0.0049 * np.cos(phase[:, None] + 8.4 * u) * tip
    # Taper the part of the curl that comes round the occiput. Keeping the
    # tips in an envelope avoids parallel comb-like ends against a bright sky.
    y0 = path[:, :, 1]
    back = ramp(-0.04, -0.093, path[:, :, 0]) * ramp(1.648, 1.523, y0)
    path[:, :, 0] += 0.0191 * back
    path[:, :, 2] *= 1.0 - 0.219 * back
    path[:, :, 1] += 0.0156 * back
    # The long over-layer falls from the crown. Tip it back into the
    # short under-layer by the time it reaches the top of the ears.
    n = ramp(1.626, 1.535, y0) * ramp(0.038, -0.025, path[:, :, 0]) * tip
    path[:, :, 1] += 0.0216 * n
    path[:, :, 0] += 0.019 * n
    path[:, :, 2] *= 1.0 - 0.194 * n
    return path


@lru_cache(maxsize=1)
def hair():
    """Shorter crown worn beneath early headgear and the long trail."""
    from walker_portrait import traveller

    mesh = traveller()
    p = mesh.data[:, :3]
    x, y, z = p.T
    h = y
    distance = hairline(p)
    scalp = distance > 0.0062
    forehead = ramp(0.051, 0.123, x)
    volume = 0.003 + 0.004 * ramp(1.581, 1.659, h) + 0.005 * forehead * ramp(1.617, 1.669, h)
    volume *= ramp(-0.001, 0.032, distance)
    volume += 0.00024 + 0.00033 * np.sin(x * 641 + h * 176 + z * 373) * ramp(0.002, 0.021, distance)
    under = p + volume[:, None] * mesh.data[:, 3:6]
    cover = select(mesh, scalp[mesh.indices].sum(1) >= 2, pos=under)
    batches = [(cover, "694a38", 1)]
    f = mesh.indices[(distance[mesh.indices] > -0.0083).sum(1) >= 2]
    tri = p[f]
    c = tri.mean(1)
    d = hairline(c)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    edge = np.exp(-(((d - 0.0018) / 0.0071) ** 2)) * ramp(-0.026, 0.082, c[:, 0])
    rhythm = (
        0.787
        + 0.279 * np.sin(313 * c[:, 2] + 107 * c[:, 0])
        + 0.173 * np.cos(191 * c[:, 0] - 496 * c[:, 2])
    )
    volume_zone = ramp(0.004, 0.116, c[:, 0]) * ramp(1.582, 1.627, c[:, 1])
    rng = np.random.default_rng(4331)
    coats = [
        (1014, 0.00254, 5, "745039", 0),
        (991, 0.00142, 4, "8f6645", 1),
        (1182, 0.00052, 3, "b89468", 2),
        (523, 0.00032, 3, "74583e", 3),
    ]
    for count, width, sides, pigment, family in coats:
        # Coarse locks start inside the silhouette. Fine vellus hair extends
        # down in small groups on the actual skin. No roots are moved away
        # from their triangle, even on the backward slope of the temple.
        threshold = (0.0046, 0.0021, -0.0029, -0.0064)[family]
        active = ramp(threshold - 0.0021, threshold + 0.0033, d)
        pdf = (
            area
            * (1.0 + (2.0 + family) * volume_zone + (8.0 + 8.0 * family) * edge * rhythm)
            * active
        )
        ids = f[rng.choice(len(f), count, p=pdf / pdf.sum())]
        u = rng.exponential(size=(count, 3))
        roots = (p[ids] * (u / u.sum(1, keepdims=True))[:, :, None]).sum(1)
        spacing = hairline(roots)
        s = np.linspace(0, 1, 16 if family < 2 else 13)[None, :]
        path = guides(roots, rng, s, family)
        rad = (
            width * rng.uniform(0.421, 1.217, (count, 1)) * (0.31 + 0.78 * np.sin(np.pi * s**0.777))
        )
        rad *= (0.001 + 1.0 - s) ** 0.357
        rad *= 0.441 + 0.559 * ramp(-0.0043, 0.0071, spacing[:, None] + 0.014 * s)
        ao = rng.uniform(0.66, 1.094, (count, 1)) * (0.53 + 0.47 * ramp(0.0, 0.32, s))
        batch = filaments(path, rad, sides, 0.579 if family < 2 else 0.83, ao)
        batches.append((batch, pigment, 2 + family))
    return batches


def scalp(actor):
    if actor.woman:
        from walker_aurora import coiffure

        coiffure(actor)
        return
    for mesh, pigment, group in _modern():
        material = actor.material(103, pigment, rough=0.672, wear=0.111, arg=group, opt=0)
        actor.sew(mesh, material, HEAD if group < 2 else None)


def fibres(path, radius, sides, squash, ao, woman=False):
    """The opaque core has a soft normal across each bundle, and a separate
    direction for its highlight. Carry a constant tangent per strand plus the
    fractional arclength in the same unused second pair as the blink key.
    """
    q = v(path)
    count, steps, _ = q.shape
    mesh = strands(q, radius, sides, squash, ao)
    m = mesh.data.reshape(count, steps, sides, 9)
    centre = v([0.026, 1.581 - 0.0405 * woman, 0.0])
    outward = unit((q - centre) * v([0.9, 1.03, 1.71]))
    axis = unit(np.gradient(q, axis=1))
    mean = unit(outward - axis * (axis * outward).sum(2, keepdims=True))
    m[:, :, :, 3:6] = unit(0.47 * m[:, :, :, 3:6] + mean[:, :, None, :])
    # Direction of the middle of the lock. Quantise below the width of
    # either sheen lobe, keeping eight fractional bits for the tip.
    tangent = unit(q[:, -3] - q[:, 2])
    azimuth = 0.5 + np.arctan2(tangent[:, 2], tangent[:, 0]) / (2 * np.pi)
    altitude = 0.5 + np.arcsin(np.clip(tangent[:, 1], -1.0, 1.0)) / np.pi
    packed = np.clip(np.round(azimuth * 255), 0, 255) * 256 + np.clip(
        np.round(altitude * 255), 0, 255
    )
    m[:, :, :, 6] = (HEAD << 19) | (30 << 14) | (127 << 7)
    m[:, :, :, 7] = packed[:, None, None] * 256 + np.linspace(0.0, 252.0, steps)[None, :, None]
    return mesh


# Hair geometry below uses the same millimetre chart as the approved
# turnarounds. The legacy whisker generator above stays in metres.
def _frame(tangent):
    """Transport a transverse axis along the curl without roll reversals."""
    side = np.empty_like(tangent)
    first = tangent[:, 0]
    pole = np.eye(3)[np.argmin(np.abs(first), axis=1)]
    side[:, 0] = unit(np.cross(first, pole))
    for k in range(1, tangent.shape[1]):
        p = side[:, k - 1]
        d = tangent[:, k]
        side[:, k] = unit(p - d * np.sum(p * d, axis=1, keepdims=True))
    return side, np.cross(tangent, side)


def _encode(data, direction, seed):
    """Per-ring tangent on the best stereographic chart of each lock.

    The rig reads HEAD and an unused second joint with zero weight. The
    spare 8+8 bits interpolate two coordinates smoothly *through* bends
    and past vertical. The high byte is constant along the entire strand.
    It selects a projection pole, angular extent and pigment variation.
    The low byte still drives the loose-tip simulation in walker_geo.
    """
    axes = np.column_stack((direction.min(1), -direction.max(1)))
    pole = axes.argmax(1)
    k = (pole % 3)[:, None]
    d = np.take_along_axis(direction, k[:, :, None], axis=2)[:, :, 0]
    d *= np.where(pole[:, None] < 3, 1.0, -1.0)
    pair = np.take_along_axis(direction, ((k + [1, 2]) % 3)[:, None], axis=2)
    uv = pair / np.maximum(0.016, 1.0 + d[:, :, None])
    tier = np.digitize(np.abs(uv).max(axis=(1, 2)), [1.01, 2.21])
    span = np.take([1.02, 2.23, 4.77], tier)
    # Compress the outer chart where a unit of angular precision would
    # otherwise cost several times more bits. Keep the two zero-weight
    # joint slots (24 and 25) contiguous through interpolation. The lower
    # byte still drives the wind; offset its contribution to the tangent.
    uv /= 1.0 + 0.65 * np.abs(uv)
    span /= 1.0 + 0.65 * span
    uv = np.clip(0.5 + 0.5 * uv / span[:, None, None], 0.0, 1.0)
    u = np.rint(uv[:, :, 0] * 255.0).astype(np.uint32)
    code = ((6 * tier + pole) * 14 + seed % 14).astype(np.uint32)
    tip = np.linspace(0.0, 252.0, direction.shape[1]).round().astype(np.uint32)
    v0 = np.clip(np.rint(uv[:, :, 1] * 255.0 + (126.0 - tip) / 256.0), 0, 255).astype(np.uint32)
    data[:, :, :, 6] = ((HEAD << 19) | (24 << 14) | (u << 7))[:, :, None]
    data[:, :, :, 7] = ((code[:, None] << 16) | (v0 << 8) | tip)[:, :, None]


def filaments(path, width, sides, squash, ao, woman=False, furrow=None):
    """Indexed, tapering optical fibres. Input in metres.

    The contour normal follows the larger lock and lies perpendicular to
    the direction used for the specular lobes. This keeps a broad turn
    legible where individual hairs subtend only a fraction of a pixel.
    """
    q = v(path)
    count, steps = q.shape[:2]
    d = unit(np.gradient(q, axis=1))
    u, w = _frame(d)
    turn = np.arange(sides, dtype="f") * (2 * np.pi / sides)
    a = u[:, :, None] * np.cos(turn)[None, None, :, None]
    b = w[:, :, None] * np.sin(turn)[None, None, :, None]
    p = q[:, :, None] + v(width)[:, :, None, None] * (a + squash * b)
    centre = v([0.039, 1.582 - 0.0405 * woman, 0.0])
    radial = (q - centre) * v([0.91, 0.997, 1.48])
    # At the back of the head, longer ends drape behind the shoulders.
    # Rotate their shading gently into that of the freely hanging wave.
    free = ramp(1.562 - 0.04 * woman, 1.457 - 0.04 * woman, q[:, :, 1])
    radial[:, :, 1] *= 1.0 - 0.94 * free
    outward = unit(radial - d * np.sum(d * radial, axis=2, keepdims=True))
    if furrow is not None:
        drift = v(furrow)
        outward = unit(outward + 0.649 * (drift - d * np.sum(d * drift, axis=2, keepdims=True)))
    contour = 0.213 if woman else 0.316
    normals = unit(outward[:, :, None] + contour * (a + b / squash))
    index = gridcols(sides, steps, True)[None] + np.arange(count)[:, None, None] * (steps * sides)
    ambient = np.broadcast_to(v(ao), (count, steps))[:, :, None].repeat(sides, axis=2)
    mesh = Shape(p, index, normals, ambient=ambient)
    seed = np.arange(count) * 43 + (np.abs(q[:, 0, 2]) * 37341.0).astype(int)
    _encode(mesh.data.reshape(count, steps, sides, 9), d, seed)
    return mesh


def bundle(rng, spread, count, knots, *, loose=False, tail=False, light=0.0, steps=25):
    """Gather small families of fibres about a sculpted guide in millimetres.

    A lock is broad through its shoulder and gathers at either end. Adjacent
    hairs share both the twist and the lag of a smaller group. Flyaways leave
    from that same root and have a much smaller cross-section than the core.
    """
    control = np.asarray(knots, dtype=float)
    station = np.r_[0.0, np.linalg.norm(np.diff(control, axis=0), axis=1).cumsum()]
    guide = CubicSpline(station / station[-1], control, bc_type="natural")
    u = np.linspace(0.0, 1.0, steps)[None]
    groups = count // 6 + 1
    idx = rng.integers(0, groups, count)

    def group():
        return rng.standard_normal((groups, 1))[idx]

    def own():
        return rng.standard_normal((count, 1))

    ring = rng.uniform(0.0, np.pi * 2.0, (groups, 1))[idx]
    phase = group() * 3.572
    radius = np.sqrt(rng.random((groups, 1))[idx])
    strand = rng.random((count, 1))
    stray = strand**8
    length = 0.946 + 0.047 * group() + 0.042 * own() + 0.087 * stray
    if tail:
        length += 0.027 * group() - 0.061
    t = u * np.clip(length, 0.693, 1.061)
    axis = unit(guide(t, 1))
    a, b = _frame(axis)
    # A quiet, common twist over several finer waves. Never scatter the
    # roots several centimetres away from the head on a low side view.
    turn = ring + 0.716 * t * group() + 0.186 * np.sin(7.46 * t + phase)
    lift = (0.794 + 0.342 * ramp(0.0, 0.261, u)) * (1.0 - 0.237 * u**2)
    if tail:
        lift *= 0.84 + 0.31 * ramp(0.37, 0.98, u)
    width = spread * lift * radius
    shear = spread * (0.114 + 0.327 * stray)
    ang = phase + 0.447 * own()
    slip = 0.286 + 0.031 * spread + 0.926 * stray
    ca = width * np.cos(turn) + shear * (own() + own() * t) + slip * np.sin(17.37 * t + ang)
    cb = width * np.sin(turn) + shear * (own() + own() * t) + slip * np.cos(13.13 * t + ang)
    # Smaller flocks branch out of the parent lock. Neighbours alternate
    # between crossing over and dropping back into the shadow underneath.
    fork = spread * np.sin(np.pi * t) * (0.169 + 0.103 * radius)
    ca += fork * (np.sin(8.17 * t + phase) + 0.491 * group())
    cb += fork * (np.cos(7.43 * t - phase) + 0.519 * group())
    # Tips break into fine windblown arcs, the roots stay grouped.
    ca += stray * np.sin(6.217 * t + ang) * (1.16 + 4.18 * t)
    cb += stray * np.cos(8.173 * t - ang) * (1.34 + 3.21 * t)
    offset = ca[:, :, None] * a + cb[:, :, None] * b
    path = guide(t) + offset
    # Keep neighbouring rays of a broad bend from folding back across
    # one another on its inside. Short wisps retain the finer undulation.
    path = gaussian_filter1d(path, 0.411 if loose else 0.727, axis=1, mode="nearest")
    flank = offset / max(spread, 0.75)
    # Face-framing strays remain wisps, irrespective of the guide width.
    mass = rng.random((count, 1))
    if loose:
        r = 0.044 + 0.109 * mass**1.59
    else:
        r = 0.069 + 0.296 * mass**1.9
        r += (0.317 + 0.279 * tail) * (mass > 0.827) * (radius < 0.861)
        r *= np.clip(spread * 0.114, 0.694, 1.313)
    r *= 1.0 - 0.586 * stray
    r = r * (0.433 + 0.627 * ramp(0.0, 0.203, u)) * (1.009 - u**1.8) ** 0.661
    ao = (0.673 + 0.318 * ramp(0.0, 0.217, u)) * (0.787 + 0.242 * radius + 0.061 * group())
    dye = 0.431 + light + 0.161 * group() + 0.134 * own() + 0.073 * stray + 0.061 * radius
    dye -= 0.129 * (mass > 0.827)
    shade = np.clip(np.floor(6.0 * dye[:, 0]), 0, 5).astype(int)
    return path, r, ao, shade, flank


def _occlusion(locks):
    """Integrate neighbouring fibre area in the outer few millimetres.

    A small temporary density volume is built once, in bind space. No
    screen-space noise, additional textures or renderer passes are needed.
    """
    pitch = 2.36
    low = np.min([g[0].min(axis=(0, 1)) for g in locks], 0) - 19.0
    high = np.max([g[0].max(axis=(0, 1)) for g in locks], 0) + 19.0
    shape = np.ceil((high - low) / pitch).astype(int)
    field = np.zeros(shape, dtype="f")
    for p, r, *_ in locks:
        delta = np.diff(p, axis=1)
        footprint = (r[:, :-1] + r[:, 1:]) * np.linalg.norm(delta, axis=2)
        for t in (0.167, 0.5, 0.833):
            q = (p[:, :-1] + t * delta - low) / pitch
            k = tuple(q.astype(int).reshape(-1, 3).T)
            np.add.at(field, k, (footprint / (pitch**3 * 3.0)).ravel())
    density = gaussian_filter(field, sigma=1.09)
    broad = gaussian_filter(field, sigma=2.83)

    def gather(volume, position):
        uv = ((position - low) / pitch).transpose(2, 0, 1)
        return map_coordinates(volume, uv, order=1, mode="constant")

    def attenuation(points, facing):
        depth = 1.43 * gather(density, points + 1.21 * facing)
        depth += 2.93 * gather(broad, points + 5.37 * facing)
        return np.maximum(0.421, np.exp(-0.169 * depth))

    return attenuation


def _soft_roots(locks, skin, woman):
    """Split coarse bundles into individual hairs at the skin.

    Estimate the tangent plane at the nearest patch of forehead. This is
    done in bind space only, so the parting stays fixed as the head turns.
    """
    p = skin.data[:, :3] * 1000.0
    keep = (p[:, 0] > 28.0) & (p[:, 1] > 1534.0 - 40.0 * woman)
    points = p[keep]
    normals = skin.data[keep, 3:6]
    tree = cKDTree(points)
    for path, radius, *_ in locks:
        # A roll can lift the beginning of an individual strand a few
        # millimetres above the surrounding skin. Bed the follicle into
        # the sculpt before tapering, leaving the shape of the roll alone.
        start = (path[:, 0, 0] > 45.0) & (path[:, 0, 1] > 1541.0 - 40.0 * woman)
        if start.any():
            root = path[start, 0]
            d, tri = tree.query(root, k=6)
            weight = 1.0 / (4.0 + d * d)
            n = normals[tri]
            grad = unit(np.sum(n * weight[:, :, None], axis=1))
            direction = grad * [1.0, 0.163, 0.91]
            separation = np.sum((root[:, None] - points[tri]) * n, axis=2)
            depth = (separation * weight).sum(1) / weight.sum(1)
            reach = (depth + 1.36) / np.maximum(0.23, np.sum(grad * direction, axis=1))
            inward = direction * np.clip(reach, 0.0, 25.0)[:, None]
            path[start, :4] -= inward[:, None] * np.array([1.0, 0.591, 0.196, 0.037])[None, :, None]
        active = (path[:, :, 0] > 51.0) & (path[:, :, 1] > 1541.0 - 40.0 * woman)
        if not active.any():
            continue
        x = path[active]
        d, indices = tree.query(x, k=4)
        separation = np.sum((x[:, None] - points[indices]) * normals[indices], axis=2)
        weights = 1.0 / (4.0 + d * d)
        clearance = (separation * weights).sum(1) / weights.sum(1)
        visible = 1.0 - ramp(1.7, 9.83, clearance)
        visible *= ramp(51.0, 79.0, x[:, 0])
        r = radius[active]
        radius[active] = r + (np.minimum(r, 0.071) - r) * visible


def dressed(locks, dyes, woman):
    """One draw per dye, irrespective of how many locks the cut needs."""
    shade = _occlusion(locks)
    layers = [[] for _ in dyes]
    for steps in sorted({len(batch[0][0]) for batch in locks}):
        rows = [batch for batch in locks if len(batch[0][0]) == steps]
        p, r, ao, color, contour = (np.concatenate(part) for part in zip(*rows))
        delta = p - [39.0, 1581.0 - 40.5 * woman, 0.0]
        delta[:, :, 1] *= ramp(1456.0 - 40.0 * woman, 1557.0 - 40.0 * woman, p[:, :, 1])
        transmission = shade(p, unit(delta))
        ao *= transmission
        # Coalesce the finest interior fibres into a smaller number of
        # equivalent strands. The width correction conserves projected
        # coverage. Estimate the optical depth *before* pruning, ensuring
        # that the most exposed flyaways and silhouette stay intact.
        exposed = ramp(0.786, 0.953, np.sqrt(np.mean(transmission**2, axis=1)))
        size = ramp(0.052, 0.227, r.max(axis=1))
        probability = 0.239 + 0.761 * np.maximum(exposed, size)
        keep = (np.arange(len(r)) * 0.61803398875) % 1.0 < probability
        r = r / probability[:, None] ** 0.713
        for i, stack in enumerate(layers):
            mask = keep & (color == i)
            if np.any(mask):
                stack.append(
                    filaments(
                        0.001 * p[mask], 0.001 * r[mask], 3, 0.816, ao[mask], woman, contour[mask]
                    )
                )
    return [
        (join(*pieces), tone, 16 + i)
        for i, (pieces, tone) in enumerate(zip(layers, dyes))
        if pieces
    ]


def scalp_edge(p, woman):
    """Signed distance to the scalp margin on the two fitted heads (mm)."""
    x, y, z = p.T
    if woman:
        xx = [-53, -22, -9, 4, 13, 22, 32, 46, 54, 64, 72, 81, 91, 102, 114, 124, 132, 147]
        line = np.interp(
            x,
            xx,
            [
                1443,
                1447,
                1449,
                1479,
                1527,
                1539,
                1542,
                1537,
                1531,
                1520,
                1522,
                1549,
                1569,
                1587,
                1601,
                1608,
                1612,
                1614,
            ],
        )
        line += ramp(78.0, 119.0, x) * (
            7.61 + 1.43 * np.sin(0.136 * z) - 2.36 * np.exp(-(((z - 3.0) / 12.0) ** 2))
        )
    else:
        xx = [
            -63,
            -45,
            -31,
            -16,
            -2,
            7,
            15,
            28,
            40,
            49,
            59,
            68,
            76,
            82,
            93,
            104,
            113,
            123,
            136,
            149,
        ]
        line = np.interp(
            x,
            xx,
            [
                1486,
                1486,
                1489,
                1491,
                1498,
                1518,
                1572,
                1584,
                1581,
                1572,
                1554,
                1548,
                1554,
                1579,
                1609,
                1628,
                1637,
                1641,
                1644,
                1645,
            ],
        )
        line += ramp(71.0, 123.0, x) * (
            6.26 + 0.96 * np.sin(0.139 * z) - 1.96 * np.exp(-(((z - 2.0) / 11.0) ** 2))
        )
    line += 0.931 * np.sin(0.387 * x + 0.24 * z) + 0.717 * np.cos(0.591 * x - 0.481 * z)
    line += 0.531 * np.sin(1.233 * z - 0.214 * x) + 1.08 * np.tanh(z * 0.047)
    # Keep the helix and the earlobe entirely bare.
    line += 47.0 * ramp(77.8, 81.1, np.abs(z))
    return y - line


def stubble(skin, rng, woman):
    """A low underlayer following the real head, with softer temple roots.

    Only the margin uses short, independent hairs. Further from the skin
    their direction merges into the larger locks, which retain primacy.
    """
    p = skin.data[:, :3] * 1000.0
    edge = scalp_edge(p, woman)
    # Roll the edge into the scalp on both sides of any large boundary
    # triangle. Cropping only at mesh edges makes a saw-tooth hairline.
    offset = 0.21 + (2.17 + 0.367 * np.sin(0.339 * p[:, 2])) * ramp(0.0, 17.0, edge)
    guard = edge - 10.36 - 3.27 * ramp(64.0, 109.0, p[:, 0])
    guard -= (
        17.0
        * ramp(1596.0 - 40.5 * woman, 1557.0 - 40.5 * woman, p[:, 1])
        * ramp(-8.0, 61.0, p[:, 0])
    )
    offset = np.maximum(-4.3, np.minimum(offset, 0.273 * guard))
    under = p + skin.data[:, 3:6] * offset[:, None]
    selected = (guard[skin.indices] > 0.0).any(1)
    cover = select(skin, selected, pos=under * 0.001)
    base = [(cover, "bdab8e" if woman else "3f2a1e", 1.5)]
    f = skin.indices[(edge[skin.indices] > -6.0).sum(1) >= 2]
    triangle = p[f]
    c = triangle.mean(1)
    margin = scalp_edge(c, woman)
    area = np.linalg.norm(
        np.cross(triangle[:, 1] - triangle[:, 0], triangle[:, 2] - triangle[:, 0]), axis=1
    )
    rhythm = (
        0.719 + 0.216 * np.cos(0.416 * c[:, 2] + 0.537 * c[:, 0]) + 0.13 * np.sin(1.127 * c[:, 2])
    )
    for coat, count, tint in (
        (2, 1671, "b39679" if woman else "48352a"),
        (1, 1801, "b7977d" if woman else "543925"),
        (0, 3189, "c8b199" if woman else "695044"),
    ):
        deep = coat == 2
        if deep:
            pdf = area * rhythm * ramp(0.14, 8.7, margin)
        elif coat == 1:
            pdf = area * rhythm * np.exp(-(((margin - 9.83) / 8.14) ** 2))
        else:
            pdf = area * rhythm * np.exp(-(((margin - 1.83) / 5.19) ** 2))
        ix = f[rng.choice(len(c), count, p=pdf / pdf.sum())]
        w = rng.dirichlet(np.ones(3), size=count)[:, :, None]
        root = (p[ix] * w).sum(1)
        n = unit((skin.data[ix, 3:6] * w).sum(1))
        x, y, z = root.T
        level = y + 40.5 * woman
        temple = ramp(1657.0, 1608.0, level)
        centre = ramp(63.0, 119.0, x)
        frontal = centre * ramp(1585.0, 1642.0, level)
        side = ramp(47.0, 69.0, np.abs(z))
        part = np.tanh((z + (7.0 if woman else 31.0)) * 0.167)
        lift = 1.16 * frontal - 0.291 * temple - 0.71 * ramp(37.0, -16.0, x)
        lift -= 0.667 * side * ramp(1596.0, 1554.0, level)
        wave = np.sin(0.187 * x + 0.149 * z)
        raw = np.stack(
            (
                -0.91 + 0.136 * wave,
                lift + 0.137 * wave,
                0.73 * part * frontal - 0.17 * temple * np.sign(z),
            ),
            axis=1,
        )
        burn = side * ramp(1611.0, 1574.0, level) * ramp(36.0, 61.0, x)
        raw[:, 0] += 0.846 * burn
        raw[:, 1] -= 0.417 * burn
        raw += rng.normal(0.0, 0.13 if deep else 0.213, (count, 3))
        d = unit(raw - n * np.sum(n * raw, 1, keepdims=True))
        cross = np.cross(n, d)
        s = np.linspace(0.0, 1.0, 12 if deep else 9)[None, :]
        extent = rng.uniform(24.0, 58.0, (count, 1)) if deep else rng.uniform(8.0, 26.0, (count, 1))
        length = extent * (0.657 + 0.384 * ramp(1551.0, 1644.0, level) - 0.313 * burn)[:, None]
        u = s * length
        phase = rng.uniform(0.0, 6.28, (count, 1))
        height = rng.uniform(4.1, 8.7, (count, 1)) if deep else rng.uniform(1.11, 4.77, (count, 1))
        rise = height * np.sin(2.447 * s) - u * u / 186.0 - 0.784 * np.exp(-10.0 * s)
        bend = s * (1.213 * np.sin(5.83 * s + phase) + 0.3 * np.sin(13.0 * s + phase))
        path = root[:, None] + d[:, None] * u[:, :, None] + n[:, None] * rise[:, :, None]
        path += cross[:, None] * bend[:, :, None]
        radius = (
            rng.uniform(0.316, 0.863, (count, 1)) if deep else rng.uniform(0.051, 0.133, (count, 1))
        )
        if coat == 1:
            radius *= 2.34
        # The dark band around a wide roll breaks up into vellus
        # hairs along the final few millimetres before the forehead.
        margin_at_root = scalp_edge(root, woman)
        veil = ramp(63.0, 104.0, x) * ramp(11.0, -1.6, margin_at_root)
        radius *= 1.0 - (0.637 if woman else 0.581) * veil[:, None]
        # A blade combed over the pinna would cut across the inner ear.
        close = ramp(1597.0, 1570.0, path[:, :, 1] + 40.5 * woman) * ramp(79.0, 55.0, path[:, :, 0])
        close *= ramp(4.0, 38.0, path[:, :, 0])
        radius = radius * (1.0 - 0.956 * close)
        if not woman:
            back = ramp(5.0, -15.0, path[:, :, 0])
            edge = (
                1498.0
                + 14.0 * (abs(path[:, :, 2]) / 68.0) ** 2
                + 1.17 * np.sin(0.36 * path[:, :, 2])
            )
            radius *= 1.0 - 0.997 * back * ramp(edge + 7.0, edge - 2.0, path[:, :, 1])
            path[:, :, 1] += 0.987 * back * np.maximum(0.0, edge - path[:, :, 1])
            path[:, :, 0] += 3.43 * back * ramp(1549.0, 1597.0, path[:, :, 1])
            path[:, :, 0] += 3.81 * back * ramp(1524.0, 1496.0, path[:, :, 1])
        radius = radius * (0.511 + 0.631 * np.sin(2.63 * s)) * (1.007 - s) ** 0.476
        ambient = rng.uniform(0.691, 0.979, (count, 1)) * (0.681 + 0.291 * s)
        # Finely sample the actual margin. Further inside, these hairs
        # become a dark, continuous foundation for the dressed waves.
        retain = 0.292 + 0.679 * ramp(18.0, 2.6, margin_at_root)
        retain *= 0.476 + 0.524 * ramp(-35.0, 79.0, x)
        keep = (np.arange(count) * 0.61803398875) % 1.0 < retain
        radius /= retain[:, None] ** 0.617
        mesh = filaments(path[keep] * 0.001, radius[keep] * 0.001, 3, 0.81, ambient[keep], woman)
        base.append((mesh, tint, 16 + coat))
    return base


# The forelock rolls out of the part on his left and turns back over
# the crown. Each centreline is in the neutral head's local millimetres.
_LIFT = (
    (
        8.0,
        193,
        0.07,
        [
            (119, 1641, -26),
            (139, 1648, -28),
            (151, 1661, -17),
            (148, 1674, 1),
            (133, 1681, 18),
            (112, 1676, 36),
            (96, 1667, 51),
            (72, 1664, 66),
            (54, 1651, 70),
        ],
    ),
    (
        7.0,
        169,
        0.04,
        [
            (121, 1643, -17),
            (143, 1654, -15),
            (144, 1666, 4),
            (136, 1671, 17),
            (117, 1661, 36),
            (111, 1654, 48),
            (94, 1651, 63),
            (68, 1658, 72),
            (47, 1651, 70),
        ],
    ),
    (
        6.0,
        127,
        0.11,
        [
            (116, 1641, -31),
            (140, 1649, -28),
            (146, 1664, -15),
            (133, 1675, 1),
            (113, 1671, 8),
            (98, 1681, 27),
            (74, 1687, 44),
            (51, 1674, 56),
        ],
    ),
    (
        7.0,
        164,
        0.04,
        [
            (124, 1641, -8),
            (138, 1649, 2),
            (135, 1661, 13),
            (122, 1667, 28),
            (108, 1668, 42),
            (99, 1658, 52),
            (96, 1649, 57),
            (81, 1643, 72),
            (64, 1642, 77),
        ],
    ),
    (
        6.0,
        131,
        -0.03,
        [
            (125, 1642, 8),
            (136, 1653, 19),
            (128, 1658, 36),
            (107, 1655, 49),
            (100, 1637, 58),
            (90, 1629, 68),
            (70, 1628, 77),
            (47, 1617, 81),
        ],
    ),
    (
        7.0,
        147,
        -0.01,
        [
            (103, 1634, 37),
            (119, 1643, 44),
            (117, 1659, 55),
            (105, 1672, 51),
            (83, 1677, 50),
            (56, 1685, 51),
            (35, 1676, 60),
            (19, 1659, 67),
        ],
    ),
    (
        8.0,
        161,
        0.09,
        [
            (108, 1649, -31),
            (127, 1661, -29),
            (127, 1677, -13),
            (103, 1693, 6),
            (72, 1698, 14),
            (51, 1689, 32),
            (30, 1685, 36),
            (4, 1684, 23),
            (-23, 1669, 17),
        ],
    ),
    (
        9.0,
        159,
        0.05,
        [
            (105, 1651, -24),
            (103, 1671, -35),
            (82, 1687, -29),
            (64, 1697, -11),
            (39, 1699, 4),
            (19, 1693, 23),
            (-1, 1687, 32),
            (-21, 1676, 37),
            (-44, 1649, 27),
        ],
    ),
    (
        10.0,
        179,
        0.03,
        [
            (76, 1662, -37),
            (80, 1681, -27),
            (57, 1698, -20),
            (24, 1694, -14),
            (2, 1683, -21),
            (-16, 1680, -14),
            (-37, 1663, -6),
            (-51, 1637, 8),
        ],
    ),
    (
        8.0,
        156,
        0.04,
        [
            (101, 1631, -41),
            (127, 1641, -40),
            (129, 1658, -44),
            (113, 1671, -46),
            (83, 1674, -53),
            (53, 1681, -43),
            (19, 1678, -44),
            (-8, 1668, -49),
        ],
    ),
    (
        7.0,
        143,
        -0.01,
        [
            (101, 1638, -32),
            (119, 1652, -46),
            (118, 1664, -61),
            (100, 1661, -65),
            (84, 1643, -69),
            (63, 1634, -75),
            (41, 1641, -77),
            (28, 1641, -67),
        ],
    ),
)


# Running waves at either temple, sweeping back from the face. The ear
# remains open right up to the helix, with a much shorter sideburn.
_TEMPLES = (
    (
        9.0,
        135,
        0.12,
        [
            (65, 1662, 41),
            (48, 1679, 52),
            (23, 1678, 55),
            (4, 1672, 53),
            (-16, 1659, 56),
            (-24, 1645, 61),
            (-37, 1637, 54),
            (-48, 1621, 43),
        ],
    ),
    (
        8.0,
        141,
        0.11,
        [
            (90, 1645, 53),
            (79, 1665, 60),
            (54, 1669, 65),
            (29, 1656, 73),
            (15, 1651, 74),
            (-9, 1650, 65),
            (-29, 1632, 61),
            (-41, 1604, 57),
        ],
    ),
    (
        8.0,
        153,
        0.08,
        [
            (106, 1633, 45),
            (117, 1648, 52),
            (101, 1652, 66),
            (82, 1647, 77),
            (58, 1637, 81),
            (41, 1642, 82),
            (27, 1640, 82),
            (7, 1619, 81),
            (-25, 1602, 70),
        ],
    ),
    (
        7.0,
        152,
        0.09,
        [
            (97, 1620, 52),
            (103, 1633, 61),
            (85, 1631, 78),
            (69, 1628, 85),
            (52, 1627, 86),
            (26, 1618, 84),
            (12, 1619, 81),
            (-13, 1614, 74),
            (-28, 1598, 68),
        ],
    ),
    (
        7.0,
        147,
        0.06,
        [
            (84, 1604, 60),
            (92, 1619, 73),
            (79, 1614, 81),
            (62, 1609, 85),
            (43, 1611, 88),
            (27, 1602, 84),
            (13, 1591, 78),
            (-6, 1589, 73),
            (-31, 1581, 57),
        ],
    ),
    (
        6.0,
        123,
        -0.02,
        [
            (73, 1584, 66),
            (74, 1596, 71),
            (65, 1597, 78),
            (54, 1594, 82),
            (38, 1595, 85),
            (25, 1602, 86),
            (8, 1603, 82),
            (-17, 1592, 75),
            (-31, 1578, 69),
        ],
    ),
    (
        6.0,
        117,
        -0.06,
        [
            (76, 1572, 66),
            (74, 1585, 76),
            (62, 1589, 81),
            (49, 1585, 84),
            (35, 1589, 84),
            (20, 1588, 81),
            (6, 1577, 78),
            (0, 1565, 78),
            (-12, 1556, 72),
        ],
    ),
    (
        5.0,
        97,
        -0.19,
        [
            (70, 1598, 66),
            (67, 1591, 78),
            (64, 1579, 78),
            (60, 1574, 76),
            (60, 1567, 74),
            (63, 1560, 73),
            (63, 1554, 69),
        ],
    ),
    (
        4.0,
        91,
        -0.15,
        [
            (76, 1596, 64),
            (77, 1581, 74),
            (72, 1573, 76),
            (67, 1568, 76),
            (66, 1559, 74),
            (71, 1551, 69),
        ],
    ),
    (
        6.0,
        117,
        -0.08,
        [
            (23, 1621, 69),
            (5, 1617, 82),
            (-3, 1604, 83),
            (-5, 1586, 82),
            (1, 1570, 81),
            (-1, 1557, 77),
            (-8, 1546, 70),
            (-9, 1530, 67),
        ],
    ),
    (
        5.0,
        97,
        -0.12,
        [
            (21, 1597, 68),
            (11, 1582, 77),
            (8, 1567, 81),
            (1, 1551, 80),
            (-5, 1537, 75),
            (-11, 1524, 66),
            (-8, 1516, 57),
        ],
    ),
)


def _occiput(rng):
    """Overlapping curls under the occipital ridge shorten towards the neck."""
    # Meridians measured on the head, plus the loft of each section.
    # The high fibres turn *over* the skull before the lower set wraps
    # from behind the ears. Preserve the centre of the neck below them.
    heights = [
        1480.0,
        1500.0,
        1520.0,
        1540.0,
        1560.0,
        1580.0,
        1600.0,
        1620.0,
        1640.0,
        1660.0,
        1670.0,
        1680.0,
        1690.0,
    ]
    rear = [59.0, 64.0, 70.0, 79.0, 88.0, 95.0, 98.0, 94.0, 85.0, 70.0, 58.0, 41.0, 29.0]
    side = [60.0, 64.0, 67.0, 75.0, 81.0, 84.0, 87.0, 87.0, 81.0, 69.0, 55.0, 38.0, 27.0]
    for layer, count in enumerate([14, 17]):
        angles = np.linspace(-1.27, 1.27, count)
        ages = np.linspace(0.0, 1.0, 8)
        for i, phi in enumerate(angles):
            shift = rng.uniform(-0.041, 0.041)
            phase = rng.uniform(-np.pi, np.pi)
            start = (1683.0 if layer == 0 else 1611.0) + rng.uniform(-7.0, 6.0)
            end = (1556.0 if layer == 0 else 1501.0) + 17.0 * (abs(phi) / 1.27) ** 2
            end += rng.uniform(-6.0, 8.0)
            y = start + (end - start) * ages
            yaw = phi + shift + 0.141 * np.sin(ages * 7.37 + phase) - 0.197 * (1.0 - ages)
            r = (
                np.interp(y, heights, rear) * np.cos(yaw) ** 2
                + np.interp(y, heights, side) * np.sin(yaw) ** 2
            )
            r += 2.13 * np.sin(13.71 * ages + phase) - 14.0 * np.exp(-22.0 * ages)
            q = np.stack((35.0 - r * np.cos(yaw), y, r * np.sin(yaw)), axis=1)
            lock = bundle(
                rng,
                9.1 if layer == 0 else 7.3,
                77 if layer == 0 else 61,
                q,
                steps=19,
                light=-0.054 if layer else 0.013,
            )
            if layer:
                # Curl the tips back into the neck. The outer line is
                # gently convex in profile, even as the head tilts down.
                x, y, z = np.moveaxis(lock[0], 2, 0)
                edge = ramp(1532.0, 1498.0, y) * ramp(22.0, -18.0, x)
                x += 6.7 * edge
                z *= 1.0 - 0.061 * edge
            yield lock


def _whorl(rng):
    # Irregular crossing hairs are sparse enough to catch the sunset
    # without creating a hard line where the fringe turns over.
    for i, (_, _, _, knots) in enumerate(_LIFT):
        q = np.asarray(knots, dtype=float)
        q[1:, 0] += 3.78 * ramp(91.0, 137.0, q[1:, 0])
        q[1:, 1] += 4.81 + 3.17 * np.sin(q[1:, 2] * 0.147 + i)
        q[:, 2] += 5.94 * np.sin(np.arange(len(q)) * 1.41 + i * 0.79)
        yield bundle(rng, 9.17, 26, q, light=0.19, loose=True, steps=31)
    for sign in (-1, 1):
        for i, (_, _, _, knots) in enumerate(_TEMPLES[:7]):
            q = np.array(knots, dtype=float)
            q[:, 1] += 4.39 * np.sin(np.arange(len(q)) * 1.461 + i * 2.091)
            q[:, 2] = sign * (q[:, 2] + ramp(57.0, 76.0, q[:, 2]) * (3.87 + i % 3))
            yield bundle(rng, 7.61, 26, q, light=0.217, loose=True, steps=27)
    for q in (
        [
            (115, 1639, 32),
            (120, 1640, 44),
            (114, 1631, 53),
            (97, 1628, 61),
            (87, 1637, 75),
            (66, 1647, 77),
        ],
        [
            (108, 1634, 41),
            (123, 1639, 49),
            (124, 1653, 53),
            (109, 1667, 51),
            (93, 1672, 45),
            (66, 1681, 59),
        ],
        [
            (117, 1642, -18),
            (134, 1658, -22),
            (137, 1673, -6),
            (124, 1683, 7),
            (106, 1681, 18),
            (93, 1674, 39),
        ],
        [(100, 1637, -40), (120, 1631, -51), (116, 1621, -54), (106, 1611, -61), (84, 1612, -69)],
        [
            (109, 1644, 23),
            (121, 1643, 36),
            (132, 1654, 32),
            (133, 1664, 16),
            (122, 1673, 9),
            (115, 1671, -4),
        ],
        [
            (65, 1629, 64),
            (64, 1611, 84),
            (66, 1602, 88),
            (52, 1594, 86),
            (46, 1598, 85),
            (25, 1608, 82),
        ],
        [
            (58, 1626, -65),
            (65, 1611, -85),
            (61, 1596, -87),
            (50, 1594, -84),
            (42, 1601, -86),
            (17, 1608, -87),
        ],
    ):
        yield bundle(rng, 4.71, 27, q, light=0.122, loose=True, steps=19)


@lru_cache(maxsize=2)
def _modern(loose=False):
    """Keep the same part, curls and temples from the pool to the shore."""
    from walker_portrait import traveller

    rng = np.random.default_rng(815531)
    layers = stubble(traveller(), rng, False)
    paths = []
    for spread, count, light, knots in _LIFT:
        paths.append(bundle(rng, spread, count, knots, light=light, steps=25))
    for sign in (-1, 1):
        for spread, count, light, knots in _TEMPLES:
            q = np.asarray(knots, dtype=float)
            if sign < 0:
                u = np.linspace(0.0, 1.0, len(q))
                q[:, 0] += 3.71 * np.sin(7.4 * u)
                q[:, 1] += 3.86 * np.sin(6.31 * u + 1.31)
                q[:, 2] *= -0.99
            paths.append(bundle(rng, spread, count, q, light=light, steps=22))
    rear = list(_occiput(rng))
    paths.extend(_whorl(rng))
    tones = ("38231a", "492f21", "5a3d2c", "634837", "735541", "896c52")
    for p, *_ in paths:
        x, y, z = np.moveaxis(p, 2, 0)
        temple = ramp(1572.0, 1616.0, y) * ramp(-6.0, 39.0, x) * ramp(57.0, 86.0, abs(z))
        z *= 1.0 + (0.063 + 0.017 * np.tanh(z * 0.07)) * temple
        x += 6.14 * ramp(18.0, -35.0, x) * ramp(1524.0, 1642.0, y)
        x -= 6.42 * ramp(119.0, 148.0, x)
        x += 12.7 * ramp(53.0, -16.0, x) * ramp(1633.0, 1681.0, y)
        # Roll the inner section back. A hollow beneath the outer curls
        # keeps a strong side light from turning the crest into a single
        # smooth surface as the head turns.
        fold = ramp(107.0, 143.0, x) * ramp(1645.0, 1661.0, y) * ramp(66.0, 41.0, abs(z))
        x -= 14.3 * fold
        y -= 3.91 * fold
        # Open up the parting without cutting a straight line. The
        # smallest hairs below still emerge on the actual forehead.
        part = np.exp(-(((z + 34.0) / 9.81) ** 2))
        brow = ramp(91.0, 127.0, x) * ramp(1664.0, 1638.0, y)
        y += (5.91 + 7.61 * part) * brow
        x -= 0.68 * brow
        # Loose tips are shorter around the angled cut at the neck.
        nape = ramp(1539.0, 1480.0, y)
        y += 12.0 * nape
        x -= 7.61 * ramp(1571.0, 1523.0, y) * ramp(-27.0, 6.0, x)
    paths.extend(rear)
    paths.extend(_forelock(rng))
    paths.extend(_curl(rng))
    if loose:
        # The damp crest breaks down into uncombed clumps. Let the
        # longer sides fall under their own weight and meet the lengths
        # at the back. Do this before deriving surface normals, tangents
        # or optical density, so the first wet glint follows each curl.
        for path, *_ in paths:
            x, y, z = np.moveaxis(path, 2, 0)
            u = np.linspace(0.0, 1.0, path.shape[1])[None, :]
            wave = np.sin(z * 0.123 + 0.71 * np.sin(0.087 * x)) + 0.483 * np.sin(
                0.196 * z + 0.053 * x
            )
            lift = ramp(1638.0, 1701.0, y)
            flank = ramp(47.0, 72.0, abs(z)) * ramp(93.0, 38.0, x)
            drag = (0.833 + 0.347 * wave) * flank * u**1.41
            x -= 5.17 * lift + 16.9 * drag
            y -= (11.4 - 3.1 * wave) * lift + 12.4 * drag
            z += lift * (8.61 + 2.18 * wave)
            z += np.sign(z) * drag * (7.41 + 4.09 * np.sin(0.093 * y))
    _soft_roots(paths, traveller(), False)
    return layers + dressed(paths, tones, False)


def _forelock(rng):
    # A shorter lock turns forward from the part before falling back over
    # the crown. The crest, side and escaping hairs have separate radii.
    for i, controls in enumerate(
        (
            [
                (114, 1647, -27),
                (134, 1651, -27),
                (144, 1666, -21),
                (147, 1675, -7),
                (145, 1678, 12),
                (140, 1674, 31),
                (124, 1660, 41),
                (103, 1651, 57),
                (88, 1658, 72),
            ],
            [
                (116, 1644, 18),
                (131, 1649, 33),
                (134, 1661, 43),
                (128, 1672, 54),
                (113, 1677, 58),
                (108, 1664, 62),
                (93, 1659, 73),
                (63, 1651, 81),
            ],
            [
                (116, 1645, -1),
                (139, 1653, 5),
                (150, 1666, 16),
                (143, 1677, 33),
                (128, 1683, 44),
                (114, 1673, 43),
                (100, 1661, 57),
                (72, 1660, 69),
            ],
            [
                (98, 1632, 41),
                (112, 1638, 53),
                (107, 1631, 58),
                (91, 1626, 68),
                (82, 1624, 75),
                (65, 1627, 84),
                (51, 1637, 81),
            ],
        )
    ):
        yield bundle(
            rng,
            5.1 if i < 3 else 3.6,
            126 if i < 3 else 57,
            controls,
            light=0.181 if i == 0 else 0.093,
            steps=25,
        )
        yield bundle(rng, 7.3 if i < 3 else 5.3, 26, controls, light=0.16, loose=True, steps=25)


def _curl(rng):
    # A softer curl peeks above the part. Shorter hairs break the line
    # across his right temple. S-shaped turns meet the pinna from behind.
    for q in (
        [
            (110, 1649, -32),
            (129, 1653, -34),
            (144, 1667, -29),
            (146, 1679, -18),
            (143, 1684, 6),
            (129, 1681, 27),
            (118, 1674, 44),
            (115, 1651, 55),
            (123, 1646, 46),
        ],
        [
            (115, 1647, 13),
            (135, 1645, 32),
            (145, 1652, 42),
            (143, 1664, 52),
            (134, 1675, 54),
            (121, 1683, 42),
            (109, 1676, 42),
            (103, 1660, 48),
            (88, 1654, 66),
        ],
        [
            (117, 1642, -12),
            (136, 1647, -1),
            (151, 1654, 8),
            (153, 1662, 13),
            (148, 1676, 22),
            (132, 1688, 37),
            (110, 1687, 51),
            (96, 1667, 64),
        ],
        [
            (107, 1641, 31),
            (121, 1643, 43),
            (134, 1647, 45),
            (141, 1656, 43),
            (139, 1668, 42),
            (134, 1675, 49),
            (117, 1678, 51),
            (103, 1661, 55),
        ],
        [
            (111, 1636, 33),
            (123, 1633, 45),
            (117, 1627, 50),
            (101, 1624, 61),
            (79, 1633, 81),
            (50, 1642, 91),
            (26, 1646, 87),
            (12, 1631, 84),
        ],
        [
            (86, 1612, -48),
            (99, 1614, -64),
            (104, 1629, -71),
            (95, 1649, -67),
            (77, 1656, -71),
            (49, 1643, -92),
            (27, 1644, -91),
            (31, 1661, -86),
        ],
    ):
        yield bundle(rng, 4.1, 41, q, light=0.335, steps=25)
        yield bundle(rng, 5.7, 27, q, light=0.216, loose=True, steps=24)
    for q in (
        [(112, 1641, 31), (127, 1644, 39), (130, 1636, 47), (126, 1626, 48), (117, 1622, 49)],
        [(114, 1645, 16), (133, 1647, 28), (132, 1640, 35), (123, 1636, 42), (117, 1634, 51)],
        [(114, 1643, 38), (126, 1649, 51), (114, 1647, 58), (103, 1634, 62), (108, 1626, 60)],
        [(116, 1642, -7), (134, 1647, -1), (141, 1642, 8), (135, 1640, 18), (127, 1644, 23)],
    ):
        yield bundle(rng, 3.1, 19, q, light=0.087, loose=True, steps=17)
    for sign in (-1, 1):
        for i, controls in enumerate(
            (
                [
                    (24, 1651, 55),
                    (11, 1657, 72),
                    (-3, 1638, 75),
                    (-21, 1620, 67),
                    (-24, 1597, 65),
                    (-23, 1586, 64),
                ],
                [
                    (14, 1629, 58),
                    (14, 1632, 78),
                    (-2, 1624, 79),
                    (-16, 1608, 76),
                    (-23, 1586, 72),
                    (-18, 1572, 69),
                ],
                [
                    (-12, 1634, 36),
                    (-31, 1622, 51),
                    (-44, 1606, 43),
                    (-46, 1589, 41),
                    (-43, 1567, 37),
                    (-36, 1552, 41),
                ],
                [
                    (-11, 1590, 41),
                    (-28, 1591, 61),
                    (-37, 1579, 59),
                    (-35, 1552, 54),
                    (-30, 1539, 54),
                    (-34, 1519, 42),
                ],
                [
                    (19, 1589, 61),
                    (5, 1573, 83),
                    (-2, 1557, 76),
                    (0, 1543, 74),
                    (10, 1534, 72),
                    (14, 1527, 69),
                ],
                [
                    (17, 1568, 55),
                    (6, 1562, 71),
                    (2, 1548, 69),
                    (5, 1532, 64),
                    (9, 1528, 63),
                    (15, 1525, 62),
                ],
                [
                    (12, 1562, 43),
                    (5, 1548, 62),
                    (-1, 1529, 65),
                    (0, 1521, 59),
                    (8, 1514, 55),
                    (13, 1510, 51),
                ],
                [
                    (14, 1547, 36),
                    (5, 1531, 57),
                    (-6, 1517, 58),
                    (-5, 1506, 48),
                    (3, 1503, 48),
                    (9, 1507, 52),
                ],
            )
        ):
            q = np.array(controls, dtype=float)
            q[:, 2] *= sign
            yield bundle(
                rng, 6.4 if i < 4 else 4.4, 56, q, light=0.037 if i < 4 else -0.119, steps=17
            )
    # A shorter, darker roll on the underside catches the low view from
    # the flowers. Only the thin outer ends silhouette against the sky.
    inner = [
        (112, 1644, -35),
        (132, 1659, -28),
        (139, 1670, -20),
        (138, 1675, -6),
        (124, 1673, 11),
        (107, 1679, 31),
        (93, 1672, 44),
        (72, 1661, 62),
    ]
    yield bundle(rng, 6.4, 107, inner, light=-0.061, steps=22)
