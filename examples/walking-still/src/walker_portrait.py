"""Walking Still • the two people on the shore. Sculpting in anatomical metres.

The traveller keeps his face from the first footprint through the last.
Work on the original common bind survey before hair roots, tangent directions,
cavity and fabric panels are read from it. The original actor is never mutated.
"""

from functools import lru_cache

import numpy as np

from monument.geometry import Shape
from walker_form import ramp


HISTORY = {
    "pond",
    "savanna",
    "fire",
    "ice",
    "summit",
    "fields",
    "nile",
    "silk",
    "palms",
    "marble",
    "empire",
    "voyage",
    "flight",
}
HORIZON = HISTORY | {
    "moon",
    "street",
    "city",
    "bridge",
    "ring",
    "meadow",
    "ascent",
    "threshold",
    "galaxies",
    "strand",
    "answer",
}


@lru_cache(maxsize=1)
def traveller():
    from walker_mesh import anatomy

    adult = anatomy(False)
    p = adult.data[:, :3].copy()
    x, y, z = adult.data[:, :3].T
    az = abs(z)
    side = np.sign(z)

    def form(cy, ry, cz, rz):
        return np.exp(-(((y - cy) / ry) ** 2) - ((az - cz) / rz) ** 2)

    # Narrow glabella leading into a continuous dorsal line, angular tip and
    # a softer, slightly lifted columella. The eyelid margins remain anchored.
    front = ramp(0.098, 0.142, x)
    bridge = front * ramp(0.021, 0.009, az)
    p[:, 0] += bridge * (
        0.0042 * form(1.562, 0.018, 0, 0.012) + 0.0041 * form(1.541, 0.014, 0, 0.013)
    )
    p[:, 0] -= 0.0025 * front * form(1.535, 0.01, 0.018, 0.006)
    p[:, 1] += 0.0031 * front * form(1.541, 0.014, 0.002, 0.013)
    p[:, 2] -= side * 0.0031 * front * form(1.54, 0.019, 0.016, 0.009)
    p[:, 0] += 0.0021 * front * form(1.59, 0.01, 0.024, 0.021)
    p[:, 1] -= 0.0011 * front * form(1.586, 0.008, 0.023, 0.013)
    # A high zygomatic arch and plane break underneath. The broad gonial
    # angle is lower on one side, with a plane running forward to the chin.
    profile = ramp(0.022, 0.103, x)
    cheek = profile * form(1.549, 0.014, 0.054, 0.021)
    hollow = profile * form(1.517, 0.022, 0.054, 0.021)
    angle = ramp(0.013, 0.052, x) * form(1.477, 0.024, 0.051, 0.023)
    p[:, 2] += side * (0.0007 * cheek - 0.00073 * hollow + 0.00271 * angle)
    p[:, 0] += 0.0004 * cheek - 0.0013 * hollow + 0.00126 * angle
    p[:, 1] -= (0.00347 + 0.00064 * side) * angle
    chin = front * form(1.467, 0.016, 0.006, 0.029)
    p[:, 0] += 0.0042 * chin - 0.0042 * front * form(1.502, 0.017, 0.007, 0.024)
    p[:, 1] -= 0.0031 * chin
    p[:, 2] += 0.002 * side * chin * ramp(0.002, 0.021, az)
    p[:, 1] += 0.00071 * side * front * form(1.5, 0.008, 0.019, 0.009)
    from walker_likeness import fit, smooth
    from walker_elysian import _creases

    use = (p[:, 1] > 1.39) & (abs(p[:, 2]) < 0.144)
    a = p[use] * 1000.0
    delta = fit(a, False)
    ids = np.cumsum(use) - 1
    faces = adult.indices[use[adult.indices].all(1)]
    delta = smooth(a, delta, ids[faces], False)
    original = adult.data[use, :3] * 1000.0
    delta = _creases(original, (a - original) + delta, ids[faces])
    p[use] = (original + delta) * 0.001
    return Shape(p, adult.indices, uv=adult.data[:, 6:8], ambient=adult.data[:, 8])


def complexion(actor):
    if actor.woman:
        return "e6b69b"
    return "e7b597"


@lru_cache(maxsize=8)
def orbital(woman, depth=False):
    # Positions of the margins in mm. The corners are not at the same
    # height. The outer canthus curves down towards the zygomatic arch.
    stations = [-16, -13, -10, -7, -4, -1, 1, 4, 7, 10, 13, 16]
    if woman:
        up = [1.0, 0.6, 1.9, 4.2, 5.9, 6.6, 6.72, 6.14, 4.91, 3.55, 1.42, 0.39]
        lo = [0.3, -1.7, -1.9, -2.61, -3.0, -3.52, -3.65, -3.65, -3.3, -2.46, -1.31, 0.1]
        cut = [0.4, 0.25, 0.11, -0.61, -1.36, -1.56, -1.77, -1.33, -0.74, -0.08, 0.29, 0.256]
    else:
        up = [-2.7, -2.5, -1.0, 1.38, 2.88, 3.56, 3.55, 3.29, 2.26, 0.66, -1.07, -1.31]
        lo = [-4.3, -4.48, -4.17, -4.43, -4.9, -5.43, -5.63, -5.79, -5.74, -4.93, -3.89, -1.47]
        cut = [-3.44, -3.27, -3.11, -3.16, -3.29, -3.58, -3.78, -3.66, -3.51, -3.17, -2.59, -1.46]
    from walker_elysian import lid_curves

    front = (
        None if woman else [7.6, 8.2, 9.08, 10.49, 12.2, 12.81, 12.76, 11.97, 10.3, 7.59, 4.7, 3.8]
    )
    lower = (
        None if woman else [9.0, 8.21, 7.4, 9.81, 10.9, 11.44, 11.42, 10.2, 9.56, 6.54, 4.27, 3.47]
    )
    up, lo, cut, front, lower = lid_curves(stations, up, lo, cut, front, lower, woman=woman)
    if depth:
        return front, lower
    return stations, up, lo, cut


def shutters(mesh, woman):
    """Fold the actual orbital rim down over the cornea. The base face has
    independent loops on both sides of the tarsal crease. A second survey of
    these loops makes a clean natural fold when the travelling man closes his
    eyes. The unused second weight pair holds the shape key while the first
    full-weight joint still identifies a rigid head vertex.
    """
    from monument.geometry import normals
    from walker_form import Form, HEAD

    if woman:
        from walker_elysian import reshape

        reshape(mesh)
    # The strongest part of the silhouette moves through the nostrils,
    # eyelid rims and lip contact. Subdivide on their tangent planes before
    # encoding blink weights. Keep the original skin and neck seams intact.
    from walker_mesh import refined_ends

    x0, y0, z0 = mesh.data[:, :3].T
    h0 = y0 + 0.0405 * woman
    face = (h0 > 1.442) & (h0 < 1.639) & (x0 > 0.077) & (abs(z0) < 0.078)
    if np.any(face):
        sub = refined_ends(mesh, face)
        mesh.data, mesh.indices = sub.data, sub.indices
        from walker_likeness import soften

        soften(mesh, woman)
    centre = Form(woman).eye
    p = mesh.data[:, :3]
    x, y, z = p.T
    f = mesh.indices
    dx = (x - centre[0]) * 1000
    dy = (y - centre[1]) * 1000
    dz = (abs(z) - centre[2]) * 1000
    stations, up, lo, cut = orbital(woman)
    upper = np.interp(dz, stations, up)
    lower = np.interp(dz, stations, lo)
    seam = np.interp(dz, stations, cut)
    width = np.clip((upper - lower) * 0.551, 0.0, 1.0)
    # The outer canthus recedes behind the globe, and the rim there is
    # only a few millimetres deep. Carry this part of the fold all the way.
    near = ramp(-0.7, 3.13, dx) * ramp(17.5, 14.2, abs(dz))
    close = near * width
    top = dy > 0.55 * lower + 0.45 * upper
    height = np.where(top, upper, lower)
    # The upper margin folds downward, the lower one travels about a fifth
    # of the total distance. Both sides soften in the orbicularis.
    space = abs(dy - height)
    falloff = 1.0 - ramp(0.56, np.where(top, 11.67, 7.13), space)
    margin = close * falloff
    move = (
        seam - height + np.where(top, -0.58, 0.51) * (1.0 + 0.451 * ramp(7.0, 13.0, dz))
    ) * margin
    # Follow the very shallow arc over the cornea with a small central rim.
    arc = 13.41 - 0.032 * dz * dz - 0.151 * dz - 0.026 * (dy + move + 1.6) ** 2
    push = ((arc + 0.09 * top) - dx) * margin * ramp(0.3, 8.0, dx) * 0.69
    # In repose the skin doubles back at the superior palpebral crease.
    # As the upper lid descends the tarsal plate rolls out across that
    # hollow. Blend the forward layer onto a shallow convex surface.
    forward = ramp(7.7, 10.86, dx + 0.034 * dz * dz + 0.151 * dz)
    over = top * close * forward * ramp(0.33, 1.53, space) * ramp(9.73, 5.04, space)
    full = 13.46 - 0.032 * dz * dz - 0.151 * dz - 0.018 * (dy + move + 1.6) ** 2
    push += (full + 0.362 * ramp(0.1, 6.7, space) - dx - push) * 0.956 * over
    altered = p.copy()
    altered[:, 0] += 0.001 * push
    altered[:, 1] += 0.001 * move
    seen = (close > 0.001) & (space < 12.1)
    n = normals(altered, f)[seen]
    # The upper tarsal crease relaxes in closure. The eyelid region turns
    # almost continuously over the globe, including at the former crease.
    globe = np.stack(
        (np.ones_like(dx), 0.018 + 0.046 * (dy + move), np.sign(z) * (0.131 + 0.057 * dz)), axis=1
    )[seen]
    globe /= np.linalg.norm(globe, axis=1, keepdims=True)
    mask = (close * top * ramp(0.13, 1.21, space) * ramp(11.9, 5.1, space))[seen, None]
    n += np.maximum(0.927 * mask, 0.991 * over[seen, None]) * (globe - n)
    n /= np.maximum(1.0e-6, np.linalg.norm(n, axis=1, keepdims=True))

    # Signed position at 0.13/0.18 mm, azimuth/elevation at 6/5 bits.
    def encode(val, levels):
        return np.minimum(levels - 1, np.maximum(0.0, np.rint(val * levels))).astype(np.uint32)

    a = encode(0.5 + push[seen] / 8.0, 64)
    b = encode(0.5 + move[seen] / 22.0, 128)
    c = encode(0.5 + np.arctan2(n[:, 2], n[:, 0]) / (2 * np.pi), 64)
    d = encode(0.5 + np.arcsin(np.clip(n[:, 1], -1.0, 1.0)) / np.pi, 32)
    mesh.data[seen, 6] = (HEAD << 19) | (29 << 14) | (127 << 7)
    mesh.data[seen, 7] = (a << 18) | (b << 11) | (c << 5) | d
    return mesh
