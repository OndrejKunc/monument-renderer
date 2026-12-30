"""Walking Still • thenar web, thumb articulation and relaxed shading hand.

Hand coordinates are millimetres in a common mirrored frame, measured from
the wrist. +X points towards the thumb, +Y towards the fingertips, +Z is
dorsal. The skeleton, landmarks and wrist curve remain in the actor's rest
space. No per-shot change of handedness or screen-space deformation.
"""

from math import sin

import numpy as np
from scipy.interpolate import PchipInterpolator

from monument.geometry import normals
from walker_form import COUNT, OTHER, THUMB, OPPOSITION, SECOND, PALM, pack, ramp, side, vec

# The right hand has four independent finger hinges. Its original combined
# distal hinge has no skin influences and can support the left thumb of the
# woman without reallocating the actor palette or moving her planted hand.
LEFT_IP = SECOND
IP = ((47.8, 86.0, -41.3), (47.3, 106.0, -34.4))
STAGES = frozenset(("savanna", "strand", "answer"))


def frame(form, k):
    basis = form.hand.copy()
    basis[:, 1] *= -1.0
    basis[2] *= k
    return side(form.wrist, k), basis


def shade_fingers(bones, form, lift, t):
    """Sweep the thumb away from the index, then gather the last phalanx.

    Oppose at the base without driving the tip into the heel of the hand.
    All corrections are actual rotations about the joints. They compose
    with the performance in the wrist and cease at either end of the lift.
    """
    from walker_pose import place, rx, ry, rz

    female = form.woman
    k, j = (-1, OTHER) if female else (1, 0)
    distal = LEFT_IP if female else OPPOSITION
    if not lift:
        if female:
            bones[distal] = bones[THUMB + j]
        return

    wrist, B = frame(form, k)

    def hinge(point, R):
        return place(point, point, B @ R @ B.T)

    basal = side(form.thumb, k)
    a = wrist + B @ vec((32.0, 72.0, -25.0) if female else (31.0, 61.0, -32.0)) * 0.001
    d = wrist + B @ vec(IP[female]) * 0.001
    # The basal joint leads the extension. A little less tension in the
    # web after the palm levels out. A slight return flex at the tip.
    out = lift * (1.0 + 0.42 * (1.0 - lift))
    gather = lift * lift * (2.0 - lift)
    ease = sin(3.41 * t + 0.31)
    base = bones[THUMB + j]
    rest = B.T @ bones[PALM + j, :3, :3].T @ base[:3, :3] @ B / (form.scale**2)
    spread = ((0.167 if female else 0.135) + 0.012 * ease) * out
    R = (
        rz(spread)
        @ rx((0.041 if female else 0.099) * out)
        @ ry((-0.052 if female else -0.145) * out)
    )
    # Ease the original loose opposition out at the basal joint. Carry
    # the new rotation on the broad radial knuckle just beyond it.
    yaw = np.arctan2(rest[1, 0], rest[0, 0]) * (1.0 - lift)
    twist = np.arctan2(-rest[2, 0], rest[2, 2]) * (1.0 - lift)
    root = bones[PALM + j] @ hinge(basal, rz(yaw) @ ry(twist)) @ hinge(a, R)
    bones[THUMB + j] = root
    arc = (0.036 if female else 0.077) + 0.028 * ease
    flex = (0.182 if female else -0.137) + 0.021 * sin(4.29 * t)
    curl = rz(arc * gather) @ rx(flex * gather) @ ry((-0.101 if female else 0.25) * gather)
    bones[distal] = root @ hinge(d, curl)


def _unpack(code):
    bits = code.astype("i")
    ids = np.stack((bits >> 19, (bits >> 14) & 31), axis=2).reshape(-1, 4)
    values = np.stack(((bits >> 7) & 127, bits & 127), axis=2).reshape(-1, 4)
    weights = np.zeros((len(code), COUNT), "f")
    np.add.at(weights, (np.arange(len(code))[:, None], ids), values)
    return weights / weights.sum(1, keepdims=True)


def _thumb(q, w, woman):
    x, h, z = q.T
    j = OTHER if woman else 0
    base = THUMB + j
    joint = LEFT_IP if woman else OPPOSITION
    # The palmar and dorsal sides of the web are one sheet. Weights
    # transition obliquely to the thumb where the two sides meet.
    station = h + (0.0 if woman else 20.0)
    deep = z + (0.0 if woman else 8.0)
    original = w[:, base] + w[:, joint]
    axis = x - 0.64 * (deep + 35.0)
    inner = ramp(7.0, 38.0, axis) * ramp(1.7, -23.6, deep)
    lead = ramp(37.0, 94.0, station)
    web = inner * lead
    shaft = ramp(8.0, 27.0, axis) * ramp(-6.0, -21.4, deep)
    blend = ramp(74.0, 99.0, station)
    fit = web + (shaft - web) * blend
    fit *= ramp(144.0, 132.0, station)
    fit *= ramp(0.0, 0.53, original) + 0.33 * (1.0 - ramp(0.0, 0.53, original))
    fit = np.maximum(fit, 0.61 * original)
    # Keep the whole free thumb under the two local hinges.
    fit = np.maximum(
        fit,
        ramp(50.0, 61.0, x - deep * 0.83)
        * ramp(89.0, 99.0, station)
        * ramp(141.0, 132.0, station)
        * ramp(0.0, 0.261, original),
    )
    scale = np.maximum(1.0e-7, 1.0 - original)
    w *= ((1.0 - fit) / scale)[:, None]
    w[:, PALM + j] += np.where(original > 0.99999, 1.0 - fit, 0.0)
    hinge = (q - vec(IP[woman])) @ vec([0.411, 0.897, -0.17 if woman else -0.31])
    bend = ramp(-10.0, 9.1, hinge)
    w[:, joint] = fit * bend
    w[:, base] = fit * (1.0 - bend)
    return fit, hinge


def _relief(q, weight, phase, female):
    """Narrow the shaft to the IP fold. Keep a rounded distal pad."""
    x, h, z = q.T
    d = h + (0.0 if female else 20.0)
    span = np.array([59, 75, 88, 97, 103, 109, 117, 123, 128, 132])
    if female:
        mid = [
            [31, -24],
            [41, -27],
            [42, -29],
            [43, -32],
            [46, -34],
            [48, -35],
            [51, -36],
            [55, -36.4],
            [58, -36.1],
            [60, -35.9],
        ]
    else:
        mid = [
            [29, -28],
            [38, -33],
            [42, -36],
            [44, -38],
            [46, -40],
            [49, -42],
            [53, -45],
            [57, -46.7],
            [59, -47.6],
            [61, -48.0],
        ]
    cx, cz = PchipInterpolator(span, mid)(np.clip(d, span[0], span[-1])).T
    dx, dz = x - cx, z - cz

    def bell(u):
        return np.exp(-u * u)

    # A shallow pad, the bend of the flexor and the transition at the
    # fingertip. Leave the leading edge of the nail and its side folds.
    shape = ramp(81.0, 102.0, d) * weight
    tip = ramp(8.0, 23.0, phase)
    waist = bell((phase - 1.6) / 4.3)
    pulp = bell((phase - 13.0) / 6.2)
    cut = bell((phase - 0.1 - 0.154 * dz) / 0.98)
    u = -dx * (0.083 - 0.031 * waist + 0.139 * tip + 0.041 * pulp) * shape
    v = -dz * (0.067 - 0.025 * waist + 0.143 * tip + 0.037 * pulp) * shape
    u += 0.43 * cut * shape * ramp(0.0, -7.0, dx)
    u -= 0.37 * bell((phase - 13.0) / 5.6) * shape * ramp(2.0, -7.0, dx)
    v += 0.327 * cut * shape * ramp(0.0, -7.0, dz)
    length = 3.63 if female else 2.18
    y = length * shape * ramp(-7.0, 21.0, phase)
    return np.column_stack((u, y, v))


def _saddle(q, woman):
    """Continue the thenar pad into the first web and the radial MCP.

    The web is a triangular fold of skin spreading from the thumb across
    to the second metacarpal. Its dorsal edge travels with the index more
    than the palmar surface. Round the base on the radial side.
    """
    x, d, z = q.T
    h = d + (0.0 if woman else 20.0)
    u = z + (0.0 if woman else 8.0)

    def pad(a, b, c, r, s, t):
        return np.exp(-(((x - a) / r) ** 2) - ((h - b) / s) ** 2 - ((u - c) / t) ** 2)

    ridge = pad(49.0, 75.0, -18.0, 12.0, 16.0, 12.0)
    base = pad(37.0, 62.0, -31.0, 14.0, 21.0, 14.0)
    mound = pad(29.0, 74.0, -29.0, 14.0, 17.0, 12.0)
    hx = x - 0.16 * (h - 93.0)
    web = np.exp(-(((hx - 33.0) / 12.0) ** 2) - ((h - 91.0) / 18.0) ** 2 - ((u + 21.0) / 11.0) ** 2)
    flat = pad(26.0, 76.0, -37.0, 15.0, 12.0, 10.0)
    tip = pad(37.0, 89.0, -32.0, 7.0, 11.0, 9.0)
    dx = -5.76 * ridge + 1.01 * base + 0.936 * mound - 0.56 * web - 0.611 * tip
    dz = -3.1 * ridge - 0.96 * base - 1.08 * mound + 1.81 * flat + 1.04 * tip
    dy = 1.46 * ridge + 2.47 * mound + 3.46 * web + 1.16 * flat
    bridge = pad(38.0, 95.0, -21.0, 13.0, 18.0, 9.0)
    cushion = pad(32.0, 91.0, -31.0, 7.0, 13.0, 8.0)
    if woman:
        dx += 1.21 * bridge - 0.61 * cushion
        dy += 3.17 * bridge + 1.79 * cushion
        dz += 0.137 * bridge - 0.51 * cushion
    else:
        dx -= 1.47 * pad(37.0, 95.0, -29.0, 8.0, 12.0, 8.0)
        dy += 1.51 * web
        dx += 1.3 * pad(22.0, 91.0, -26.0, 8.0, 11.0, 7.0)
        dz += 3.2 * pad(37.0, 97.0, -22.0, 10.0, 14.0, 9.0)
    return np.column_stack((dx, dy, dz)) * ramp(22.0, 43.0, h)[:, None]


def _fair(q, tri, weights, ao, woman):
    """Relax the folded skin of the thenar web and distribute its load.

    Diffuse along the actual surface. Two sides of the fold stay
    separate even close to contact. An implicit curvature step with
    a lumped mass matrix makes the result independent of vertex density.
    """
    from scipy.sparse import coo_matrix, diags
    from scipy.sparse.linalg import spsolve

    x, d, z = q.T
    h = d + (0.0 if woman else 20.0)
    u = z + (0.0 if woman else 8.0)
    area = ramp(6.0, 27.0, x) * ramp(22.0, 62.0, h) * ramp(136.0, 104.0, h) * ramp(14.0, -12.0, u)
    web = area * np.exp(
        -(((h - 91.0) / 18.0) ** 2) - ((x - 35.0) / 21.0) ** 2 - ((u + 26.0) / 16.0) ** 2
    )
    tau = 3.41 * area + 24.8 * web
    active = tau > 0.001
    ind = (active.cumsum() - 1)[tri[active[tri].all(1)]]
    p = q[active]
    n = len(p)
    a = p[ind]
    edge = np.roll(a, -1, axis=1) - a
    back = -np.roll(edge, 1, axis=1)
    twice = np.maximum(1.0e-10, np.linalg.norm(np.cross(edge[:, 0], back[:, 0]), axis=1))
    cot = 0.5 * np.einsum("ijk,ijk->ij", edge, back) / twice[:, None]
    i, j = np.roll(ind, -1, axis=1).ravel(), np.roll(ind, 1, axis=1).ravel()
    graph = coo_matrix((cot.ravel(), (i, j)), shape=(n, n)).tocsr()
    graph += graph.T
    laplace = diags(graph.sum(axis=1).A.ravel()) - graph
    mass = np.bincount(ind.ravel(), np.repeat(twice / 6.0, 3), minlength=n)
    ids = np.flatnonzero(weights[active].max(0) > 0.0)
    field = np.column_stack((p, weights[active][:, ids], ao[active]))
    system = laplace + diags(np.maximum(0.001, mass) / tau[active])
    move = spsolve(system.tocsc(), -(laplace @ field))
    q[active] = p + move[:, :3] * ramp(0.071, 1.21, tau[active, None]) * (1.0 if woman else 0.366)
    influence = (field + move)[:, 3:-1].clip(0.0, 1.0)
    weights[np.ix_(active, ids)] = influence / influence.sum(axis=1, keepdims=True)
    relaxed = (field + move)[:, -1].clip(0.0, 1.0)
    ao[active] = relaxed + (1.0 - relaxed) * 0.53 * web[active]


def _diffuse(mesh, ids, q, woman):
    """Estimate the broad diffuse skin surface of the moving web.

    Deposit area-weighted orientations on a coarse local grid. Keep the
    free edges of the nail and the distal finger pads sharp.
    """
    from scipy.ndimage import gaussian_filter, map_coordinates

    x, d, z = q.T
    h = d + (0.0 if woman else 20.0)
    u = z + (0.0 if woman else 8.0)
    fade = ramp(4.0, 23.0, x) * ramp(22.0, 59.0, h) * ramp(133.0, 106.0, h) * ramp(12.0, -12.0, u)
    sel = fade > 0.001
    p = mesh.data[ids[sel], :3] * 1000.0
    n = mesh.data[ids[sel], 3:6]
    active = np.zeros(len(mesh.data), dtype=bool)
    active[ids[sel]] = True
    tri = mesh.indices[active[mesh.indices].all(1)]
    points = mesh.data[tri, :3] * 1000.0
    area = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    lower = p.min(0)
    grid = (p - lower) / 1.51
    voxels = np.ceil(grid.max(0)).astype(int) + 1
    cells = np.rint((points.mean(1) - lower) / 1.51).astype(int).T
    linear = np.ravel_multi_index(tuple(cells), tuple(voxels))

    def gather(values):
        field = np.bincount(linear, weights=values, minlength=voxels.prod()).reshape(voxels)
        return map_coordinates(gaussian_filter(field, 2.7), grid.T, order=1)

    smooth = np.stack([gather(values) for values in area.T], axis=1)
    smooth /= np.maximum(1.0e-7, np.linalg.norm(smooth, axis=1, keepdims=True))
    weight = 0.889 * fade[sel, None] * ramp(-0.74, -0.146, (n * smooth).sum(1, keepdims=True))
    n = n + weight * (smooth - n)
    mesh.data[ids[sel], 3:6] = n / np.maximum(1.0e-7, np.linalg.norm(n, axis=1, keepdims=True))


def _taper(q, woman):
    """A gentle fan. Preserve the nail contour and knuckle silhouettes."""
    x, d, z = q.T
    delta = np.zeros_like(q)
    if woman:
        stations = [139, 148, 167, 179, 187, 198, 205, 216, 222]
        centre = [
            [
                (26, -2),
                (26, -2.4),
                (27, -3.6),
                (28, -8.4),
                (29, -11.6),
                (30, -14.7),
                (30.3, -15.5),
                (30.6, -16),
                (31, -16),
            ],
            [
                (7, 6),
                (8, 6),
                (8.8, 5.8),
                (9.1, 4.3),
                (8.9, 0.7),
                (8.6, -3.7),
                (8.2, -6.3),
                (7.4, -9.5),
                (7, -11),
            ],
            [
                (-9, 8),
                (-9, 8.7),
                (-8.5, 7.1),
                (-9.8, 1.7),
                (-10.4, -2),
                (-11, -7),
                (-11.7, -9.4),
                (-12, -11),
                (-12, -11),
            ],
            [
                (-32, 7),
                (-33, 6.4),
                (-34.6, 0.6),
                (-37, -1.9),
                (-38, -2),
                (-38, -2),
                (-38, -2),
                (-38, -2),
                (-38, -2),
            ],
        ]
        end = [207.0, 222.0, 211.0, 182.0]
        root = [143.0, 143.0, 143.0, 134.0]
    else:
        stations = [122, 135, 148, 167, 179, 187, 199]
        centre = [
            [
                (38, -8),
                (37.6, -8.5),
                (35.5, -11.3),
                (34.1, -18.9),
                (34.5, -22.3),
                (35, -22.7),
                (35, -22.7),
            ],
            [(14, 2), (14.7, 1.4), (14.5, 1.1), (13, -5.5), (13, -11.2), (12.6, -16.3), (12, -18)],
            [(-5, 5), (-5, 4), (-5.8, 3.7), (-7, -6.9), (-8.5, -16), (-9.1, -19.3), (-10, -20)],
            [
                (-30, 3),
                (-30, 1),
                (-29.5, -2),
                (-29.3, -8.3),
                (-29.3, -8.3),
                (-29.3, -8.3),
                (-29.3, -8.3),
            ],
        ]
        end = [182.0, 200.0, 194.0, 172.0]
        root = [125.0, 127.0, 131.0, 119.0]
    mid = [
        PchipInterpolator(stations, spine)(np.clip(d, stations[0], stations[-1]))
        for spine in centre
    ]
    slots = np.argmin([(x - a[:, 0]) ** 2 + (z - a[:, 1]) ** 2 for a in mid], axis=0)
    for i, spine in enumerate(mid):
        select = (slots == i) & (d > root[i])
        u = d[select]
        cx, cz = spine[select].T
        progress = ramp(root[i], end[i], u)
        relief = (0.047 + 0.032 * progress) * ramp(root[i], root[i] + 23.0, u)
        delta[select, 0] = (cx - x[select]) * relief + progress * [2.1, 0.63, -0.69, -1.21][i]
        delta[select, 2] = (cz - z[select]) * relief + progress * [2.11, -0.68, 1.03, -0.21][i]
        delta[select, 1] = -progress * (3.46 if woman else 0.71)
    return delta


def refine(mesh, form):
    """Rebind only the open hand. Keep the opposite palm and contacts."""
    woman = form.woman
    k = -1 if woman else 1
    wrist, B = frame(form, k)
    p = mesh.data[:, :3]
    active = (p[:, 2] * k > 0.266) & (p[:, 1] < 0.879) & (p[:, 1] > 0.591)
    if not active.any():
        return mesh
    q = (p[active] - wrist) @ B * 1000.0
    weights = _unpack(mesh.data[active, 6:8])
    influence, phase = _thumb(q, weights, woman)
    q0 = q.copy()
    q += _relief(q, influence, phase, woman) + _saddle(q, woman) + _taper(q, woman)
    tri = (active.cumsum() - 1)[mesh.indices[active[mesh.indices].all(1)]]
    ao = mesh.data[active, 8]
    _fair(q, tri, weights, ao, woman)
    source = np.flatnonzero(active)
    local = np.linalg.norm(q - q0, axis=1) > 0.0005
    touched = source[local]
    mesh.data[touched, 6:8] = pack(weights[local])
    mesh.data[touched, 8] = ao[local]
    from walker_elysian import _creases

    occupied = local[tri].all(1)
    delta = _creases(q0, q - q0, tri[occupied])
    p[touched] += (delta[local] @ B.T) * 0.001
    n = normals(p, mesh.indices)
    mesh.data[touched, 3:6] = n[touched]
    _diffuse(mesh, source, q, woman)
    return mesh
