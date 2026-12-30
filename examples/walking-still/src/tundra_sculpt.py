"""An unbroken hide over a moving skeleton.

Implicit muscle volumes share one surface from the toes to the crown.
Surface nets keep the knees, inguinal crease, chin, scapula and the
narrow space between the legs in the same topology at both resolutions.
"""

import numpy as np
from monument.geometry import Shape
from monument.space import unit
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates

from tundra_gait import BODY, HEAD, LEG, LEGS, ease


def bell(p, mid, span):
    return np.exp(-(((p - mid) / span) ** 2))


def surface_net(field, lower, step):
    """Average crossings around each mixed-sign cell. Crossing edges own faces."""
    inside = field < 0
    size = field.shape
    strides = np.array([size[1] * size[2], size[2], 1])
    points, quads = [], []
    for axis in range(3):
        edge = np.column_stack(np.nonzero(np.diff(inside, axis=axis)))
        a = edge @ strides
        lo = field.ravel()[a]
        hi = field.ravel()[a + strides[axis]]
        p = edge.astype("f")
        p[:, axis] += lo / (lo - hi)
        points.append(p)
        u, w = strides[(axis + 1) % 3], strides[(axis + 2) % 3]
        ids = a[:, None] - np.array([0, u, u + w, w])
        ids[lo > 0] = ids[lo > 0, ::-1]
        quads.append(ids)
    _slots, faces = np.unique(np.concatenate(quads).ravel(), return_inverse=True)
    faces = faces.reshape(-1, 4)
    crossings = np.concatenate(points)
    counts = np.bincount(faces.ravel())
    vertices = np.stack(
        [np.bincount(faces.ravel(), weights=coord.repeat(4)) / counts for coord in crossings.T],
        axis=1,
    )
    # Interpolate gradients rather than averaging face normals across varying
    # edge valences. This also keeps turning highlights continuous over a knee.
    normals = np.stack(
        [map_coordinates(d, vertices.T, order=1) for d in np.gradient(field)], axis=1
    )
    return Shape(lower + step * vertices, faces[:, [0, 1, 2, 0, 2, 3]], unit(normals))


def shape_field(ice, variant, track, close):
    young = variant == 3
    bull = variant == 0
    # Keep an integer number of steps to the symmetry plane.
    step = 0.036 if close else 0.107
    extent = np.ceil(np.array([2.35, 0.20, 1.52]) / step).astype(int)
    end = np.ceil(np.array([2.89, 4.32, 1.52]) / step).astype(int)
    grid = [np.arange(-a, b + 1, dtype="f") * step for a, b in zip(extent, end)]
    x, y, z = np.ix_(*grid)
    z = np.abs(z)
    dist = np.full(tuple(map(len, grid)), 10.0, dtype="f")

    def weld(d, k):
        a = np.maximum(0.0, k - np.abs(dist - d))
        np.minimum(dist, d, out=dist)
        dist[:] -= 0.25 * a * a / k

    def oval(cx, cy, cz, rx, ry, rz, k=0.2, tip=0.0, bank=0.0):
        # Sagittal and lateral shear rotate long muscle attachments.
        u, v, w = (x - cx - (y - cy) * tip) / rx, (y - cy) / ry, (z - cz - bank * (y - cy)) / rz
        weld((np.sqrt(u * u + v * v + w * w) - 1.0) * min(rx, ry, rz), k)

    bulk = (1.03, 0.96, 0.90, 0.949)[variant] + 0.029 * ice
    # Rib cage, lower abdomen, pelvis, and the rising ridge of the spine.
    oval(-0.05, 2.184, 0.0, 1.61, 0.934, 0.911 * bulk)
    oval(-0.35, 1.959, 0.0, 1.04, 0.752, 0.951 * bulk, 0.247)
    oval(-1.11, 2.307 - 0.076 * ice, 0.0, 0.801, 0.846 - 0.076 * ice, 0.801 * bulk, 0.306, 0.116)
    oval(-0.531, 2.751, 0.0, 0.947, 0.355, 0.401 * bulk, 0.141, 0.064)
    # Pectoral sling suspended between the two forelimbs. Woolly mammoths
    # carried a high fat pad behind the neck and sloped toward the pelvis.
    oval(0.894, 2.338, 0.0, 0.727, 1.016 + 0.036 * bull, 0.83 * bulk, 0.186)
    oval(1.13, 1.937, 0.0, 0.524, 0.533, 0.514, 0.134)
    if ice:
        crown = (3.919, 3.618, 3.494, 3.293)[variant]
        oval(0.601, 2.878, 0.0, 0.974, crown - 2.878, 0.631 * bulk, 0.245, 0.391)
        oval(-0.036, 2.818, 0.0, 0.76, 0.412, 0.55, 0.237, 0.11)
    else:
        oval(0.954, 3.017, 0.0, 0.426, 0.378, 0.451 * bulk, 0.103)
    # Neck slopes into the back of a tall skull. The chin ends separately
    # beneath the lip. Calves have a wider forehead and a shorter jaw.
    oval(1.405, 2.486, 0.0, 0.62, 0.692, 0.638 * bulk, 0.14, 0.12)
    head = (1.04, 1.0, 0.959, 1.082)[variant]
    oval(1.926, 2.641, 0.0, 0.63, 0.651, 0.58 * head, 0.134, 0.138)
    oval(1.994, 2.176, 0.0, 0.396, 0.342 - 0.081 * young, 0.437 * head, 0.111, 0.14)
    oval(2.237, 2.028, 0.0, 0.203, 0.193, 0.318 * head, 0.067)
    oval(2.328, 2.73, 0.0, 0.264, 0.389, 0.405 * head, 0.101, -0.217)
    dome = (0.341, 0.308, 0.181, 0.076)[variant] if ice else 0.027
    oval(1.897, 2.963, 0.0, 0.488, 0.437 + dome + 0.052 * young, 0.487 * head, 0.177, -0.16)
    oval(2.012, 2.405, 0.356 * head, 0.262, 0.241, 0.205 * head, 0.131, 0.294)
    if not young:
        # The tusk grows from an extension of the maxilla, with a large
        # root. Blend its proximal socket into the cheek and upper lip.
        girth = (1.0, 0.894, 0.814)[variant]
        oval(2.077, 2.237, 0.338, 0.247, 0.239, 0.244 * girth, 0.103, -0.371, -0.186)
        oval(2.159, 2.122, 0.381, 0.198, 0.174, 0.194 * girth, 0.083, -0.447, -0.174)
    oval(2.093, 2.736, 0.391 * head, 0.218, 0.113, 0.171 * head, 0.057, -0.236)
    dist += 0.048 * bell(x, 2.18, 0.107) * bell(y, 2.627, 0.093) * bell(z, 0.492, 0.139)
    # Shoulder blade, triceps, quadriceps and point of the hip. Off-centre
    # insertions make each mass read in oblique light.
    oval(0.977, 2.122, 0.599 * bulk, 0.417, 0.81, 0.386 * bulk, 0.147, 0.196, -0.099)
    oval(1.173, 2.337, 0.723 * bulk, 0.193, 0.514, 0.216 * bulk, 0.101, -0.196, -0.164)
    oval(0.819, 1.893, 0.63 * bulk, 0.239, 0.564, 0.292 * bulk, 0.119, 0.039, 0.127)
    oval(-1.191, 2.029, 0.541 * bulk, 0.571, 0.819, 0.457 * bulk, 0.181, -0.037, -0.041)
    oval(-1.027, 1.687, 0.531 * bulk, 0.456, 0.633, 0.411 * bulk, 0.146, -0.272, 0.104)
    oval(-1.382, 1.676, 0.51 * bulk, 0.298, 0.574, 0.313 * bulk, 0.126, 0.133, 0.137)
    # Vertical contours of the supporting columns. Broad pads flatten only
    # below the toenails. The ankle narrows, then broadens around the hock.
    for fore in (False, True):
        guide = LEGS[0 if fore else 2][0]
        knots = np.array(
            [
                # height, offset along gait, half depth, half width
                (-0.033, 0.0, 0.001, 0.001),
                (0.009, 0.0, 0.248, 0.225),
                (0.062, 0.0, 0.295, 0.259),
                (0.129, -0.013, 0.29, 0.248),
                (0.201, -0.009, 0.269, 0.23),
                (0.293, -0.002, 0.224, 0.205),
                (0.458, 0.002, 0.226, 0.203),
                (0.573, 0.0, 0.237, 0.214),
                (0.693, 0.0, 0.256, 0.238),
                (0.819, 0.003, 0.257, 0.231),
                (0.941, -0.012, 0.253, 0.227),
                (1.107, -0.028, 0.261, 0.238),
                (1.226, -0.016, 0.303, 0.264),
                (1.346, -0.031, 0.327, 0.278),
                (1.462, -0.024, 0.355, 0.293),
                (1.597, 0.0, 0.361, 0.312),
                (1.804, 0.0, 0.391, 0.323),
                (2.189, 0.0, 0.366, 0.291),
                (2.456, 0.0, 0.043, 0.039),
            ]
        )
        if not fore:
            knots[0:5, 2:] *= 0.93
            knots[6:10, 1] -= [0.027, 0.073, 0.043, 0.011]
            knots[6:11, 2:] *= 0.993
            knots[10:16, 2:] *= [
                [1.03, 1.04],
                [1.11, 1.11],
                [1.223, 1.16],
                [1.26, 1.23],
                [1.272, 1.22],
                [1.29, 1.218],
            ]
            knots[10:16, 1] -= [0.034, 0.067, 0.112, 0.129, 0.143, 0.121]
        hy = np.clip(y.ravel(), knots[0, 0], knots[-1, 0])
        dx, rx, rz = PchipInterpolator(knots[:, 0], knots[:, 1:])(hy).T[:, :, None].astype("f")
        offset = PchipInterpolator(guide[::-1, 1], guide[::-1, 0])(
            np.clip(hy, guide[-1, 1], guide[0, 1])
        ).astype("f")
        width = track + 0.069 * ease(0.813, 1.51, y)
        axial = (x - offset[:, None] - dx) / rx
        lateral = (z - width) / rz
        leg = (np.sqrt(axial * axial + lateral * lateral) - 1.0) * rz
        leg = np.maximum(leg, np.maximum(0.003 - y, y - 2.418))
        weld(leg, 0.126)
    return surface_net(dist, -extent * step, step)


def muscles(ice, variant, track, close):
    mesh = shape_field(ice, variant, track, close)
    x, y, z = mesh.data[:, :3].T
    az = np.abs(z)
    # Deep anatomical shadows. Preserve these in the fur as well.
    socket = bell(x, 2.182, 0.143) * bell(y, 2.626, 0.097)
    behind_ear = bell(x, 1.458, 0.343) * bell(y, 2.548, 0.502)
    near_leg = ease(0.468, 0.899, np.abs(x)) * ease(0.093, 0.372, az)
    groin = ease(0.98, 1.286, y) * (1.0 - ease(1.332, 1.682, y))
    mesh.data[:, 8] = np.clip(
        0.31
        + 0.59 * ease(0.839, 2.24, y)
        + 0.421 * near_leg * ease(1.871, 1.183, y)
        - 0.344 * socket
        - 0.291 * behind_ear
        - 0.311 * groin * (1.0 - near_leg)
        - 0.243 * (1.0 - ease(0.138, 0.419, az)) * ease(1.75, 1.123, y)
        - 0.28 * ease(0.21, 0.006, y),
        0.13,
        1.0,
    )

    # Broad folds in the skin turn the specular lobe even between joints.
    def skin_relief(x, y, z):
        az = np.abs(z)
        sx = 0.661 + 0.211 * (y - 1.855)
        hip = -0.736 - 0.144 * (y - 1.922)
        ribs = bell(x, -0.027, 0.607) * bell(y, 2.192, 0.469)
        wrinkles = np.sin(x * 17.53 - 2.63 * (y - 2.0) ** 2 + 0.514 * np.cos(4.72 * z))
        folds = np.sin(43.27 * x + 9.133 * y + 2.041 * np.cos(7.797 * y) + 1.237 * np.sin(4.33 * z))
        side = ease(0.294, 0.736, az)
        limb = ease(1.487, 0.72, y) * ease(0.029, 0.24, y)
        helix = 57.0 * y + 2.164 * np.sin(x * 8.637 + z * 4.68) + 1.607 * np.cos(11.286 * y)
        cut = 0.029 * bell(x, sx, 0.069) * bell(y, 1.931, 0.477) + 0.035 * bell(
            x, hip, 0.087
        ) * bell(y, 1.933, 0.398)
        relief = side * (0.016 * ribs * wrinkles - cut + 0.013 * behind_ear * folds)
        relief += limb * (
            0.007 * np.sin(helix) - 0.012 * bell(y, 0.297 - 0.022 * np.sin(12.33 * x), 0.033)
        )
        relief += 0.0031 * folds * bell(y, 2.364, 1.114)
        return relief

    if close:
        # Turn the normals as well as the silhouette. Differentiating the
        # displacement field avoids seams at exceptional net vertices.
        n = mesh.data[:, 3:6]
        relief = skin_relief(x, y, z)
        h = 0.012
        gradient = np.column_stack(
            [
                (skin_relief(x + h, y, z) - skin_relief(x - h, y, z)),
                (skin_relief(x, y + h, z) - skin_relief(x, y - h, z)),
                (skin_relief(x, y, z + h) - skin_relief(x, y, z - h)),
            ]
        ) / (2.0 * h)
        mesh.data[:, :3] += n * relief[:, None]
        n[:] = unit(n - 0.631 * (gradient - n * np.sum(gradient * n, axis=1, keepdims=True)))

    # Blend each limb into only its own side of the torso. At the groin
    # the insertion fades toward the midline, without pulling the abdomen
    # forwards and backwards over the arc of a step.
    mesh.data[:, 6] = 64 * BODY + HEAD
    mesh.data[:, 7] = ease(1.272, 1.723, x)
    for i, (guide, side) in enumerate(LEGS):
        front = i < 2
        upper = LEG + 4 * i
        inside = (x > 0.0) if front else (x <= 0.0)
        mask = inside & (side * z > 0.0) & (y < 2.779) & (x < 1.659)
        # A thick heel and ankle revolve about an axis above the flat sole.
        pivot0 = guide[1, 1]
        pivot1 = guide[2, 1]
        along = ease(0.243, 0.786, np.abs(x)) * ease(0.0, 0.374, az)
        # The lowest row of the belly is still part of the torso. Blend
        # before reaching either symmetry plane, even under the stomach.
        distal = ease(1.472, 0.996, y)
        limb = ease(0.102, 0.613, np.abs(x)) * ease(0.011, 0.198, az)
        bound = along + distal * (limb - along)
        knee = ease(pivot0 + 0.29, pivot0 - 0.279, y)
        hock = ease(pivot1 + 0.277, pivot1 - 0.283, y)
        ankle = ease(0.411, 0.112, y)
        if front:
            bound *= ease(1.628, 1.361, x + (ease(0.986, 1.836, y) - 1.0) * 0.197)
        bulk = bound * ease(2.771, 1.519, y)
        # A negative code enables 4-weight skinning in the transition from
        # a mobile shoulder to the rib cage and neck. The distal segments
        # require only the two influences on either side of each hinge.
        index = np.where(hock >= 1.0, upper + 2, upper + 1)
        weight = np.where(hock >= 1.0, ankle, hock)
        calf = mask & (knee >= 1.0) & ((bulk >= 0.999) | (y < 0.981))
        mesh.data[calf, 6] = 65 * index[calf] + 1
        mesh.data[calf, 7] = weight[calf]
        thigh = mask & ~calf & (bulk > 0.001)
        neck = mesh.data[:, 7]
        weights = np.array(
            [(1.0 - bulk) * (1.0 - neck), (1.0 - bulk) * neck, bulk * (1.0 - knee), bulk * knee]
        )
        a, b, c, d = np.rint(np.clip(weights[:, thigh], 0.0, 1.0) * 255.0).astype("i")
        mesh.data[thigh, 6] = -(65536 * upper + 256 * a + b)
        mesh.data[thigh, 7] = 256 * c + d
    return mesh
