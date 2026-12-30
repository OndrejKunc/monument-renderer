"""A short-sleeve crew tee over graphite denim, fitted to the city actor.

Cut every facing from the posed garment's *bind* surface. The two sides
then travel through the arm swing, the phone close-up and the moving
conversion front on the same weights. No collar or sleeve roll survives.
"""

from math import pi, tau

import numpy as np
from scipy.sparse import coo_matrix
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter1d

from monument.geometry import normals
from monument.space import unit
from walker_cloth import trunk, cloth_normals, loop
from walker_form import body_z, ramp, along, COUNT
from walker_mesh import rings, select, refined_ends
from walker_portrait import complexion, shutters


JERSEY = "2c4b65"
RIB = "20384c"
THREAD = "51697b"


def facing(actor, p, n, mask, theta, level, piece, kind, flip=True):
    """Trace a continuous strip on a non-circular surface. Level zero is
    the cut. The needle paths follow it, including on the inside biceps.
    """
    neck = kind == "neck"
    waist = kind == "waist"
    density = 288 if waist else 209
    u = np.linspace(0.0, 1.0, 19)[:, None]
    t = np.linspace(-pi, pi, density, endpoint=False)[None, :]
    lo, hi = (-0.016, 0.009) if neck else (-0.010, 0.018) if waist else (-0.018, 0.011)
    offset = lo + (hi - lo) * u
    active = mask & (level > lo - 0.042) & (level < hi + 0.042)
    a = theta[active]
    closed = np.concatenate((a - tau, a, a + tau)) * 0.104
    # Interpolate source joint weights, too. Re-solving them on the new
    # positions can detach the tape as the head tips down at the phone.
    pairs = actor.mesh.data[active, 6:8].astype("i")
    ids = np.stack((pairs >> 19, (pairs >> 14) & 31), axis=2).reshape(-1, 4)
    values = np.stack(((pairs >> 7) & 127, pairs & 127), axis=2).reshape(-1, 4)
    w = np.zeros((len(a), COUNT), "f")
    np.add.at(w, (np.arange(len(a))[:, None], ids), values)
    samples = np.column_stack([p[active], n[active], w])
    chart = LinearNDInterpolator((closed, np.tile(level[active], 3)), np.tile(samples, (3, 1)))
    data = chart(t * 0.104, offset)
    if not np.all(np.isfinite(data)):
        raise ValueError(f"Incomplete {kind} facing")
    data = gaussian_filter1d(data, 3.54 if neck else 1.541, axis=1, mode="wrap")
    if waist:
        data = gaussian_filter1d(data, 4.02, axis=1, mode="wrap")
    if neck:
        data = gaussian_filter1d(data, 1.12, axis=0, mode="nearest")
    # Layered cotton at the opening. The underside curves back through
    # the garment. Two lines of chain stitch sit on the folded edge.
    rolled = u if waist else 1.0 - u
    core = 0.0052 if neck else 0.0056 if waist else 0.0032
    lip = 0.0017 * np.exp(-(((rolled - 0.153) / 0.108) ** 2))
    bury = 0.0093 * np.abs(2.0 * u - 1.0) ** 10
    q = data[:, :, :3] + unit(data[:, :, 3:6]) * (core + lip - bury)[:, :, None]
    mat = actor.material
    piece_mesh = rings(q, flip=flip)
    actor.sew(
        piece_mesh,
        mat(105, RIB if neck else JERSEY, rough=0.689, wear=0.056, arg=0.71, opt=piece),
        data[:, :, 6:].reshape(-1, COUNT),
    )
    for j in (4, 7) if not waist else (11, 14):
        thread = loop(q[j], 0.00061, 5)
        weights = data[j, :, 6:]
        stitches = np.repeat(np.vstack([weights, weights[:1]]), 5, axis=0)
        actor.sew(thread, mat(105, THREAD, rough=0.64, wear=0.047, arg=0.71, opt=piece), stitches)


def finishes(actor, p, n, arm, hem, sleeve, neck_angle, neck_depth, phi):
    y, z = p[:, 1:3].T
    facing(
        actor,
        p,
        n,
        (~arm) & (y > 1.266) & (y < 1.443) & (abs(z) < 0.151),
        neck_angle,
        neck_depth,
        -63,
        "neck",
    )
    facing(actor, p, n, ~arm, phi, hem, -63, "waist")
    for k in (-1, 1):
        facing(actor, p, n, arm & (k * z > 0.199), sleeve[0], sleeve[1], -61, "sleeve", flip=k < 0)


def shoulder_return(actor, k):
    """The cut binds under the new socket. A flexible inner seam runs
    down the side of the chest, with the same seam on the shadow pass.
    """
    from walker_form import CHEST

    t = np.linspace(0.0, tau, 97, endpoint=False)[None, :]
    u = np.linspace(0.0, 1.0, 25)[:, None]
    front = np.maximum(0.0, np.cos(t))
    x = -0.003 + 0.006 * u + (0.087 + 0.005 * front - 0.041 * u**4) * np.cos(t)
    y = 1.303 + 0.009 * u + (0.086 - 0.001 * np.sin(t) - 0.038 * u**4) * np.sin(t)
    z = k * (0.138 + 0.037 * u + 0.0011 * np.sin(t) + 0.0018 * np.sin(29.0 * u))
    q = np.stack([x, y, z], axis=2)
    with actor.changing(117.98 + (2.2 if k < 0 else 0.0), 0.218, (0.0, 1.299, 0.132 * k)):
        mat = actor.material
        actor.sew(rings(q, flip=k < 0), mat(105, "1b232f", 0.461, 0.364, arg=0.71, opt=-64), CHEST)
        for i in [6, 12, 16, 19]:
            ink = "bf824e" if i == 16 else "4e606e"
            actor.sew(loop(q[i], 0.00126, 6), mat(105, ink, 0.716, 0.366, arg=0.71, opt=-64), CHEST)


def gussets(actor):
    """Side facings lie inside the cotton under the arm until the sleeve
    is gone. The rounded armhole meets the outer shoulder motor.
    """
    t = np.linspace(0.0, tau, 71, endpoint=False)[None, :]
    u = np.linspace(0.0, 1.0, 34)[:, None]
    h = 1.063 + 0.302 * u
    r = np.interp(u, [0.0, 0.21, 0.69, 0.87, 1.0], [0.002, 0.068, 0.091, 0.069, 0.002])
    d = 0.039 * np.sin(pi * u) ** 0.694
    for k in (-1, 1):
        shoulder_return(actor, k)
        p = np.stack(
            np.broadcast_arrays(
                0.009 + r * np.cos(t),
                h + 0.011 * np.cos(2 * t),
                k * (0.102 + 0.037 * u + d * np.sin(t)),
            ),
            axis=2,
        )
        with actor.changing(117.966 + (2.2 if k < 0 else 0.0), 0.204, (0.0, 1.249, k * 0.108)):
            trunk(
                actor,
                rings(p, flip=k > 0),
                actor.material(105, JERSEY, rough=0.71, wear=0.071, arg=0.71, opt=-63),
            )


def tailoring(actor, finished):
    body = actor.mesh
    x, y, z = body.data[:, :3].T
    az = abs(z)
    # The armpit is narrower than the linen cut used in the other eras.
    # Exclude the separate patch of ribs behind the biceps from both
    # the exposed-arm mask and the circular cuff interpolation.
    boundary = np.maximum(body_z(y, False), 0.201 - 0.057 * ramp(1.158, 1.291, y))
    arm = (y > 0.664) & (az > boundary)
    a = actor.form
    m = actor.material
    p = body.data[:, :3].copy()

    # Tailor to a lean figure. Tension is greatest at the belt and
    # eases at the lower ribs. Preserve the actual hands and ankles.
    h = [0.12, 0.22, 0.46, 0.58, 0.68, 0.78, 0.85, 0.96, 1.029, 1.106, 1.202, 1.298, 1.383, 1.416]
    sx = np.interp(
        y,
        h,
        [1.0, 1.0, 0.876, 0.826, 0.797, 0.774, 0.76, 0.736, 0.739, 0.774, 0.845, 0.903, 0.97, 1.0],
    )
    sz = np.interp(
        y, h, [1.0, 1.0, 0.893, 0.831, 0.84, 0.83, 0.814, 0.777, 0.764, 0.812, 0.929, 1.0, 1.0, 1.0]
    )
    x0 = np.interp(
        y, [0.12, 0.34, 0.48, 0.64, 0.83, 1.11], [-0.056, -0.044, -0.011, 0.023, 0.013, 0.012]
    )
    z0 = np.sign(z) * np.interp(
        y, [0.12, 0.34, 0.48, 0.64, 0.714, 0.82], [0.177, 0.15, 0.13, 0.099, 0.063, 0.0]
    )
    # The longest fingertip ends beside the thigh at y=.711. Finish the
    # blend below it or the trouser taper drags skin through the phone.
    fit = 1.0 - ramp(-0.018, -0.001, az - boundary) * ramp(0.637, 0.698, y)
    p[:, 0] -= fit * ((1.0 - sx) * (x - x0) + 0.017 * ramp(0.739, 0.88, y) * ramp(1.231, 0.998, y))
    p[:, 2] -= fit * (1.0 - sz) * (z - z0)

    # Cut the biceps on a plane normal to the humerus. Above the cuff
    # the sleeve has ease. Below it retain the natural muscle contour.
    s = np.stack([x, y, az], axis=1) - a.elbow
    axis = a.shoulder - a.elbow
    from_elbow = s @ axis / (axis @ axis)
    local = s @ along(axis, [0.0, 0.0, 1.0])
    sleeve_angle = np.arctan2(local[:, 2], local[:, 0])
    cuff = (0.396 - from_elbow) * np.linalg.norm(axis) + 0.0023 * np.cos(sleeve_angle * 2.0 + 0.53)
    wrist = arm & (cuff > 0.0)
    radius = np.hypot(local[:, 0], local[:, 2])
    inset = (
        0.085
        * ramp(0.043, 0.31, from_elbow)
        * ramp(0.97, 0.533, from_elbow)
        * arm
        * ramp(0.114, 0.077, radius)
    )
    p -= (
        (s - from_elbow[:, None] * axis)
        * inset[:, None]
        * np.column_stack([np.ones_like(x), np.ones_like(x), np.sign(z)])
    )
    phi = np.arctan2(z, x)
    neck_angle = np.arctan2(p[:, 2], p[:, 0] - 0.008)
    front = np.maximum(np.cos(neck_angle), 0.0) ** 2
    edge = 1.381 + 0.019 * np.maximum(-np.cos(neck_angle), 0.0) ** 2 - 0.012 * front
    distance = np.hypot(p[:, 0] - 0.008, p[:, 2])
    throat = 0.674 * (y - edge) - 0.739 * (distance - 0.074 - 0.003 * front)
    neck = (throat > 0.0) & (y > 1.254) & (az < 0.148)
    skin = neck | wrist
    hem = y - 0.908 - 0.0065 * np.sin(phi) ** 2 + 0.0042 * np.cos(3.0 * phi + 0.67)
    trousers = (~arm) & (hem < 0.0)
    sleeve = ~(skin | trousers)
    # Shoulder tension fans to the side seams. The knit hangs a little
    # straighter than the body below the ribs and breaks above the hem.
    grain = y - 0.118 * x + 0.143 * az
    fold = np.sin(grain * 78.0 + 1.26 * np.sin(23 * x - 19 * z)) + 0.5 * np.sin(y * 114.0 + 23 * z)
    waist = ramp(1.181, 0.974, y) * ramp(0.891, 0.979, y)
    diagonal = np.sin(93.0 * (y + 0.28 * x - 0.717 * az) + 2.0 * np.sin(43.0 * x + 7.0 * y))
    lift = 0.0057 + 0.0101 * ramp(1.164, 0.962, y) + 0.0029 * fold * waist
    lift += 0.0023 * np.sin(41.0 * z + 2.7 * np.sin(x * 22.0) - 16.0 * y) * ramp(1.333, 1.179, y)
    lift += 0.00181 * diagonal * ramp(0.038, 0.164, az) * ramp(1.012, 1.167, y)
    lift = np.where(
        arm, 0.0062 + 0.00073 * np.sin(9.0 * sleeve_angle + 19.0 * y) + 0.00127 * diagonal, lift
    )
    # The raglan seam draws the two pattern pieces together on a bias.
    seam = az - 0.097 - 0.551 * (1.391 - y)
    lift -= 0.0022 * np.exp(-((seam / 0.009) ** 2)) * ramp(1.151, 1.204, y)
    lift *= ramp(0.017, -0.016, np.where(arm, cuff, throat))
    lift *= 0.35 + 0.65 * ramp(-0.003, 0.022, hem)
    bend = np.exp(-(((y - 0.448) / 0.078) ** 2)) + 0.914 * np.exp(-(((y - 0.183) / 0.053) ** 2))
    drape = 0.0057 + 0.0016 * np.sin(55 * x + 27 * az + 12 * y) + bend * 0.0027 * fold
    fill = np.where(skin, 0.0, np.where(trousers, drape, lift))
    p += cloth_normals(False) * fill[:, None]
    # Tension rounds the outer deltoid and brings the coarse low-poly
    # folds together. Keep the exposed skin and the neck cut untouched.
    i, j = body.indices.ravel(), body.indices[:, [1, 2, 0]].ravel()
    graph = coo_matrix((np.ones(len(i), "f"), (i, j)), shape=(len(p), len(p))).tocsr()
    graph = graph.multiply(1.0 / np.maximum(1, graph.sum(1))).tocsr()
    amount = (0.60 * ramp(1.136, 1.225, y) * ramp(1.397, 1.332, y) * sleeve)[:, None]
    amount = np.maximum(
        amount,
        (0.593 * ramp(0.043, 0.007, abs(throat)) * ramp(0.027, 0.091, x) * ramp(1.389, 1.347, y))[
            :, None
        ],
    )
    # Let the shirt bridge the small individual muscle groups and belt
    # loops. A two-scale relaxation leaves the long tension folds intact.
    knit = ramp(0.921, 0.978, y) * ramp(1.355, 1.28, y) * sleeve
    eased = np.maximum(amount, (0.326 * knit)[:, None])
    denim = trousers * ramp(0.157, 0.243, y) * ramp(0.911, 0.848, y)
    eased = np.maximum(eased, (0.299 * denim)[:, None])
    for _ in range(6):
        p += eased * (graph @ p - p)
    # Secondary folds radiate from the underarm. Their strength lingers
    # at the waist, then drops to zero before the doubled hem binding.
    stress = 0.0047 * np.sin(y * 51.0 + z * 8.0 + 17.0 * x + 0.71 * np.sin(29.0 * z))
    stress += 0.0024 * np.sin(y * 65.0 - z * 19.0 + 0.691 * np.sin(21.0 * x + y * 17.0))
    falloff = 0.5 + 0.5 * np.cos(7.0 * z + 5.0 * y)
    pull = knit * waist * stress * falloff
    p += cloth_normals(False) * pull[:, None]
    n = normals(p, body.indices)
    filter_weight = (0.371 * knit + 0.332 * denim)[:, None]
    for _ in range(3):
        n += filter_weight * (graph @ n - n)
    n = unit(n)
    ambient = np.where(sleeve, 0.923 + 7.0 * lift, np.where(trousers, 0.916 + 6.0 * drape, 1.0))

    def common(mark):
        return mark[body.indices].sum(1) >= 2

    use = common(y > 0.109)
    if finished:
        use &= common((y > 1.416) & (az < 0.109))
    # The arm opening returns on the inside. A majority vote alone
    # would expose a sliver of the gusset on the very last triangle.
    bridge = (p[:, 1] > 1.05) & (p[:, 1] < 1.223) & (abs(p[:, 2]) < 0.199)
    bare = common(skin) & ~np.any(bridge[body.indices], axis=1)
    head = select(body, bare & use, p, n, ambient)
    if not finished:
        from walker_arm import detailed

        head = detailed(actor, refined_ends(head))
    shutters(head, False)
    actor.sew(head, m(100, complexion(actor), rough=0.474, wear=0.056))
    if finished:
        return
    rest = use & ~bare
    legs = common(trousers)
    tubes = common(arm)
    for mask, coat in [
        (rest & legs, m(105, "29323c", rough=0.672, wear=0.196, arg=0.73, opt=-62)),
        (rest & ~legs & tubes, m(105, JERSEY, rough=0.689, wear=0.071, arg=0.71, opt=-61)),
        (rest & ~legs & ~tubes, m(105, JERSEY, rough=0.689, wear=0.071, arg=0.71, opt=-63)),
    ]:
        fabric = select(body, mask, p, n, ambient)
        if coat[9] == -63:
            fabric = refined_ends(fabric, (fabric.data[:, 1] > 0.921) & (fabric.data[:, 1] < 1.364))
        if coat[9] == -62:
            fabric = refined_ends(fabric, (fabric.data[:, 1] > 0.171) & (fabric.data[:, 1] < 0.879))
        actor.sew(fabric, coat)
    finishes(actor, p, n, arm, hem, (sleeve_angle, cuff), neck_angle, throat, phi)
    if actor.name == "bridge":
        gussets(actor)
