"""One-off preparation of the two actors, independent of the film renderer.

Input: Blender Studio Human Base Meshes 1.4.1 (CC0), adult human models.
Run with the same Python environment as Monument, e.g.
python src/walker_extract.py path/to/archive.zip --blender path/to/blender
Only the dressed .npz assets are needed to render or to alter the wardrobe.
"""

import argparse
import hashlib
from pathlib import Path
import subprocess
import sys
import zipfile

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "walker"
OUTPUT = ROOT / "assets" / "walker"
SOURCE = "human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend"
DIGEST = "811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515"


def extract():
    import bpy

    with bpy.data.libraries.load(str(CACHE / "actor.blend"), link=False) as (_, library):
        library.objects = ["GEO-body_male_realistic", "GEO-body_female_realistic"]
    for obj in library.objects:
        bpy.context.scene.collection.objects.link(obj)
        obj.hide_viewport = False
        for modifier in obj.modifiers:
            modifier.show_viewport = True
    bpy.context.view_layer.update()
    for name, obj in zip(("male", "female"), library.objects):
        shape = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        p = np.empty(len(shape.data.vertices) * 3, "f")
        shape.data.vertices.foreach_get("co", p)
        x, y, z = p.reshape(-1, 3).T
        p = np.stack([-y, z, -x], axis=-1)
        f = np.empty(len(shape.data.loop_triangles) * 3, np.int32)
        shape.data.loop_triangles.foreach_get("vertices", f)
        np.savez(CACHE / (name + ".npz"), p=p, f=f.reshape(-1, 3))


def adjacency(p, f):
    from scipy.sparse import coo_matrix

    i, j = f.ravel(), f[:, [1, 2, 0]].ravel()
    m = coo_matrix((np.ones(len(i), "f"), (i, j)), shape=(len(p), len(p))).tocsr()
    m = m + m.T
    return m.multiply(1.0 / np.maximum(1, m.sum(1))).tocsr()


def smooth_mesh(m, x, n):
    for _ in range(n):
        x = m @ x
    return x


def unit(x):
    return x / np.maximum(1e-8, np.linalg.norm(x, axis=1, keepdims=True))


def dress(p, f, a):
    """Sew a modest linen base layer into the model, with the original
    topology around the limbs retained for seamless deformation."""
    from walker_form import body_z, ramp

    x, y, z = p.T
    sleeve = ramp(-0.012, 0.013, abs(z) - body_z(y, a.woman)) * ramp(0.61, 0.675, y)
    top = a.throat[1] + 0.02 - 0.037 * sleeve
    bottom = 0.578 + sleeve * 0.55
    fitted = ramp(top + 0.023, top - 0.009, y) * ramp(bottom - 0.012, bottom + 0.043, y)
    # Elliptical seam enclosing the body, easing out at hips and collar.
    h = y + (0.029 if a.woman else 0)
    cx = np.interp(h, [0.64, 0.85, 1.0, 1.21, 1.37], [0.024, 0.007, 0.024, 0.016, -0.007])
    rx = np.interp(
        h,
        [0.64, 0.765, 0.86, 1.0, 1.17, 1.25, 1.37],
        [0.109, 0.123, 0.131, 0.119, 0.14, 0.139, 0.108],
    )
    rz = np.interp(
        h,
        [0.64, 0.765, 0.86, 1.0, 1.17, 1.25, 1.37],
        [0.205, 0.204, 0.186, 0.166, 0.192, 0.204, 0.211],
    )
    if a.woman:
        cx += 0.012
        rz *= 0.89
        rx *= 0.97
    r = np.hypot((x - cx) / rx, z / rz)
    seam = (1 - sleeve) * fitted * ramp(0.675, 0.807, y) * ramp(1.364, 1.277, h)
    yy = np.maximum(0, (1 - r)) * ramp(0.41, 0.78, r) / np.maximum(0.15, r)
    q = p.copy()
    q[:, 0] += seam * (x - cx) * yy
    q[:, 2] += seam * z * yy
    # Geodesic smoothing releases tension at underarm and crotch junctions.
    m = adjacency(q, f)
    b = smooth_mesh(m, q, 55)
    q += (b - q) * (fitted * 0.86)[:, None]
    n = np.zeros_like(q)
    v = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]])
    for i in range(3):
        np.add.at(n, f[:, i], v)
    n = unit(smooth_mesh(m, unit(n), 7))
    q += n * (fitted * (0.01 + 0.003 * np.sin(y * 61 + 3 * np.cos(z * 40) + x * 15)))[:, None]
    # Remove submillimetre self-intersections at the sole, then relax the arch
    # against the ground. No sharp transition between heel and toe support.
    y = q[:, 1]
    y += ramp(0.069, 0.0, y) * (0.0048 if not a.woman else -0.002)
    y[:] = np.maximum(0.0003, y)
    # Close the fan of the fingers towards a natural, relaxed hand. Keep each
    # finger's actual width, ridge detail and nail bed by displacing the whole
    # phalanx sideways, not by scaling it.
    for sign in (-1, 1):
        p = q.copy()
        p[:, 2] *= sign
        ids = np.where((p[:, 2] > 0.28) & (p[:, 1] < 0.962))[0]
        u = (p[ids] - a.knuckle) @ a.hand
        x, y, z = u.T
        cup = ramp(0.001, -0.077, y)
        thumb = ramp(0.029, 0.049, x) * ramp(-0.015, -0.038, z)
        if a.woman:
            gather = np.interp(
                x,
                [-0.043, -0.034, -0.025, -0.008, -0.001, 0.018, 0.026, 0.043],
                [0.021, 0.021, 0.009, 0.009, -0.001, -0.001, -0.012, -0.012],
            )
        else:
            gather = np.interp(
                x,
                [-0.048, -0.033, -0.021, 0.001, 0.01, 0.031, 0.038, 0.061],
                [0.023, 0.023, 0.002, 0.002, -0.008, -0.008, -0.016, -0.016],
            )
        u[:, 0] += gather * cup * (1 - thumb) - 0.012 * thumb
        u[:, 2] += (x - 0.012) * 0.127 * cup + 0.006 * thumb
        q[ids] = (u @ a.hand.T + a.knuckle) * [1, 1, sign]
    return q


def skylight(p, n):
    """Bake hemispherical accessibility by stochastic orthographic splatting.

    Two-stamp depth test in actor space, weighted for nearby occluders.
    This is only a cavity measure. The Monument light rig handles cast shadows.
    """
    from scipy.ndimage import maximum_filter

    count = 94
    step = 0.0032
    acc = np.zeros((2, len(p)), "f")
    for j in range(count):
        y = 2 * (j + 0.5) / count - 1
        q = np.sqrt(1 - y * y)
        ang = j * 2.39996323
        look = np.array([np.cos(ang) * q, y, np.sin(ang) * q], "f")
        u = np.array([-np.sin(ang), 0, np.cos(ang)], "f")
        v = np.cross(look, u)
        ij = np.rint(p @ np.stack([u, v], 1) / step).astype(np.int32)
        ij -= ij.min(0)
        z = p @ look
        depth = np.full(ij.max(0) + 1, -3, "f")
        np.maximum.at(depth, (ij[:, 0], ij[:, 1]), z)
        depth = maximum_filter(depth, size=3)
        occ = depth[ij[:, 0], ij[:, 1]] - z
        f = np.maximum(0, n @ look)
        acc[0] += f
        acc[1] += f * np.clip((occ - 0.005) / 0.006, 0, 1) * np.exp(-occ * 5.0)
    return 1 - acc[1] / np.maximum(0.1, acc[0])


def prepare(name):
    import fast_simplification as fs
    from walker_form import Form, pack, skin

    a = Form(name == "female")
    model = np.load(CACHE / (name + ".npz"))
    p = dress(model["p"], model["f"], a)
    p, f = fs.simplify(p, model["f"], target_count=156000, agg=7.0)
    p = p.astype("f")
    m = adjacency(p, f)
    w = skin(p, a)
    # Resolve arm/torso separation on the actual topology before quantising.
    w = 0.28 * w + 0.72 * smooth_mesh(m, w, 4)
    n = np.zeros_like(p)
    v = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
    for i in range(3):
        np.add.at(n, f[:, i], v)
    n = unit(n)
    ao = smooth_mesh(m, skylight(p, n), 4)
    curvature = np.sum((smooth_mesh(m, p, 7) - p) * n, axis=1)
    ao *= np.exp(-210 * np.maximum(0.0, curvature))
    # Micron precision at facial landmarks, delta-coded index buffer.
    xyz = np.rint(p * 1000000).astype("<i4")
    np.savez_compressed(
        OUTPUT / (name + ".npz"),
        xyz=xyz,
        tri=np.diff(f.astype("<i4").ravel(), prepend=np.int32(0)),
        uv=pack(w).astype("<u4"),
        ao=np.rint(ao * 255).astype("u1"),
    )


def rebuild():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--blender", default="blender")
    args = p.parse_args()
    CACHE.mkdir(exist_ok=True, parents=True)
    OUTPUT.mkdir(exist_ok=True, parents=True)
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected Human Base Meshes archive")
    with zipfile.ZipFile(args.archive) as source:
        (CACHE / "actor.blend").write_bytes(source.read(SOURCE))
    subprocess.run(
        [
            args.blender,
            "-b",
            "--factory-startup",
            "--disable-autoexec",
            "--python-exit-code",
            "1",
            "--python",
            str(Path(__file__).resolve()),
            "--",
            "blender-only",
        ],
        check=True,
    )
    for name in ("male", "female"):
        prepare(name)


if __name__ == "__main__":
    if sys.argv[-1] == "blender-only":
        extract()
    else:
        rebuild()
