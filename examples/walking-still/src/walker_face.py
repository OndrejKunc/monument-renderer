"""Walking Still • brows, eyes, beard and windswept locks."""

import numpy as np

from monument.geometry import ball, join
from monument.space import T, S, unit, v
from walker_form import HEAD, ramp
from walker_mesh import strands
from walker_portrait import HISTORY


def fur(
    actor,
    mask,
    n,
    length,
    radius,
    pigment,
    direction,
    *,
    mesh=None,
    seed=443,
    sides=4,
    flare=0.21,
    shade=103,
    bone=HEAD,
    jitter=0.29,
    comb=None,
):
    """Emit individually tapered locks along a groomed field on the actual skin."""
    rng = np.random.default_rng(seed)
    mesh = actor.mesh if mesh is None else mesh
    f = mesh.indices
    p = mesh.data[:, :3]
    face = f[mask[f].sum(1) >= 2]
    tri = p[face]
    if not len(tri):
        return
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    ids = face[rng.choice(len(tri), n, p=area / area.sum())]
    u = rng.exponential(size=(n, 3)).astype("f")
    uv = (u / u.sum(1, keepdims=True))[:, :, None]
    root = (p[ids] * uv).sum(1)
    normal = unit((mesh.data[ids, 3:6] * uv).sum(1))
    guide = direction(root, normal)
    L = length(root) if callable(length) else np.ones(n) * length
    L *= rng.uniform(0.72, 1.23, n)
    width = rng.uniform(0.56, 1.36, n) * radius
    guide = guide - normal * (normal * guide).sum(1, keepdims=True)
    along = unit(unit(guide) + rng.normal(size=(n, 3)) * jitter * 0.34)
    turn = np.cross(normal, along)
    angle = rng.uniform(0.0, 2 * np.pi, (n, 1))
    u = np.linspace(0, 1, 7 if radius < 0.002 else 10)[None, :, None]
    span = u * L[:, None, None]
    phase = angle[:, :, None]
    depth = (0.25 - 1.6 * np.exp(-11 * u)) * width[:, None, None] + span * (
        flare * (1.0 - u) + 0.008
    )
    if shade == 103 and np.mean(root[:, 1]) > 1.543:
        depth -= 0.21 * span**2 / 0.083
    curl = span * (0.086 * np.sin(7.81 * u + phase) + 0.041 * np.sin(13.71 * u + phase))
    path = (
        root[:, None, :]
        + along[:, None, :] * span
        + normal[:, None, :] * depth
        + turn[:, None, :] * curl
    )
    path[:, :, 1] -= 0.264 * span[:, :, 0] * u[:, :, 0]
    if comb is not None:
        comb(path, root)
    r = (
        width[:, None]
        * np.power(0.001 + 1 - u[:, :, 0], 0.74)
        * (0.59 + 0.53 * np.sin(np.pi * u[:, :, 0]))
    )
    ao = (0.55 + 0.45 * u[:, :, 0]) * rng.uniform(0.66, 1.14, (n, 1))
    shape = strands(path, r, sides, 0.73, ao)
    mat = actor.material(shade, pigment, 0, 0.49, wear=0.16)
    if bone is None:
        actor.cloth(shape, mat)
    else:
        actor.sew(shape, mat, bone)


def _forehead(mesh, points, delta, sign):
    """First intersection, casting in from the front of the brow ridge.

    A plain nearest-neighbour query also hits the folds underneath the
    ridge and the back wall of the eye socket.
    """
    from scipy.spatial import cKDTree

    x, y, z = mesh.data[:, :3].T
    mask = (y - delta > 1.564) & (y - delta < 1.618) & (z * sign > 0.0) & (x > 0.069)
    f = mesh.indices[mask[mesh.indices].any(1)]
    pos = mesh.data[f, :3].astype(float)
    uv = pos[:, :, 1:].mean(1)
    ids = cKDTree(uv).query(points, k=51)[1]
    a, b, c = np.moveaxis(pos, 1, 0)
    ab, ac = b - a, c - a
    determinant = ab[:, 1] * ac[:, 2] - ab[:, 2] * ac[:, 1]
    safe = np.where(np.abs(determinant) > 1.0e-12, determinant, 1.0e-12)
    dx = points[:, :, None, :] - a[ids, 1:]
    u = (dx[..., 0] * ac[ids, 2] - dx[..., 1] * ac[ids, 1]) / safe[ids]
    v0 = (dx[..., 1] * ab[ids, 1] - dx[..., 0] * ab[ids, 2]) / safe[ids]
    value = a[ids, 0] + u * ab[ids, 0] + v0 * ac[ids, 0]
    valid = (u > -0.001) & (v0 > -0.001) & (u + v0 < 1.001)
    px = np.max(np.where(valid, value, 0.0), axis=-1)
    missing = px < 0.079
    if missing.any():
        fallback = np.mean(pos[ids[missing, :5], :, 0], axis=2).max(1)
        px[missing] = fallback
    return px


def face(actor, style="rough"):
    a = actor.form
    woman = actor.woman
    delta = a.eye[1] - 1.57371
    from walker_elysian import model

    surface = model() if woman else actor.mesh
    x, y, z = surface.data[:, :3].T
    h = y - delta
    sides = abs(z)
    historical = actor.name in HISTORY

    # Embedded eyes with a shallow cornea, limbal ring and catchlight layer.
    for sign in (-1, 1):
        centre = a.eye * v([1, 1, sign])
        eye_size = S(0.01212, 0.01212, 0.01323 if woman else 0.01331)
        eyeball = ball(52, 30).place(T(centre) @ eye_size)
        actor.sew(
            eyeball, actor.material(101, "e2c8a9", 0, 0.18, 0, 0.027, float(sign), int(woman)), HEAD
        )

    eyelids(actor)

    # Each fibre bends over the superciliary ridge. Fit the surface at
    # every point along its length so the hairs can turn at the tail.
    from scipy.interpolate import PchipInterpolator

    brow = []
    rng = np.random.default_rng(576)
    for sign in (-1, 1):
        count = 402 if woman else 588
        clock = np.linspace(0.0, 1.0, 7)[None, :]
        stations = np.array([-0.13, 0.0, 0.21, 0.43, 0.659, 0.84, 1.0, 1.16])
        heights = (
            [9.8, 13.23, 14.61, 16.71, 18.19, 17.91, 14.59, 12.1]
            if woman
            else [7.2, 9.76, 10.77, 11.79, 12.69, 12.14, 10.54, 8.9]
        )
        arch = PchipInterpolator(stations, heights)
        shaft = rng.uniform(-0.029, 0.911, (count, 1))
        width = 2.117 if woman else 3.11
        fan = np.clip(rng.normal(size=(count, 1)), -1.29, 1.68) * width
        start = 0.24 + 0.76 * ramp(0.347, -0.1, shaft)
        side = 1.0 - ramp(0.42, 1.05, shaft)
        along = rng.uniform(0.059, 0.234, (count, 1))
        t = shaft + along * clock * (1.0 - 0.472 * start)
        t += 0.0161 * clock * np.sin(3.12 * clock + fan)
        t += 0.017 * ramp(0.347, -0.1, shaft) * np.sin(0.71 * fan + 4.3 * clock)
        zaxis = 14.1 + 42.1 * t if woman else 12.36 + 45.74 * t
        zaxis += rng.normal(0.0, 0.717, (count, 1)) + sign * (0.39 - 0.16 * shaft)
        falloff = (
            (0.83 + 0.19 * side) * (0.93 - 0.514 * clock) * (0.977 - 0.259 * ramp(0.71, 1.0, t))
        )
        lean = 0.984 * side * start + 2.05 * ramp(0.281, 0.017, shaft)
        lean = lean + rng.normal(0.231, 0.929, (count, 1)) - 0.694 * ramp(0.61, 1.0, t)
        height = arch(t) + fan * falloff + lean * (clock - 0.263)
        height += 0.519 * np.sin(3.3 * clock + fan) + 0.277 * np.sin(11.9 * t + 0.75 * sign)
        height += sign * (0.139 + 0.323 * shaft + 0.18 * np.sin(6.11 * t))
        height += 0.417 * np.sin(np.pi * clock)
        height += 0.491 * np.cos(1.47 * fan + 3.1 * clock + 117.0 * shaft)
        transverse = np.stack((a.eye[1] + 0.001 * height, sign * 0.001 * zaxis), axis=-1)
        px = _forehead(surface, transverse, delta, sign)
        depth = (0.077 + 0.533 * np.sin(2.56 * clock) + 0.21 * clock) * rng.uniform(
            0.713, 1.51, (count, 1)
        )
        px += 0.001 * depth
        points = np.concatenate((px[..., None], transverse), axis=-1)
        radius = (
            rng.uniform(0.000061, 0.000136, (count, 1))
            * (1.0 - 0.91 * clock)
            * ramp(1.134, 0.961, t)
        )
        if woman:
            radius *= 0.662 * (0.473 + 0.527 * ramp(-0.034, 0.261, shaft))
        else:
            radius *= 0.861 * (0.676 + 0.324 * ramp(-0.047, 0.182, shaft))
        brow.append(strands(points, radius, 4))
    brow_tint = "906747" if woman else "694932"
    brow_mesh = join(*brow)
    if historical and actor.name not in {"pond", "savanna", "fire", "palms"}:
        from walker_closeups import _brows

        brow_mesh = _brows(brow_mesh, False)
        brow_tint = "8b633d"
    actor.sew(brow_mesh, actor.material(103, brow_tint, rough=0.69, opt=1), HEAD)

    if historical:
        from walker_ancestry import styling

        styling(actor)
        return
    from walker_groom import scalp

    scalp(actor)
    if woman:
        return
    from walker_ancestry import _beard

    for beard, tint in _beard("modern"):
        actor.sew(beard, actor.material(103, tint, rough=0.711, wear=0.16), HEAD)


def eyelids(actor):
    """Eyelashes rooted in the moving tarsal rim of the actual face.

    Each eyelash inherits a single position key from the anatomical survey.
    Its tip rolls down slightly further than its root as the lid descends.
    """
    from walker_portrait import orbital
    from scipy.interpolate import PchipInterpolator

    rng = np.random.default_rng(763418)
    a = actor.form
    woman = actor.woman
    stations, up, lower, closed = orbital(woman)
    front = orbital(woman, depth=True)[0]
    margin = PchipInterpolator(stations, np.stack((front, up, closed), axis=1))
    for sign in (-1, 1):
        centre = a.eye * v([1.0, 1.0, sign])
        n = 122 if woman else 84
        span = (-11.81, 12.61) if woman else (-11.31, 12.5)
        root = np.linspace(*span, n)[:, None] + rng.uniform(-0.176, 0.176, (n, 1))
        x, y, h = np.moveaxis(margin(root), 2, 0)
        t = np.linspace(0, 1, 7)[None, :]
        length = rng.uniform(2.4, 5.43, (n, 1)) * (1.581 if woman else 1.0)
        if woman:
            length *= 0.74 + 0.347 * ramp(-8.0, 7.0, root)
            length *= 1.0 - 0.287 * ramp(8.13, 13.7, root)
        width = rng.uniform(0.669, 1.17, (n, 1))
        bias = rng.uniform(-0.093, 0.218, (n, 1))
        bias += 0.046 * np.sin(3.76 * root + 0.43 * sign)
        xn = x - 0.131 + length * t * (1.0 - 0.214 * t)
        yn = y + 0.41 + length * t * (-0.327 + (0.759 if woman else 0.672) * t)
        zn = root + length * t * (root * (0.039 if woman else 0.037) + bias)
        path = centre + np.stack((xn, yn, zn), axis=2) * v([0.001, 0.001, sign * 0.001])
        width *= 1.0 - 0.519 * ramp(9.1, 12.6, root) * woman
        lashes = strands(path, (0.000121 if woman else 0.000106) * (1.01 - t) ** 0.795 * width, 4)
        # 29 marks the same blink position key as the face. The low
        # bits, normally a second normal, hold the exposed lash length
        # in 1/128 mm. Rotate around the root *after* following the
        # margin. The free tip can travel farther than the 11 mm key.
        arc = 13.41 - 0.032 * root**2 - 0.151 * root - 0.026 * (h + 1.6) ** 2
        push = (arc - x) * 0.713 * ramp(4.1, 10.4, x) + 0.263 + 0.517 * t
        drop = h - y - 0.381
        a0 = np.clip(np.rint(32 + 8 * push), 0, 63).astype(np.uint32)
        b0 = np.clip(np.rint(64 + 128 * drop / 22), 0, 127).astype(np.uint32)
        reach = np.clip(np.rint(128 * t * length), 0, 2047).astype(np.uint32)
        lashes.data[:, 6] = (HEAD << 19) | (29 << 14) | (127 << 7)
        lashes.data[:, 7] = np.repeat((a0 << 18) | (b0 << 11) | reach, 4)
        if actor.name in HISTORY:
            from walker_closeups import _upper

            lashes = _upper(lashes)
        actor.sew(
            lashes, actor.material(122, "67402a" if woman else "4a2d24", rough=0.62, arg=int(woman))
        )
