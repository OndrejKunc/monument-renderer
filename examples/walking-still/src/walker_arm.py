"""Anatomical detail shared by the reaching, walking and tool poses.

Work in the two local anatomical frames before skinning. Coordinates in
sculpt() are millimetres. No displacement on the finger pads, the gripping
surface of the palm or the boundary against the garment.
"""

import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter1d

from monument.geometry import normals, ribbon, join
from monument.space import unit
from walker_form import along, ramp, FOREARM, OTHER
from walker_mesh import refined_ends, rings, strands
from walker_sole import bell, samples


def sculpt(piece, form):
    female = form.woman
    p = piece.data[:, :3]
    height = 1.124 if female else 1.153
    limb = (p[:, 1] > 0.768) & (p[:, 1] < height) & (abs(p[:, 2]) > (0.188 if female else 0.215))
    mesh = refined_ends(piece, limb)
    if not female:
        p = mesh.data[:, :3]
        mesh = refined_ends(mesh, (p[:, 1] > 0.791) & (p[:, 1] < 1.129) & (abs(p[:, 2]) > 0.221))
    p = mesh.data[:, :3]
    n = mesh.data[:, 3:6]
    active = (p[:, 1] > 0.774) & (p[:, 1] < height) & (abs(p[:, 2]) > (0.18 if female else 0.202))
    if not active.any():
        return mesh
    q = p[active].copy()
    norm = n[active].copy()
    norm[:, 2] *= np.sign(q[:, 2])
    q[:, 2] = abs(q[:, 2])
    f = along(form.elbow - form.wrist, [0.0, 0.0, 1.0])
    # Olecranon, the two prominences on either side of the joint, then
    # the long radial muscle running obliquely to the base of the thumb.
    x, h, z = ((q - form.elbow) @ f * 1000.0).T
    nx, ny, nz = (norm @ f).T
    out = ramp(0.077, 0.79, nz)
    back = ramp(0.06, -0.81, nx)
    inside = ramp(0.17, 0.91, nx)
    ridge = z - 1.6 + 0.079 * h
    d = 6.9 * back * bell((h + 2.0) / 19.0) * bell(ridge / 18.0)
    d += 1.92 * back * bell((h - 23.0) / 37.0) * bell(ridge / 11.0)
    d -= 1.11 * back * bell((h - 11.0) / 27.0) * bell((abs(ridge) - 14.0) / 5.2)
    d += 2.51 * out * bell((h - 6.0) / 13.0) * bell((x + 1.0) / 21.0)
    d += 3.07 * ramp(0.0, -0.8, nz) * bell((h - 10.0) / 17.0) * bell((x + 6.0) / 17.0)
    d -= 3.7 * inside * bell((h + 2.0 - 0.194 * z) / 17.0)
    d += 1.8 * inside * bell((h - 39.0) / 24.0) * bell((z - 9.0) / 29.0)
    axis = x - 23.0 - 0.074 * (h + 94.0)
    d += 2.46 * bell((h + 76.0) / 59.0) * out * bell(axis / 17.0)
    d -= 1.4 * bell((h + 68.0) / 49.0) * out * bell((axis + 19.0) / 5.6)
    d += 1.54 * bell((h + 118.0) / 61.0) * out * bell((x + 9.0 - h * 0.095) / 12.0)
    d += 1.76 * back * bell((h + 107.0) / 66.0) * bell((z + 5.0 - h * 0.051) / 9.0)
    d += 2.8 * back * bell((h + 193.0) / 10.8) * bell((z - 12.0) / 11.0)
    d += 1.65 * inside * bell((h + 201.0) / 12.0) * bell((z - 7.0) / 14.0)
    # Extensor tendons emerge at a narrow retinaculum and open into a
    # fan. Fade them at the MCPs so the grasp remains a true contact.
    i, j, k = ((q - form.wrist) @ form.hand * 1000.0).T
    dorsal = ramp(0.01, 0.83, norm @ form.hand[:, 2]) * ramp(0.4, 7.0, k)
    depth = -j
    spread = ramp(-16.0, 109.0, depth)
    start = (8.0, 2.0, -3.0, -9.0)
    fan = 0.0
    for u, v in zip(start, form.digits[:, 0] * 1000.0):
        centre = u + (v - u) * spread
        r = i - centre
        fan += (0.87 * bell(r / 2.83) - 0.23 * bell((abs(r) - 3.4) / 2.36)) * bell(
            (depth - 43.0) / 56.0
        )
        fan += 1.47 * bell(r / 6.04) * bell((depth - 94.0) / 8.5)
    trace = i + 11.7 - 0.141 * depth + 2.28 * np.sin(0.126 * depth) + 1.4 * np.sin(0.31 * depth)
    vein = 0.537 * bell(trace / 2.31) * bell((depth - 26.0) / 72.0)
    d += (fan + vein) * dorsal
    line = x + 7.0 + 0.107 * (h + 145.0) + 2.7 * np.sin(0.122 * h) + 1.1 * np.sin(0.279 * h)
    d += out * bell((h + 119.0) / 87.0) * (0.75 * bell(line / 3.0) + 0.31 * bell((x - 17.0) / 3.6))
    # Dorsal relief only beyond the wrist. Taper before the thumb root.
    d *= 1.0 - ramp(0.0, 24.0, depth) * (1.0 - dorsal)
    d *= ramp(116.0, 93.0, depth) * ramp(height, height - 0.041, q[:, 1])
    d *= ramp(0.183, 0.216, q[:, 2]) if female else ramp(0.21, 0.242, q[:, 2])
    d *= 0.491 if female else 1.0
    p[active] += (d * 0.001)[:, None] * n[active]
    n[active] = normals(p, mesh.indices)[active]
    return mesh


def forearm_hair(actor, mesh, near):
    """Short vellus bundles, each rooted to the four weights of its triangle."""
    rng = np.random.default_rng(81425)
    p = mesh.data[:, :3]
    x, y, z = p.T
    normal = mesh.data[:, 3:6]
    outside = normal[:, 2] * np.sign(z)
    mask = (y > 0.807) & (y < 1.126) & (abs(z) > 0.212)
    mask &= (outside > -0.18) | (y > 0.932)
    mask &= (outside > 0.09) | (y > 0.885)
    for count, pigment, width in ((4036, "694335", 0.000132), (1879, "c18d59", 0.000102)):
        count = count if near else count // 2
        root, n, codes = samples(mesh, count, mask, rng)
        a, b, c = root.T
        sign = np.sign(c)
        tangent = np.stack(
            [
                0.51 + 0.357 * np.cos(49.0 * b - 4.0 * c),
                -0.863 + 0.143 * np.cos(51.0 * a),
                (0.24 + 0.28 * np.sin(29.0 * b + 7.0 * a)) * sign,
            ],
            axis=1,
        )
        flow = unit(tangent - (tangent * n).sum(1, keepdims=True) * n)
        flow = unit(flow + rng.normal(size=flow.shape) * 0.222)
        curl = np.cross(flow, n)
        t = np.linspace(0.0, 1.0, 6)[None, :]
        phase = rng.uniform(-np.pi, np.pi, (count, 1))
        scale = ramp(0.801, 0.962, b) * (0.89 + 0.139 * np.sin(35.0 * b - 23.0 * c))
        length = (0.0028 + 0.0083 * scale) * rng.uniform(0.65, 1.26, count)
        reach = length[:, None] * t
        lift = reach * (0.367 - 0.253 * t + 0.116 * np.sin(4.0 * t + phase)) - 0.00015 * np.exp(
            -14.0 * t
        )
        bend = reach * (0.109 * np.sin(4.0 * t + phase) + 0.044 * np.cos(8.13 * t + 1.47 * phase))
        path = root[:, None] + flow[:, None] * reach[:, :, None]
        path += n[:, None] * lift[:, :, None] + curl[:, None] * bend[:, :, None]
        radii = width * rng.uniform(0.49, 1.27, (count, 1)) * (1.008 - t) ** 0.658
        shape = strands(path, radii, 3, 0.78, 0.62 + 0.38 * t)
        shape.data[:, 6:8] = np.repeat(codes, t.size * 3, axis=0)
        actor.sew(shape, actor.material(104, pigment, rough=0.592, wear=0.114, opt=-61))


def wrap(actor, mesh, fire):
    """A strip of hide wound over itself, fitted to the actual section."""
    a = actor.form
    f = along(a.elbow - a.wrist, [0.0, 0.0, 1.0])
    u = np.linspace(0, 1, 13)[:, None]
    t = np.linspace(-np.pi, np.pi, 115, endpoint=False)[None, :]
    leather = actor.material(106, "633c2b", 0.025, 0.61, wear=0.281)
    edge = actor.material(106, "a8764e", 0.011, 0.54, wear=0.271)
    braid = actor.material(106, "96633e", 0.034, 0.48, wear=0.21)
    for k, j in ((1, 0), (-1, OTHER)):
        p = mesh.data[:, :3].copy()
        p = p[(p[:, 2] * k > 0.244) & (p[:, 1] > 0.871) & (p[:, 1] < 1.044)]
        x, h, z = ((p * [1.0, 1.0, k] - a.elbow) @ f).T
        use = (h < -0.071) & (h > -0.197)
        theta = np.arctan2(z[use], x[use])
        r = np.hypot(x[use], z[use])
        mask = np.arange(0, len(theta), 5)
        arc = theta[mask, None] + np.array([-2.0 * np.pi, 0.0, 2.0 * np.pi])
        chart = LinearNDInterpolator(
            (arc.ravel() * 0.044, np.repeat(h[use][mask], 3)), np.repeat(r[mask], 3)
        )

        def trace(level, angle, extra):
            length = chart(0.044 * angle, level)
            if not np.all(np.isfinite(length)):
                raise ValueError("Incomplete forearm section")
            length = gaussian_filter1d(length, 1.0, axis=-1, mode="wrap") + extra
            v = np.stack(
                np.broadcast_arrays(length * np.cos(angle), level, length * np.sin(angle)), axis=-1
            )
            return (v @ f.T + a.elbow) * [1.0, 1.0, k]

        origin = -0.137 + 0.0036 * np.cos(2.0 * t - 0.78) + 0.0023 * np.sin(t + 0.72 * k)
        visible = 0.019 if fire else 0.015
        seam = []
        for i in range(3):
            y = origin + visible * (u - 0.5 + (i - 1) * 0.84) + 0.0041 * np.sin(t - 0.77 * i)
            crown = (
                0.0041
                + 0.0017 * i
                + 0.00051 * np.sin(61.0 * y + t * 4.0)
                - 0.0037 * (2.0 * u - 1.0) ** 8
            )
            path = trace(y, t, crown)
            actor.sew(rings(path, flip=k > 0), leather if i != 1 else braid, FOREARM + j)
            for m in (3, -4):
                seam.append(ribbon(np.vstack([path[m], path[m, :1]]), 0.00082, 5))
        actor.sew(join(*seam), edge, FOREARM + j)
        # Diagonal lacing disappears behind the wrist, with a tucked end
        # and a few irregular stitches through the outermost turn.
        stitches = []
        for r in range(8):
            angle = 1.17 + 0.137 * r + 0.093 * u[:, 0]
            line = -0.147 + 0.026 * u[:, 0] + 0.003 * np.cos(r * 0.47)
            path = trace(line, angle, 0.0073 + 0.0026 * np.sin(np.pi * u[:, 0]))
            stitches.append(ribbon(path, 0.00129, 7))
        actor.sew(join(*stitches), edge, FOREARM + j)


def detailed(actor, piece):
    mesh = sculpt(piece, actor.form)
    from walker_digit import STAGES, refine

    if actor.name in STAGES:
        mesh = refine(mesh, actor.form)
    early = actor.name in {"pond", "savanna", "fire"}
    if early:
        wrap(actor, mesh, actor.name == "fire")
    if early or actor.name in {"street", "city", "bridge"}:
        forearm_hair(actor, mesh, early)
    return mesh
