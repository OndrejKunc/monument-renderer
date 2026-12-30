"""An original head sculpt in the traveller's bind space.

Coordinates inside the sculpt are in mm. Positive X is anterior, Y up,
the subject's right ear is at positive Z. The orbital centres and the
attachment below the neck stay at the shared rig's surveyed stations.
Every adjustment acts in volume so it reaches the inside of a nostril,
both sides of a lip and the eyelid margin consistently.
"""

from functools import lru_cache

import numpy as np
from scipy.interpolate import PchipInterpolator

from monument.geometry import normals
from walker_form import ramp
from walker_likeness import fit, smooth, aperture, contour, cup


def eye_frame(p):
    """Tilt the palpebral fissures and bring the upper tarsus down.
    The corneas retain their physical positions and radius.
    """
    x, y, z = p.T
    a = abs(z)
    u = a - 32.83
    v = y - 1533.21
    side = np.sign(z)
    inner = np.exp(-(((u + 10.7) / 10.0) ** 2))
    outer = np.exp(-(((u - 13.0) / 11.0) ** 2))
    central = np.exp(-((u / 10.6) ** 2))
    orb = ramp(108.0, 124.0, x) * ramp(16.1, 9.3, abs(v))
    twist = (0.937 + 0.043 * side) * outer - 1.62 * inner
    arch = ramp(-3.2, 5.2, v)
    lower = -0.534 * central - 1.16 * outer + 0.461 * inner
    drop = 0.414 * central + 0.856 * outer + 0.361 * inner
    dy = (twist + lower * (1.0 - arch) - arch * drop - 1.09 * ramp(18.0, 12.0, abs(u))) * orb

    # Maintain a shallow roll over the globe at the lid margin. Add a
    # thin crease beneath the supraorbital plane. A few tenths of a mm
    # matter here, especially when the light catches the wet edge.
    depth = x - 120.2
    new_height = v + dy
    roll = (v + new_height) * (v - new_height) / (25.0 - 6.3 * ramp(4.0, 14.0, abs(u)))
    dx = roll * ramp(1.7, 9.0, depth) * orb * ramp(14.06, 9.3, abs(u))
    bow = 9.71 - 0.022 * u * u
    rim = ramp(106.0, 128.0, x) * np.exp(-((u / 17.6) ** 2))
    dx += (
        0.31 * np.exp(-(((v - 7.9) / 2.3) ** 2)) - 0.67 * np.exp(-(((v - bow) / 1.47) ** 2))
    ) * rim
    dx += 0.185 * np.exp(-(((v + 5.0) / 2.1) ** 2)) * rim
    dx -= 0.221 * np.exp(-(((v + 7.13) / 2.3) ** 2)) * rim
    # Rounded support at the lateral angle and the inner tear trough.
    dx += 0.973 * np.exp(-(((u - 13.0) / 6.1) ** 2) - ((v + 4.0) / 7.9) ** 2) * ramp(93.0, 121.0, x)
    dx += (
        1.711 * np.exp(-(((u + 10.9) / 6.7) ** 2) - ((v + 9.0) / 5.71) ** 2) * ramp(106.0, 131.0, x)
    )
    arch0 = np.exp(-(((u - 5.0) / 23.0) ** 2) - ((v - 18.0) / 6.81) ** 2) * ramp(78.0, 128.0, x)
    dx += (1.71 + 0.193 * side) * arch0
    dx += 0.691 * np.exp(-(((u - 7.8) / 10.3) ** 2) - ((v - 8.3) / 3.3) ** 2) * rim
    dy += (0.772 + 0.263 * side) * arch0
    # Give the outer corner a slightly longer, finer taper.
    dz = 1.571 * side * np.tanh(u * 0.119) * orb * ramp(24.0, 13.0, abs(u))
    return np.column_stack((dx, dy, dz))


def _creases(source, delta, indices):
    """Protect the narrow diagonal triangles along the orbital creases.

    A long chord of a curved surface can cross a vertex only tenths of a
    millimetre away. Relax the *change*, keeping the original crease intact.
    """
    base = source[indices]
    n = np.cross(base[:, 1] - base[:, 0], base[:, 2] - base[:, 0])
    edge = np.roll(base, -1, axis=1) - base
    sq = np.sum(edge * edge, axis=2)
    thin = np.sum(n * n, axis=1) < (0.152 * sq.max(1)) ** 2
    longest = sq[thin].argmax(1)
    f = indices[thin]
    f = np.take_along_axis(f, (longest[:, None] + np.arange(3)[None, :]) % 3, axis=1)
    a, b, c = f.T
    ray = source[b] - source[a]
    n = n[thin]
    ratio = (
        np.einsum("ij,ij->i", ray, source[c] - source[a])
        / np.maximum(1.0e-9, np.einsum("ij,ij->i", ray, ray))
    )[:, None]
    for _ in range(6):
        q = source[f] + delta[f]
        turns = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        bent = (turns * n).sum(1) < 0.34 * (n * n).sum(1)
        if not bent.any():
            break
        line = delta[a] + ratio * (delta[b] - delta[a])
        delta[c[bent]] = line[bent]
    # The canthal corners contain loops separated by as little as a tenth
    # of a millimetre. Check their oriented area after fitting. A slack
    # constraint along the gradient of that area restores a safe clearance
    # and leaves both adjacent lids in place even at the tightest fold.
    area = np.cross(base[:, 1] - base[:, 0], base[:, 2] - base[:, 0])
    size = np.linalg.norm(area, axis=1)
    unit = area / np.maximum(size[:, None], 1.0e-9)
    for _ in range(12):
        points = source[indices] + delta[indices]
        new = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
        signed = np.einsum("ij,ij->i", new, unit)
        thin = signed < size * 0.161
        if not thin.any():
            break
        q = points[thin]
        gradient = np.cross(np.roll(q, -1, axis=1) - np.roll(q, 1, axis=1), unit[thin, None, :])
        power = np.maximum(1.0e-8, np.einsum("ijk,ijk->i", gradient, gradient))
        step = 0.77 * (0.191 * size[thin] - signed[thin]) / power
        np.add.at(delta, indices[thin], step[:, None, None] * gradient)
    return delta


def reshape(mesh):
    """Change the newly selected skin mesh, never the shared body scan."""
    p = mesh.data[:, :3]
    use = (p[:, 1] > 1.332) & (abs(p[:, 2]) < 0.144)
    a = p[use] * 1000.0
    change = fit(a, True) + eye_frame(a)
    ids = np.cumsum(use) - 1
    faces = mesh.indices[use[mesh.indices].all(1)]
    change = smooth(a, change, ids[faces], True)
    change = _creases(a, change, ids[faces])
    p[use] = (a + change) * 0.001
    n = normals(p, mesh.indices)
    blend = ramp(1.355, 1.391, p[:, 1]) * ramp(0.138, 0.097, abs(p[:, 2]))
    mesh.data[:, 3:6] += blend[:, None] * (n - mesh.data[:, 3:6])
    return mesh


@lru_cache(maxsize=1)
def model():
    """The same geometry in bind space for dermal attachments and hair."""
    from walker_mesh import anatomy, select

    return reshape(select(anatomy(True)))


def lid_curves(zone, up, bottom, seam, front=None, lower=None, woman=True):
    """Survey both tarsal edges on the new face, including the lateral
    sweep. The same curves guide closure, eyelash roots and the wet edge.
    """
    if front is None:
        front = [9.6, 10.2, 9.5, 10.7, 11.8, 12.6, 12.61, 12.0, 10.4, 7.3, 5.3, 4.7]
    if lower is None:
        lower = [9.2, 9.3, 9.47, 11.0, 12.51, 13.07, 13.04, 12.08, 10.96, 8.17, 5.08, 3.8]

    def warp(heights, depth):
        from walker_form import Form

        centre = Form(woman).eye * 1000.0
        p = centre + np.column_stack((depth, heights, zone))
        q = p + fit(p, woman)
        if woman:
            q += eye_frame(p)
        q += contour(q, woman)
        q += aperture(q, woman)
        q = q + cup(q, woman) - centre
        return PchipInterpolator(q[:, 2], q[:, :2])(zone).T

    xf, high = warp(up, front)
    xl, low = warp(bottom, lower)
    _, cut = warp(seam, front)
    return high, low, cut, xf, xl
