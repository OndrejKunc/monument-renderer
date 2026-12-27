"""One metre twenty by three metre sixty panels, split along a physical kerf.

The material remains in the initial wall's coordinates. The rigid-body cache
is evaluated at the shutter time for each sample of each camera.
"""

from pathlib import Path
import os, shutil, hashlib, subprocess
from dataclasses import dataclass
from scipy.spatial import Voronoi
from scipy.spatial.transform import Rotation
from shapely.geometry import Polygon, box
from abbey_detail import *

west_skin = mat("938e7d", 0.014, 0.879, 0.0, 0.0, 170)
aggregate = mat("989284", 0.029, 0.884, 0.0, 0.03, 171)
capping = mat("757269", 0.034, 0.813, 0.0, 0.096, 172)
rebar = mat("6c4033", 0.569, 0.592, 0.0, 0.334, 173)
strap = mat("242327", 0.418, 0.561, 0.0, 0.21, 173)

BACK = -0.107
FRONT = 0.107
TOP = 3.302
BASE = 0.001
LIP = 3.405
SAMPLE_ZERO = 46.814
SAMPLE_HZ = 120
SAMPLE_COUNT = 231


@dataclass
class Panel:
    points: np.ndarray
    pivot: np.ndarray
    hull: np.ndarray
    mass: float
    start: float
    impulse: np.ndarray
    spin: np.ndarray
    lip: bool = False


def failing(raw, rng, pipe=False):
    """The already split concrete is released in a short diagonal sequence.
    Only the first 25 ms are keyed; all falls and contacts are integrated.
    """
    if pipe:
        a, b = raw
        pivot = v([0.5 * (a + b), LIP, 0.0])
        hull = v(
            [
                [x, LIP + 0.182 * cos(t), 0.182 * sin(t)]
                for x in (a + 0.027, b - 0.027)
                for t in np.arange(10) * tau / 10
            ]
        )
        mass = 147.1 * (b - a)
    else:
        geo = Polygon(raw)
        x, y = geo.centroid.coords[0]
        pivot = v([x, y, 0.0])
        cloud = (v(raw) - pivot[:2]) * 0.934 + pivot[:2]
        cloud[:, 1] = np.minimum(cloud[:, 1], 3.18)
        hull = np.concatenate([np.c_[cloud, np.full(len(raw), z)] for z in (-0.097, 0.097)])
        mass = max(2.94, geo.area * 0.214 * 2349.0)
    x, y, _ = pivot
    sign = 1.0 if x >= 0.0 else -1.0
    dist = abs(x)
    stress = sqrt((0.73 * x) ** 2 + (y - 1.639) ** 2)
    launch = 47.067 + stress * 0.036 + dist * 0.014 + rng.uniform(-0.039, 0.021)
    if dist > 3.74 and y < 1.746 + 0.79 * (dist - 3.74):
        launch = 49.441  # standing jamb
    away = 1.0 if rng.random() < 0.444 else -1.0
    if y > 1.91:
        away = -1.0 if abs(x) < 1.36 else -sign
    if y < 0.679:
        away = 1.0
    speed = (0.38 + 1.93 * exp(-0.173 * dist)) * (0.594 + 0.469 * y / 3.3)
    vx = rng.uniform(-0.21, 0.23) + sign * 0.461 * (1.0 - sat(dist / 3.19))
    vy = rng.uniform(-0.247, 0.287) * min(1.0, y)
    vz = away * speed * rng.uniform(0.72, 1.39)
    spin = rng.uniform([-2.77, -2.14, -1.69], [2.67, 2.14, 1.69])
    spin[0] += 0.776 * away
    if y < 0.42:
        vy = 0.16
        spin *= 0.387
    if y > 2.317:
        vy -= 0.231
    if pipe:
        launch -= 0.039
        vx *= 0.446
        vz = (-1.0 if dist < 2.1 else -sign) * rng.uniform(1.09, 2.68)
        spin *= 0.79
        spin[2] = rng.uniform(-1.11, 1.311)
    return Panel(v(raw), pivot, hull, mass, float(launch), v([vx, vy, vz]), spin, pipe)


@lru_cache(None)
def panels():
    rng = np.random.default_rng(591)
    out = []
    for j in range(-4, 4):
        x = j * 1.2
        n = (18, 11, 8, 7)[int(abs(j + 0.5))]
        fence = box(x + 0.0013, BASE, x + 1.1987, TOP)
        pts = rng.uniform([x, 0.003], [x + 1.2, TOP], (n, 2))
        if abs(j + 0.5) < 1:
            pts = np.concatenate(
                [pts, rng.uniform([x + 0.309, 0.79], [x + 0.903, 2.64], size=(9, 2))]
            )
        vor = Voronoi(
            np.concatenate((pts, [[-16.0, -15.0], [-16.0, 19.0], [16.0, 19.0], [16.0, -15.0]]))
        )
        for k in range(len(pts)):
            path = vor.regions[vor.point_region[k]]
            shape = Polygon(vor.vertices[path]).intersection(fence)
            if shape.is_empty:
                continue
            p = np.array(shape.exterior.coords)[:-1]
            p = p[np.linalg.norm(p - np.roll(p, 1, axis=0), axis=1) > 0.00017]
            if len(p) < 3:
                continue
            area = (p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)).sum()
            if area < 0:
                p = p[::-1]
            out.append(failing(p, rng))
    # Different cap lengths leave distinct hollow profiles in the debris.
    lengths = (-4.8, -3.491, -1.77, -0.461, 0.416, 1.831, 3.719, 4.8)
    for a, b in zip(lengths, lengths[1:]):
        out.append(failing((a + 0.002, b - 0.002), rng, True))
    return out


def blender():
    path = os.environ.get("BLENDER_BIN") or shutil.which("blender")
    if path and Path(path).exists():
        return Path(path)
    base = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Blender Foundation"
    installed = sorted(base.glob("Blender */blender.exe"), reverse=True)
    if installed:
        return installed[0]
    mac = Path("/Applications/Blender.app/Contents/MacOS/Blender")
    if mac.is_file():
        return mac
    raise FileNotFoundError("Install Blender or set BLENDER_BIN once to bake the Berlin wall.")


@lru_cache(None)
def simulated():
    pieces = panels()
    program = Path(__file__).with_name("abbey_bullet.py")
    data = dict(
        centres=v([p.pivot for p in pieces]),
        points=v(np.vstack([p.hull for p in pieces])),
        counts=np.asarray([len(p.hull) for p in pieces]),
        starts=v([p.start for p in pieces]),
        masses=v([p.mass for p in pieces]),
        impulse=v([p.impulse for p in pieces]),
        spin=v([p.spin for p in pieces]),
        fps=SAMPLE_HZ,
        zero=SAMPLE_ZERO,
        length=SAMPLE_COUNT,
    )
    # Ignore checkout line endings when identifying the committed bake.
    key = hashlib.sha256(program.read_text(encoding="utf-8-sig").encode("utf-8"))
    for k in data:
        key.update(np.asarray(data[k]).tobytes())
    name = "abbey-1989-" + key.hexdigest()[:16]
    packed = ASSETS / ("grenz-1989-" + key.hexdigest()[:16] + ".npz")
    cache = packed if packed.is_file() else CACHE / (name + ".npz")
    if not cache.is_file():
        CACHE.mkdir(parents=True, exist_ok=True)
        args = CACHE / f"{name}-input-{os.getpid()}.npz"
        dst = CACHE / f"{name}-motion-{os.getpid()}.npz"
        np.savez(args, **data)
        subprocess.run(
            [
                str(blender()),
                "-b",
                "--factory-startup",
                "--disable-autoexec",
                "--python-exit-code",
                "1",
                "--python",
                str(program),
                "--",
                str(args),
                str(dst),
            ],
            check=True,
        )
        if not cache.is_file():
            dst.replace(cache)
    with np.load(cache) as baked:
        poses = baked["poses"]
    assert np.isfinite(poses).all() and poses.shape == (SAMPLE_COUNT, len(pieces), 7)
    # Quaternions differing only by sign represent the same rotation.
    # Choose the sign giving the shorter path between two shutter samples.
    changes = np.sum(poses[1:, :, 3:] * poses[:-1, :, 3:], axis=-1) < 0.0
    poses[1:, :, 3:] *= np.where(np.cumsum(changes, axis=0) % 2 == 1, -1.0, 1.0)[:, :, None]
    return v(poses), data["centres"]


def transforms(t):
    poses, origins = simulated()
    u = min(SAMPLE_COUNT - 1.00001, max(0.0, (t - SAMPLE_ZERO) * SAMPLE_HZ))
    a = int(u)
    state = mix(poses[a], poses[a + 1], u - a)
    rot = Rotation.from_quat(state[:, 3:]).as_matrix().astype("f")
    tr = state[:, :3] - np.einsum("ijk,ik->ij", rot, origins)
    ms = np.repeat(I[None], len(rot), axis=0)
    ms[:, :3, :3] = rot
    ms[:, :3, 3] = tr
    return ms


def animate_wall(s):
    # Bake once per geometry revision and share the path across shutter samples.
    simulated()
    rows = ids = None

    def pose(c, instances, base):
        nonlocal rows, ids
        if rows is None:
            rows = np.flatnonzero(base[:, 7, 0] == 174.0)
            ids = base[rows, 7, 1].astype("i")
        if c.t < 46.885:
            instances[rows, :4] = base[rows, :4]
        else:
            ms = transforms(c.t)
            instances[rows, :4] = base[rows, :4] @ ms[ids].transpose(0, 2, 1)

    s.events.append(pose)


def jagged(a, b):
    # Both pieces sharing a line receive the exact same irregular fracture.
    # No cracks are visible through the still assembled slab.
    a, b = np.round([a, b], 5)
    rev = tuple(a) > tuple(b)
    if rev:
        a, b = b, a
    vec = b - a
    length = float(np.linalg.norm(vec))
    n = max(1, int(round(length / 0.043)))
    t = np.linspace(0.0, 1.0, n + 1)
    xy = a[None] + t[:, None] * vec
    if n > 1 and abs(vec[0]) > 1e-5 and abs(vec[1]) > 1e-5:
        seed = abs(round(float(a[0]) * 12337 + float(a[1]) * 27124 + float(b[0]) * 9277))
        rng = np.random.default_rng(seed)
        waves = np.interp(
            t, np.linspace(0.0, 1.0, max(3, n // 4)), rng.standard_normal(max(3, n // 4))
        )
        rough = (0.68 * waves + 0.42 * rng.standard_normal(n + 1)) * np.sin(pi * t) ** 0.517
        xy += np.outer(rough, [-vec[1], vec[0]]) * min(0.047, 0.021 / length)
    return xy[::-1][:-1] if rev else xy[:-1]


def cast_mesh(piece, idx):
    # Outside skin, uneven shear layer, coarse aggregate and inner skin.
    import mapbox_earcut

    rng = np.random.default_rng(907 + idx)
    points = piece.points
    polygon = np.vstack([jagged(a, b) for a, b in zip(points, np.roll(points, -1, axis=0))])
    if not Polygon(polygon).is_valid:
        polygon = points
    count = len(polygon)
    seam = np.c_[polygon, np.full(count, FRONT)]
    delta = piece.pivot[:2] - polygon
    chip = unit(delta) * rng.uniform(0.0041, 0.0214, (count, 1))
    faces = mapbox_earcut.triangulate_float32(
        v(polygon), np.array([count], dtype="uint32")
    ).reshape(-1, 3)
    pitch = Shape(seam, faces, np.tile([0.0, 0.0, 1.0], (count, 1)), chip)
    verts = []
    shift = []
    for z, falloff, rough, a in [
        (FRONT, 0.0, 0.0, 1.0),
        (0.086, 0.048, 0.009, 0.61),
        (0.038, 0.041, 0.018, 0.23),
        (-0.03, 0.024, 0.021, 0.0),
        (-0.097, 0.05, 0.011, 0.0),
        (BACK, 0.047, 0.0, 0.0),
    ]:
        dx = delta * falloff + rng.normal(size=delta.shape) * rough
        verts.append(np.c_[polygon + dx, z + rng.normal(size=count) * rough * 0.426])
        shift.append(chip * a)
    p = v(verts)
    f = gridcols(count, len(p), True)[:, ::-1]
    wall = Shape(p, f, uv=v(shift))
    reverse = Shape(
        p[-1], faces[:, ::-1], np.tile([0.0, 0.0, -1.0], (count, 1)), np.zeros_like(chip)
    )
    # Chipped pebbles remain attached to the fractured surfaces.
    edges = np.linalg.norm(np.diff(np.r_[points, points[:1]], axis=0), axis=1)
    bits = [wall, reverse]
    for j in range(int(np.sum(edges) * 5.81)):
        k = rng.integers(count)
        pos = p[rng.integers(1, 5), k]
        dim = rng.uniform(0.005, 0.023, 3)
        pebble = ball(5, 3).place(T(pos) @ Y(j * 0.927) @ S(dim))
        pebble.data[:, 6:8] = 0.0
        bits.append(pebble)
    return pitch, join(*bits)


def cap_mesh(piece, idx):
    # Hollow concrete tube with a rough broken lip, not a series of plugs.
    rng = np.random.default_rng(6774 + idx)
    n = 48
    a = np.arange(n) * tau / n
    x0, x1 = piece.points
    x0 = x0 + 0.017 * rng.standard_normal(n)
    x1 = x1 + 0.018 * rng.standard_normal(n)
    rings = []
    for x, r in [
        (x0, 0.124),
        (x0 - 0.008, 0.151),
        (x0, 0.185),
        (x0 + 0.006, 0.197),
        (x0 + 0.047, 0.197),
        (x1 - 0.044, 0.197),
        (x1 - 0.007, 0.193),
        (x1, 0.174),
        (x1 + 0.005, 0.128),
        (x1 - 0.006, 0.119),
        (x0 + 0.008, 0.119),
        (x0, 0.124),
    ]:
        rr = r + 0.0018 * rng.standard_normal(n)
        rings.append(np.c_[x, LIP + rr * np.cos(a), rr * np.sin(a)])
    p = v(rings)
    return Shape(p, gridcols(n, len(rings), True))


def rods_exposed(s):
    # Rebar returns into the standing jamb, well behind the painted face.
    rng = np.random.default_rng(1037)
    for sign in (-1, 1):
        for j in range(7):
            y = 0.387 + 0.391 * j + rng.uniform(-0.041, 0.039)
            stretch = rng.uniform(0.48, 1.68)
            a = np.linspace(0.0, 1.0, 16)
            x = sign * (4.986 - stretch * a)
            rise = (0.031 * sin(j * 1.713) + 0.096) * a**2 - 0.126 * a**6
            pipe = np.c_[x, y + rise + 0.011 * np.sin(a * 7.0), 0.041 + 0.031 * np.sin(3.0 * a + j)]
            s.add(ribbon(pipe, rng.uniform(0.008, 0.015), 6), I, rebar)
        for i in range(3):
            y = np.linspace(0.081, 1.547 - 0.237 * i, 18)
            x = sign * (4.436 - 0.237 * i - 0.083 * y * y)
            s.add(ribbon(np.c_[x, y, 0.046 * np.cos(y * 2.0 + i)], 0.011, 6), I, rebar)


def borderwall(s):
    # The unbroken runs have visible butt joints and particle-weathered caps.
    # Bake panel coordinates into the vertices so paint spans several panels.
    for sign in (-1, 1):
        blocks = []
        for j in range(4, 117):
            x = (j + 0.5) * 1.2 * sign
            blocks.append(cube(0.003, 1).place(T(x, TOP * 0.5, 0.0) @ S(1.197, TOP, FRONT - BACK)))
        s.add(join(*blocks), I, west_skin)
        q = v([T((6.607 + i * 3.601) * sign, LIP, 0.0) @ Z(pi * 0.5) for i in range(38)])
        s.add(wheel(0.624, 26), q @ S(0.197, 3.588, 0.197), capping)
        s.add(wheel(0.924, 23), q @ T(y=1.727) @ S(0.202, 0.091, 0.202), capping)
        dress(s, I, (73.67 * sign, 0.081, -0.481), (137.71, 0.161, 1.139), capping)
    rods_exposed(s)
    for i, part in enumerate(panels()):
        info = (174.0, float(i), part.start, float(part.lip))
        if part.lip:
            s.add(cap_mesh(part, i), I, capping, extra=info)
        else:
            outside, inside = cast_mesh(part, i)
            s.add(outside, I, west_skin, extra=info)
            s.add(inside, I, aggregate, extra=info)
    animate_wall(s)


def spalls(s):
    """Smaller flakes leave the same edges as the macro fractures.

    Their spin and damped first bounce are evaluated at shutter time. The
    larger bodies and broken tube surfaces remain in the full simulation.
    """
    rng = np.random.default_rng(7741)
    batches = [[] for _ in range(6)]
    for piece in panels():
        if piece.lip or piece.start > 48.0:
            continue
        starts = piece.points
        for a, b in zip(starts, np.roll(starts, 1, axis=0)):
            length = np.linalg.norm(a - b)
            n = int(length * rng.uniform(6.0, 13.0))
            for j in range(n):
                x, y = mix(a, b, (j + rng.random()) / n)
                large = rng.random() > 0.736
                r = rng.uniform(0.012, 0.036) if large else rng.uniform(0.0028, 0.011)
                vx = rng.normal() * 0.963 + np.sign(x) * 0.217
                vy = rng.normal() * 0.832 + 0.297
                vz = (0.173 + rng.random() * 2.047) * (1.0 if rng.random() > 0.39 else -1.0)
                when = piece.start + rng.uniform(-0.067, 0.141)
                if not large and rng.random() < 0.297:
                    when = (
                        46.837 + 0.099 * hypot(x * 0.77, (y - 1.467) * 0.83) + rng.normal() * 0.026
                    )
                    vz = abs(vz) * 0.739
                if x * x + (y - 2.0) ** 2 < 1.719 and vz > 1.17:
                    vz *= 0.483
                batches[rng.integers(len(batches))].append(
                    [x, y, 0.039 * np.sign(vz), r, vx, vy, vz, when]
                )
    for i, batch in enumerate(batches):
        xyz = v(batch)
        mesh = ball(5 + (i % 2), 3).place(S(1.33, 0.81, 0.533))
        mesh.data[:, :3] += rng.normal(size=mesh.data[:, :3].shape) * 0.164
        mesh.data[:, 3:6] = normals(mesh.data[:, :3], mesh.indices)
        paint = mat("8d8877", 0.041, 0.793, 0.0, 0.07, 171, 2.0, i * 0.993)
        s.add(mesh, series(xyz[:, :3], xyz[:, 3]), paint, extra=xyz[:, 4:])
    # Cold backlit limestone dust. Sparse enough to leave the skyline clean.
    motes = spray(
        s,
        1340,
        at=47.227,
        pos=(0.0, 1.614, -0.31),
        spread=(3.91, 1.437, 0.431),
        vel=(0.176, 0.237, -0.113),
        variation=(0.84, 0.696, 0.871),
        g=(0.0, -2.61, 0.0),
        color=(1.433, 0.912, 0.571),
        r=0.0041,
        life=1.28,
        mode=1,
        span=0.413,
        seed=392,
    )
    motes[:, 11] = np.minimum(motes[:, 11], 0.014)
