"""Ankle, arch, extensor tendons, skin hairs and water held by the first step.

Sculpt before skinning. The form's original heel/toe landmarks and weights
remain the contact solver's reference. Nothing here changes the gait clock.
"""

import numpy as np

from monument.geometry import Shape, gridcols, normals
from monument.space import unit
from walker_form import COUNT, pack, ramp
from walker_mesh import refined_ends, strands


def bell(t):
    return np.exp(-t * t)


def sculpt(mesh, form):
    # The upper part of the calf has less than a tenth as many polygons as
    # the toes. Refine both sides of each affected edge before displacement.
    for low, high in ((0.046, 0.613), (0.034, 0.49)):
        h = mesh.data[:, 1]
        mesh = refined_ends(mesh, (h > low) & (h < high))
    select = mesh.data[:, 1] < 0.596
    p = mesh.data[select, :3].copy() * 1000.0
    x, y, z = p.T
    normal = mesh.data[select, 3:6]
    nx, ny, nz = normal.T
    side = np.sign(z)
    outside = side * nz
    # A bent trace from patella along the crest of the tibia. The lateral
    # head sits higher. Two tapering planes meet the Achilles at the heel.
    tibia = np.interp(y, [67, 145, 320, 458, 579], [172, 171, 157, 129, 117])
    front = ramp(0.1, 0.77, nx)
    back = ramp(-0.15, -0.82, nx)
    lateral = ramp(0.07, 0.82, outside)
    medial = ramp(-0.13, -0.81, outside)
    d = np.abs(z) - tibia
    ridge = d + 6.4 + 5.9 * np.sin((y - 124.0) * 0.0091)
    amount = (
        (3.9 * bell(ridge / 9.0) - 1.6 * bell((ridge - 10.0) / 6.0))
        * front
        * bell((y - 287.0) / 158.0)
    )
    amount += 3.8 * front * bell((ridge - 23.0) / 18.0) * bell((y - 308.0) / 125.0)
    amount += 5.1 * bell((y - 456.0) / 26.0) * front * bell((d + 1.0) / 23.0)
    amount -= 1.64 * bell((y - 415.0) / 14.0) * front
    amount += 6.22 * bell((y - 333.0) / 81.0) * (0.74 * lateral + 0.53 * back)
    amount += 7.27 * bell((y - 297.0) / 81.0) * (0.78 * medial + 0.44 * back)
    amount -= (
        3.0 * bell((x + 59.0 - (y - 317.0) * 0.131) / 13.0) * bell((y - 285.0) / 101.0) * lateral
    )
    amount += 4.13 * bell((y - 204.0) / 64.0) * lateral * bell((x + 75.0) / 23.0)
    amount += 2.79 * bell((y - 177.0) / 95.0)
    amount += 3.77 * bell((y - 134.0) / 77.0) * back * bell((d - 1.0) / 9.0)
    amount -= 2.2 * bell((y - 124.0) / 53.0) * back * bell((abs(d) - 13.5) / 7.6)
    # The two ankle bones sit at different heights. The Achilles tendon
    # narrows behind them, distinct from the upper edge of the heel pad.
    amount += 4.7 * (
        lateral * bell((y - 64.0) / 14.5) * bell((x + 57.0) / 14.0)
        + medial * bell((y - 80.0) / 13.0) * bell((x + 44.0) / 13.0)
    )
    amount += 2.95 * bell((y - 76.0) / 42.0) * (lateral + medial) * bell((x + 46.0) / 50.0)
    amount -= 1.37 * bell((y - 92.0) / 9.3) * bell((x + 61.0) / 13.0) * lateral
    amount += 2.03 * bell((y - 43.0) / 24.0) * bell((x + 86.0) / 26.0)
    # Work in the foot's own frame. Keep the plantar plane and the hinge
    # stationary. The first metatarsal has a wide head and a deeper pad.
    axis = unit((form.toe - form.ankle)[[0, 2]])
    along, across = axis
    u = (x + 52.0) * along + (abs(z) - 176.0) * across
    w = (abs(z) - 176.0) * along - (x + 52.0) * across
    upper = ramp(0.19, 0.79, ny) * ramp(96.0, 57.0, y)
    broad = ramp(96.0, 42.0, y) * ramp(21.0, 119.0, u)
    girth = 0.089 * w * broad + 0.054 * w * bell((x + 66.0) / 32.0) * bell((y - 56.0) / 39.0)
    length = 4.4 * ramp(95.0, 188.0, u) * ramp(63.0, 16.0, y)
    x += along * length - across * girth
    z += side * (across * length + along * girth)
    amount += 2.37 * broad * upper * (0.42 + 0.58 * bell((w + 22.0) / 12.0))
    amount += 2.63 * bell((u - 124.0) / 16.0) * bell((w + 27.0) / 11.0) * upper
    amount -= 1.21 * bell((u - 145.0 + 0.14 * w) / 5.8) * upper
    for target, start, relief in (
        (-22, -12, 1.97),
        (3, -7, 1.51),
        (18, 1, 1.38),
        (33, 8, 1.13),
        (46, 15, 0.93),
    ):
        track = start + (target - start) * ramp(14.0, 156.0, u)
        groove = w - track
        tendon = bell(groove / 3.5) - 0.28 * bell((abs(groove) - 4.71) / 2.21)
        amount += 0.538 * relief * tendon * upper * bell((u - 86.0) / 54.0)
    # A superficial winding vein over the extensor fan and lateral ankle.
    arch = 104.0 - 0.374 * w + 3.4 * np.sin(0.188 * w) + 1.2 * np.sin(0.347 * w)
    amount += 0.77 * bell((u - arch) / 2.93) * upper * bell((w - 8.0) / 38.0)
    line = x + 26.0 + 0.29 * (y - 68.0) + 2.7 * np.sin(0.124 * y) + 1.3 * np.sin(0.43 * y)
    amount += 0.73 * bell(line / 3.1) * lateral * bell((y - 111.0) / 69.0)
    amount += (
        0.96 * bell((line - 5.0 - 0.13 * (y - 98.0)) / 4.1) * lateral * bell((y - 198.0) / 73.0)
    )
    amount *= ramp(1.7, 14.0, y) * ramp(586.0, 512.0, y)
    mesh.data[select, :3] = (p + normal * amount[:, None]) * 0.001
    mesh.data[select, 3:6] = normals(mesh.data[:, :3], mesh.indices)[select]
    return mesh


def samples(mesh, n, good, rng):
    # Bind the whole filament to its actual barycentric root. Reconstruct
    # the four joint weights before interpolating, never interpolate codes.
    faces = mesh.indices
    ids = faces[np.all(good[faces], axis=1)]
    a, b, c = np.moveaxis(mesh.data[ids, :3], 1, 0)
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1).astype("d")
    tri = ids[rng.choice(len(ids), n, p=area / area.sum())]
    alpha = rng.dirichlet([1.0, 1.0, 1.0], n).astype("f")
    data = mesh.data[tri]
    root = (data[:, :, :3] * alpha[:, :, None]).sum(1)
    normal = unit((data[:, :, 3:6] * alpha[:, :, None]).sum(1))
    codes = data[:, :, 6:8].astype(np.int32)
    index = np.stack((codes >> 19, (codes >> 14) & 31), axis=3)
    weights = np.stack(((codes >> 7) & 127, codes & 127), axis=3)
    w = np.zeros((n, COUNT), "f")
    np.add.at(w, (np.arange(n)[:, None, None, None], index), weights * alpha[:, :, None, None])
    return root, normal, pack(w)


def filaments(actor, mesh):
    rng = np.random.default_rng(34916)
    y = mesh.data[:, 1]
    near = actor.name == "pond"
    for count, pigment, width, angle in (
        (10340, "493127", 0.000177, 0.23),
        (2812, "966944", 0.000131, 0.36),
    ):
        # The second crossing exposes a quarter of the shin beneath
        # his cuff and reuses the same hair density as the first.
        n = count if near else count // 9 if actor.name in {"strand", "answer"} else count // 2
        root, norm, codes = samples(mesh, n, (y < 0.592) & (y > 0.078), rng)
        x, h, z = root.T
        # The stream forks round the shinbone, curls on the calf and
        # lies flat in the wet strip below the ankle.
        direction = np.stack(
            (
                -0.28 + 0.55 * np.sin(29 * h + z * 13),
                -0.97 + 0.22 * norm[:, 1],
                0.44 * np.sin(23 * h + 39 * x) * np.sign(z),
            ),
            axis=1,
        )
        slope = direction - (direction * norm).sum(1, keepdims=True) * norm
        tangent = unit(unit(slope) + rng.normal(size=(n, 3)) * 0.177)
        curl = np.cross(norm, tangent)
        scale = ramp(0.082, 0.209, h) * (0.93 + 0.19 * np.sin(45 * h + 7 * z))
        length = (0.0041 + 0.0112 * scale) * rng.uniform(0.52, 1.37, n)
        phase = rng.uniform(-np.pi, np.pi, (n, 1))
        t = np.linspace(0, 1, 7)[None, :]
        reach = length[:, None] * t
        rise = reach * (angle * (1.34 - t) + 0.043) * (
            0.34 + 0.68 * scale[:, None]
        ) - 0.00028 * np.exp(-17.0 * t)
        bend = reach * (0.104 * np.sin(5.1 * t + phase) + 0.061 * np.sin(9.0 * t + phase * 3.0))
        path = root[:, None] + reach[:, :, None] * tangent[:, None]
        path += rise[:, :, None] * norm[:, None] + bend[:, :, None] * curl[:, None]
        radius = width * rng.uniform(0.49, 1.32, (n, 1)) * (1.008 - t) ** 0.60
        lock = strands(path, radius, 3, 0.75, 0.51 + 0.49 * t)
        lock.data[:, 6:8] = np.repeat(codes, t.size * 3, axis=0)
        actor.sew(lock, actor.material(104, pigment, rough=0.52, wear=0.118))


def dew(actor, mesh):
    """Asymmetric convex beads wet the arch. Their surface stays above the
    foot, refracting its colour instead of clipping the water behind it.
    """
    rng = np.random.default_rng(40763)
    h = mesh.data[:, 1]
    n = 1924
    roots, norm, codes = samples(mesh, n, (h < 0.168) & (h > 0.013), rng)
    up = np.broadcast_to([0.0, 1.0, 0.0], norm.shape)
    base = np.where(abs(norm[:, 1:2]) > 0.89, np.roll(up, 1, axis=1), up)
    t = unit(np.cross(base, norm))
    b = unit(np.cross(norm, t))
    r = np.clip(rng.lognormal(-7.46, 0.63, n), 0.00019, 0.0023)
    r *= 1.0 - 0.53 * ramp(0.079, 0.163, roots[:, 1])
    theta = np.arange(9)[None, None, :] * 2.0 * np.pi / 9.0
    phi = np.linspace(0.029, 2.13, 6)[None, :, None]
    edge = t[:, None, None] * np.cos(theta)[:, :, :, None]
    ratio = rng.uniform(1.0, 1.65, n)
    edge += b[:, None, None] * (np.sin(theta) * ratio[:, None, None])[:, :, :, None]
    radial = (
        edge * np.sin(phi)[:, :, :, None] + 0.78 * norm[:, None, None] * np.cos(phi)[:, :, :, None]
    )
    points = roots[:, None, None] + r[:, None, None, None] * radial
    tri = gridcols(9, 6, True)[None] + (np.arange(n) * 54)[:, None, None]
    shape = Shape(points, tri, unit(radial))
    shape.data[:, 6:8] = np.repeat(codes, 54, axis=0)
    actor.sew(shape, actor.material(184, "b67154", rough=0.15, wear=0.0))


def barefoot(actor, piece):
    mesh = sculpt(piece, actor.form)
    filaments(actor, mesh)
    if actor.name == "pond":
        dew(actor, mesh)
    return mesh
