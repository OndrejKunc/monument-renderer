"""Intrinsic skin transfer from the two locally approved head studies.

Solve the cameras on the already sculpted subject. Work in a cylindrical
chart, using the radius of the actual skinned bind surface. Register the
turnaround panels to subregions of that chart. Remove light transport in
log RGB before merging the measured pigment, follicle and relief into the
material. No view is selected by the render camera, so marks stay attached
through head turns, skinning, diaphragm motion and the blink shapes.

The local reference files are optional. A checkout without them keeps the
same fitted anatomy, eyelid performance and a procedural skin material.
"""

from pathlib import Path

import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree


HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parent / "out" / "Faces"
NAMES = ("Walker", "Eira")
F = np.float32

# Centre of the corneal baseline in each 724px panel, px/mm and yaw.
VIEWS = (
    ((362, 302, 2.637, 0.0), (473, 300, 2.65, 32.0), (554, 301, 2.679, 90.0)),
    ((386, 295, 2.795, 0.0), (484, 291, 2.81, 36.0), (550, 291, 2.77, 90.0)),
)


def references(folder=REFERENCE):
    """Snapshot the bytes hashed by the material cache before decoding."""
    out = []
    for name in NAMES:
        path = folder / (name + ".png")
        out.append(path.read_bytes() if path.is_file() else None)
    return tuple(out)


def panels(encoded):
    if not encoded:
        return None
    image = cv2.imdecode(np.frombuffer(encoded, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Unreadable local head study")
    h, w, _ = image.shape
    if w != 3 * h:
        raise ValueError("Portraits use three equal square panels")
    if h != 724:
        image = cv2.resize(image, (2172, 724), interpolation=cv2.INTER_AREA)
    return np.split(image[:, :, ::-1], 3, axis=1)


def edge(a, b, x):
    w = np.clip((x - a) / (b - a), 0.0, 1.0)
    return w * w * (3.0 - 2.0 * w)


# Corresponding features in the rendered geometry study and the approved
# sheets. Primary alignment uses the measured volume and a pinhole camera.
# A smooth residual field accounts for lens and natural left/right offsets.
# Coordinates for oblique views are in the full 2172x724 sheet.
MATCH = (
    (
        (
            (198, 272, 195, 278),
            (264, 266, 259, 269),
            (333, 272, 334, 275),
            (390, 272, 393, 273),
            (455, 266, 461, 266),
            (528, 272, 520, 274),
            (240, 310, 237, 310),
            (276, 305, 275, 302),
            (316, 314, 317, 311),
            (409, 314, 409, 310),
            (448, 305, 449, 302),
            (485, 309, 491, 308),
            (362, 328, 364, 328),
            (316, 414, 314, 418),
            (362, 407, 365, 399),
            (408, 414, 413, 418),
            (339, 423, 337, 421),
            (385, 423, 393, 421),
            (360, 439, 366, 433),
            (287, 496, 294, 498),
            (322, 494, 327, 496),
            (362, 493, 366, 495),
            (399, 494, 403, 495),
            (435, 496, 439, 497),
            (361, 472, 366, 475),
            (362, 516, 366, 516),
            (362, 620, 363, 624),
            (202, 541, 189, 532),
            (526, 541, 529, 529),
            (243, 182, 239, 177),
            (362, 163, 362, 157),
            (485, 182, 488, 172),
        ),
        (
            (918, 376, 927, 374),
            (975, 331, 967, 333),
            (1051, 267, 1039, 276),
            (1074, 306, 1074, 311),
            (1121, 303, 1121, 302),
            (1149, 308, 1157, 312),
            (1180, 268, 1186, 272),
            (1166, 420, 1174, 414),
            (1202, 436, 1207, 428),
            (1131, 497, 1146, 497),
            (1191, 494, 1194, 496),
            (1201, 596, 1211, 597),
            (1003, 512, 994, 502),
            (1054, 570, 1064, 565),
            (1084, 171, 1088, 166),
        ),
        (
            (1746, 393, 1754, 391),
            (1777, 356, 1788, 358),
            (1881, 329, 1887, 329),
            (1939, 271, 1933, 278),
            (1967, 308, 1969, 308),
            (1987, 304, 1987, 305),
            (2002, 411, 2012, 411),
            (2006, 496, 2008, 495),
            (2012, 589, 2014, 590),
            (1811, 565, 1809, 556),
            (1925, 597, 1926, 594),
        ),
    ),
    (
        (
            (225, 252, 222, 256),
            (276, 240, 272, 240),
            (348, 257, 347, 258),
            (424, 257, 421, 257),
            (496, 240, 500, 237),
            (547, 252, 544, 252),
            (253, 295, 248, 303),
            (295, 296, 294, 295),
            (333, 301, 338, 307),
            (439, 301, 433, 305),
            (476, 296, 477, 294),
            (518, 295, 524, 301),
            (385, 330, 386, 330),
            (339, 416, 340, 420),
            (386, 407, 386, 405),
            (432, 416, 433, 421),
            (364, 420, 361, 424),
            (408, 420, 412, 425),
            (386, 438, 386, 437),
            (321, 495, 322, 498),
            (351, 493, 354, 496),
            (386, 494, 390, 494),
            (421, 493, 424, 495),
            (451, 495, 460, 494),
            (386, 473, 388, 475),
            (386, 523, 390, 523),
            (386, 606, 393, 608),
            (243, 522, 241, 509),
            (529, 522, 537, 509),
            (241, 191, 238, 189),
            (386, 170, 385, 165),
            (531, 191, 529, 189),
        ),
        (
            (916, 375, 924, 376),
            (957, 326, 958, 325),
            (1044, 249, 1050, 256),
            (1089, 290, 1087, 296),
            (1132, 292, 1132, 292),
            (1168, 296, 1170, 302),
            (1204, 251, 1198, 253),
            (1185, 418, 1186, 414),
            (1214, 434, 1217, 425),
            (1167, 491, 1154, 491),
            (1217, 490, 1214, 488),
            (1212, 588, 1206, 589),
            (964, 500, 978, 499),
            (1032, 562, 1042, 560),
            (1091, 173, 1095, 165),
        ),
        (
            (1740, 394, 1754, 391),
            (1782, 359, 1789, 361),
            (1882, 322, 1886, 325),
            (1943, 245, 1941, 244),
            (1974, 293, 1957, 293),
            (1998, 291, 1986, 291),
            (2017, 419, 2023, 418),
            (2011, 486, 1999, 490),
            (2017, 584, 2010, 583),
            (1811, 563, 1810, 559),
            (1925, 590, 1922, 590),
        ),
    ),
)


def _depth(woman, arc, height):
    """Recover the external radius in mm, filtering only the hidden walls.

    Use a local plane fit to avoid writing triangulation edges into the
    material. Eyes and other openings are masked before the merge.
    """
    from walker_elysian import model
    from walker_portrait import traveller
    from walker_likeness import origin

    skin = model() if woman else traveller()
    x, y, z = (1000.0 * skin.data[:, :3]).T
    y = y - origin(woman)[1]
    x = x - 23.0
    a = 120.0 * np.arctan2(z, x)
    r = np.hypot(x, z)
    facing = x * skin.data[:, 3] + z * skin.data[:, 5]
    hit = (
        (r > 41.0)
        & (r < 174.0)
        & (abs(a) < 185.0)
        & (abs(z) < 82.0)
        & (y > -142.0)
        & (y < 91.0)
        & (facing > 8.0)
    )
    metric = np.column_stack((a[hit], y[hit]))
    samples = np.stack((arc, height), -1)
    dist, idx = cKDTree(metric).query(samples, k=13)
    # Reject distant folds of the surface at a given texel.
    radius = r[hit][idx]
    nearest = np.median(radius[..., :5], axis=2, keepdims=True)
    wt = (1.0 / (0.76 + dist**2)) * np.exp(-(((radius - nearest) / 8.0) ** 2))
    d = metric[idx] - samples[..., None, :]
    q = np.concatenate((d, np.ones_like(d[..., :1])), axis=-1)
    hess = np.einsum("...i,...ij,...ik->...jk", wt, q, q)
    rhs = np.einsum("...i,...ij,...i->...j", wt, q, radius)
    bound = np.diag([0.313, 0.313, 0.0])
    sol = np.linalg.solve(hess + bound, rhs[..., None])
    return np.nan_to_num(sol[..., 2, 0], nan=80.0).clip(42.0, 172.0).astype(F)


def _camera(woman, index, arc, height, radius):
    from walker_likeness import origin

    cx, cy, s, yaw = VIEWS[woman][index]
    angle = np.deg2rad(yaw)
    co, si = np.cos(angle), np.sin(angle)
    x = radius * np.cos(arc / 120.0) + 23.0 - origin(woman)[0]
    z = radius * np.sin(arc / 120.0)
    gain = s * 1823.0 / (1823.0 - co * x - si * z)
    uv = np.stack((cx + gain * (si * x - co * z), cy - gain * height), axis=-1)
    match = np.array(MATCH[woman][index], dtype=F) - [index * 724.0, 0.0, index * 724.0, 0.0]
    residual = RBFInterpolator(match[:, :2], match[:, 2:] - match[:, :2], smoothing=276.0)
    uv += residual(uv.reshape(-1, 2)).reshape(uv.shape)
    return uv.astype(F)


def _blur(log, sigma):
    return cv2.GaussianBlur(log, (0, 0), sigma)


def _intrinsic(image, woman):
    # Log reflectance. Long-wave intensity is the key light. Short waves
    # carry microcontrast, skin colour variation, hair roots and wrinkles.
    log = 2.2 * np.log(np.maximum(image.astype(F) / 255.0, 0.054))
    micro = log - _blur(log, 1.31)
    local = _blur(log, 1.31) - _blur(log, 6.43)
    region = _blur(log, 6.43) - _blur(log, 26.0)
    luma = np.array([0.37, 0.47, 0.16], F)
    chroma = _blur(log, 2.14) - np.array(
        [0.0, -0.497, -0.747] if woman else [0.0, -0.637, -0.937], F
    )
    chroma -= (chroma @ luma)[:, :, None]
    # Range compression protects pigment around the deep alar crease.
    contrast = np.clip(1.89 * micro + 0.649 * local, -0.94, 0.398)
    contrast += ((region @ luma) * 0.422).clip(-0.286, 0.162)[:, :, None]
    colour = 0.497 * np.clip(chroma, -0.248, 0.242) + 0.919 * contrast
    bump = (micro @ luma + 0.136 * (local @ luma)).clip(-0.334, 0.223)
    return np.dstack((colour, bump))


def bake(woman, images, size):
    """Return log-albedo, micro-relief and coverage in the bind-space UVs."""
    if images is None:
        return None
    # Only the face half of the full atlas has real observations.
    j0, j1 = round(0.14 * size), round(0.86 * size)
    k0, k1 = round(0.117 * size), round(0.882 * size)
    w, h = j1 - j0, k1 - k0
    # Solve the smooth part of the correspondence on a coarse grid.
    # Sample actual pores at full resolution, after interpolation.
    rows, cols = 128, 174
    u0 = j0 + (np.arange(cols, dtype=F) + 0.5) * w / cols
    v0 = k0 + (np.arange(rows, dtype=F) + 0.5) * h / rows
    a0, y0 = np.meshgrid((u0 / size - 0.5) * 490.0, v0 / size * 290.0 - 170.71)
    radius = _blur(_depth(woman, a0, y0), 1.179)
    a = ((np.arange(j0, j1, dtype=F)[None, :] + 0.5) / size - 0.5) * 490.0
    y = (np.arange(k0, k1, dtype=F)[:, None] + 0.5) / size * 290.0 - 170.71
    score = np.zeros((h, w, 4), F)
    az = abs(a)
    for i, image in enumerate(images):
        uv = _camera(woman, i, a0 if not i else abs(a0), y0, radius)
        uv = cv2.resize(uv, (w, h), interpolation=cv2.INTER_CUBIC)
        # Keep the near cheek from the frontal camera through the eyes
        # and alae. The grazing view supplies the sideburn and masseter.
        front = edge(77.0, 43.0, az)
        side = edge(83.0, 131.0, az)
        weight = (front, (1.0 - front) * (1.0 - side), side)[i]
        intrinsic = _intrinsic(image, woman)
        if i:
            # A mirrored side reference is used only beyond the visible
            # front chart. Offset it slightly to avoid bilateral freckles.
            uv[..., 1] += edge(-46.0, -113.0, a) * (1.3 + 2.7 * np.sin(y * 0.074))
        warped = cv2.remap(intrinsic, uv, None, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        score += warped * weight[..., None]

    limit = (71.0 if woman else 61.0) - np.clip(az - 36.0, 0.0, 91.0) * 0.594
    bottom = (-110.0 if woman else -118.0) + np.maximum(az - 41.0, 0.0) * 0.284
    # Below the temple we can carry the skin a little further towards
    # the ear, keeping the outer jaw and sideburn connected.
    reach = np.interp(
        y,
        [-121.0, -99.0, -69.0, -36.0, -16.0, 9.0, 43.0],
        [37.0, 90.0, 127.0, 143.0, 129.0, 85.0, 61.0],
    ).astype(F)
    fade = (
        edge(limit, limit - 13.0, y)
        * edge(bottom - 3.0, bottom + 12.0, y)
        * edge(reach + 19.0, reach - 8.0, az)
    )
    # Cornea, lashes, inner tear duct and pupil have their own geometry.
    # Leave only the pigment surrounding the actual lid folds.
    eye = ((az - 36.1) / 21.3) ** 2 + ((y + 1.26) / 9.76) ** 2
    fade *= edge(0.84, 1.94, eye)
    # The creases and eyebrow hair fibres are fitted independently.
    # Preserve the surrounding complexion without a static second arch.
    brow = ((az - 33.0) / 35.0) ** 4 + ((y - (17.0 if woman else 12.0)) / 8.46) ** 4
    fade *= 0.051 + 0.949 * edge(0.16, 2.47, brow)
    # Clip the oblique crop under the dense temporal hair.
    fade *= 1.0 - edge(95.0, 139.0, az) * edge(-49.0, -23.0, y)
    # Dark nostril openings and the closed mouth are geometric crevices
    # and must not be re-projected as black pigment above either edge.
    nostril = ((az - 8.6) / 8.71) ** 2 + ((y + 44.12) / 5.64) ** 2
    fade *= 0.144 + 0.856 * edge(0.21, 1.67, nostril)
    seam = y + (70.71 if woman else 72.14)
    fold = edge(0.1, 2.68, abs(seam))
    fade *= 1.0 - (1.0 - fold) * edge(33.0, 24.0, az)
    fade *= 1.0 - 0.165 * edge(17.0, 8.0, abs(seam)) * edge(33.0, 20.0, az)
    return (slice(k0, k1), slice(j0, j1)), score[..., :3], score[..., 3], fade


def stromal_detail(sources, angle, radius):
    """Samples of the actual iris pigment, in two halves of one sheet.

    Under the upper eyelid, the incident softbox obscures the iris. Use
    a second sector from the unobstructed lower field there so reflections
    on the rendered eye always come from the scene. The pupil and limbal
    edge are formed optically in the renderer.
    """
    measured = np.zeros_like(radius)
    half = radius.shape[1] // 2
    for i, encoded in enumerate(sources):
        if not encoded:
            continue
        eye = panels(encoded)[0]
        cx, cy, r = [(275.32, 301.76, 16.08), (294.23, 294.63, 18.02)][i]
        band = (slice(None), slice(i * half, (i + 1) * half))
        theta = angle[band]
        rr = np.clip(radius[band], 0.339, 0.914)
        sweep = np.where(theta > 0.0, np.pi - theta, theta)
        u = np.cos(sweep) * rr
        v = np.abs(np.sin(sweep)) * rr
        x = cx + r * u
        y = cy + r * v * (0.754 + 0.106 * i)
        value = cv2.cvtColor(eye, cv2.COLOR_RGB2GRAY).astype(F)
        falloff = np.clip(value - _blur(value, 1.42), -26.0, 23.0)
        pigment = cv2.remap(falloff, x.astype(F), y.astype(F), cv2.INTER_CUBIC)
        measured[band] = (
            pigment * (0.0121 + 0.0037 * i) * edge(0.279, 0.432, rr) * edge(0.969, 0.774, rr)
        )
    return measured


def transfer(woman, encoded, albedo, relief):
    """Merge measured pigment and relief into the linear UNORM8 maps."""
    fields = bake(woman, panels(encoded), albedo.shape[0])
    if fields is None:
        return
    region, log, detail, confidence = fields
    strength = confidence[..., None]
    log *= strength
    current = albedo[region]
    rgb = current[..., :3].astype(F)
    rgb *= np.exp(log)
    current[..., :3] = np.clip(rgb + 0.5, 0.0, 255.0).astype("u1")
    # Tangent slope is proportional to a mm derivative of the relief.
    # Skin pores scatter light. Dark beard ink is not displaced one for one.
    cut = relief[region]
    layer = confidence * detail
    for axis, weight in enumerate((0.175, 0.296)):
        s = cv2.Sobel(layer, cv2.CV_32F, int(axis == 0), int(axis == 1), ksize=3)
        dest = cut[..., axis].astype(F) - s * (255.0 * weight)
        cut[..., axis] = np.clip(dest + 0.5, 0.0, 255.0).astype("u1")
    oil = cut[..., 3].astype(F) + 144.0 * layer
    cut[..., 3] = np.clip(oil + 0.5, 0.0, 255.0).astype("u1")
