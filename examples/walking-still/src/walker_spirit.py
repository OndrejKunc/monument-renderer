"""The figure exiting the scanner. All streamers start at a weighted
vertex of the dressed silhouette and move with the very same skeleton."""

import numpy as np
from monument.geometry import Shape, gridcols, normals
from monument.space import v
from walker_form import ramp
from walker_mesh import select


def inlay(mesh):
    """Follow a second, leaner silhouette inside the discarded machine.

    Cut down the padding across the lumbar area. Keep the four limbs on
    their original axes so elbows, shoes and the backs of the hands meet.
    """
    from walker_cloth import cloth_normals

    coords = mesh.data[:, :3]
    x, y, z = coords.T
    n = cloth_normals(False)
    arms = ramp(0.168, 0.247, abs(z)) * ramp(0.619, 0.811, y)
    reach = ramp(0.132, 0.285, y) * ramp(1.366, 1.257, y)
    middle = ramp(0.561, 0.797, y) * ramp(1.211, 0.987, y) * (1.0 - arms)
    thigh = ramp(0.208, 0.489, y) * ramp(0.833, 0.62, y)
    blade = ramp(0.991, 1.207, y) * ramp(1.357, 1.231, y)
    fill = (0.0015 - 0.009 * thigh - 0.0052 * arms + 0.008 * blade) * reach
    fill += 0.0075 * ramp(1.195, 1.30, y) * ramp(1.41, 1.353, y)
    pos = coords + n * fill[:, None]
    pos[:, 0] -= 0.212 * middle * (x - 0.022)
    pos[:, 0] += 0.009 * ramp(0.053, -0.12, x) * middle
    pos[:, 2] -= middle * z * 0.154
    pos[:, 2] *= 1.0 + 0.035 * blade
    return pos, n


def plumes(mesh, points):
    """Emit slender three-sided tubes, biased towards the trailing edge.

    The UV pair stays with the bones. The phase along a strand is constant
    around the triangle, so brightness interpolates only along its length.
    """
    g = np.random.default_rng(4191)
    n = 1291
    m = 37
    d = mesh.data
    x, y, z = points.T
    valid = (y > 0.122) & (y < 1.702) & (x < 0.004 + 0.034 * np.sin(23.0 * y))
    score = (0.376 + 0.499 * ramp(0.157, -0.057, x) + 1.074 * ramp(1.07, 1.386, y)) * valid
    idx = g.choice(len(x), n, p=score / score.sum())
    r = np.linspace(0.0, 0.97, m, dtype="f")
    ao = np.broadcast_to(np.arange(n)[:, None, None] + r[None, :, None], (n, m, 3))
    vtx = np.repeat(points[idx], 3 * m, axis=0)
    uv = np.repeat(d[idx, 6:8], 3 * m, axis=0)
    angle = np.linspace(0.0, 2 * np.pi, 3, endpoint=False)
    section = np.column_stack((np.zeros(3), np.cos(angle), np.sin(angle)))
    nv = np.broadcast_to(section, (n, m, 3, 3))
    faces = gridcols(3, m, True)[None] + 3 * m * np.arange(n)[:, None, None]
    return Shape(vtx, faces, nv, uv, ao.ravel())


def contours(actor):
    if actor.woman or actor.shell:
        return
    mesh = actor.mesh
    pos, n = inlay(mesh)
    core = select(mesh, pos=pos, normal=normals(pos, mesh.indices))
    actor.sew(core, actor.material(155, "291721", 0.23, 0.31, wear=0.02))
    actor.sew(plumes(mesh, pos), actor.material(158, "fba849", 0.0, 0.64, wear=0.0))
