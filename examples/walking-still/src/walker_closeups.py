"""Performance keys for the closest views of the travellers.

Apply once to the freshly constructed scene, before Projector.use. The
close-up shader variant reads the extra head keys in the existing mesh
attributes. Shared geometry and original shader files are never mutated.
"""

import numpy as np

from monument.geometry import Shape, cube, join, normals
from monument.space import unit
from walker_form import HEAD, ramp


def _clone(mesh):
    out = Shape.__new__(Shape)
    out.indices = mesh.indices
    out.data = mesh.data.copy()
    return out


def _separate(mesh, x, y, z):
    """The two independent lip rolls meet within a fraction of a millimetre.
    Find their connectivity, including the hidden wet side of each roll.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    here = (x > 120.0) & (abs(z) < 21.15) & (abs(y) < 20.0)
    f = mesh.indices
    f = f[here[f].all(1)]
    a, b = f.ravel(), f[:, [1, 2, 0]].ravel()
    graph = coo_matrix((np.ones(len(a), "i1"), (a, b)), shape=(len(x), len(x)))
    _, label = connected_components(graph, directed=False)
    top = label[np.argmin((x - 155.0) ** 2 + (y - 5.8) ** 2 + z * z)]
    bottom = label[np.argmin((x - 155.0) ** 2 + (y + 5.8) ** 2 + z * z)]
    if top == bottom:
        raise ValueError("Check mouth topology")
    return np.where(label == top, 1.0, np.where(label == bottom, 0.0, ramp(-2.0, 3.0, y)))


def _key(mesh, woman, *, whiskers=False):
    """Mark each lip roll at rest. The two markers share the head matrix.
    A slight breath is shared in the final shot and only the spoken line
    at the shore introduces relative motion between upper and lower lips.
    """
    out = _clone(mesh)
    x, y, z = (mesh.data[:, :3] * 1000.0).T
    h = y - (1462.8 if woman else 1501.0)
    code = mesh.data[:, 6].astype(np.uint32)
    use = ((code >> 19) == HEAD) & ((code & 127) == 0) & (((code >> 14) & 31) != 29)
    use &= (x > 61.0) & (abs(z) < 69.0) & (h > -62.0) & (h < 28.0)
    lip = _separate(mesh, x, h, z) if not whiskers and not woman else ramp(-2.0, 3.0, h)
    second = np.where(lip[use] < 0.5, 27, 28) if not woman else 28
    out.data[use, 6] = (HEAD << 19) | (second << 14) | (127 << 7)
    out.data[use, 7] = 0.0
    return out


def _teeth():
    """The visible edges of the top incisors follow an asymmetric arch.
    Each crown has a distinct curve, bevel and softer edge translucency.
    """
    crowns = []
    for sign in (-1, 1):
        for k, (centre, width, sill) in enumerate(
            ((4.18, 8.71, 1.92), (11.81, 7.32, 2.54), (18.23, 7.19, 1.86), (24.17, 6.39, 2.18))
        ):
            base = cube(0.24, 6)
            u, v, w = base.data[:, :3].T
            z = sign * (centre + w * width)
            y = (
                1466.0
                + (v + 0.5) * 10.7
                + sill
                + 0.103 * sign
                - 0.17 * w
                + 0.126 * k
                + 1.62 * w * w
            )
            x = 141.31 + u * 4.15 - 0.0195 * z * z - 0.108 * (y - 1472.0) - 1.14 * w * w
            position = np.stack((x, y, z), 1) * 0.001
            uv = np.stack((np.full_like(v, (HEAD << 19) | (31 << 14) | (127 << 7)), v + 0.5), 1)
            ao = (
                (0.92 - 0.138 * k)
                * (0.89 + 0.11 * ramp(0.496, 0.394, abs(w)))
                * (0.92 + 0.08 * ramp(-0.38, 0.21, u))
            )
            crowns.append(
                Shape(
                    position, base.indices if sign > 0 else base.indices[:, ::-1], uv=uv, ambient=ao
                )
            )
    return join(*crowns)


def _palate(woman):
    # Recessed palate. It occludes the backlit skin on the far wall of the
    # almost closed mouth without ever reaching the outside of either lip.
    shell = cube(0.025, 3)
    u, v, w = shell.data[:, :3].T
    z = w * 45.4
    x = (130.0 if woman else 142.0) + 1.68 * u - 0.0222 * z * z
    y = (1462.8 if woman else 1501.7) + v * 29.0
    wall = np.stack((x, y, z), 1) * 0.001
    uv = np.broadcast_to([(HEAD << 19) | (31 << 14) | (127 << 7), 19.0], (len(x), 2))
    return Shape(wall, shell.indices, uv=uv, ambient=0.031)


def _lower_lid(mesh, woman):
    """A narrow fluid meniscus and a few irregular lower lashes. Follow the
    edge of the eyelid over the cornea using the upper lashes' existing keys.
    """
    from scipy.interpolate import PchipInterpolator
    from walker_form import Form
    from walker_mesh import strands
    from walker_portrait import orbital

    sign = np.sign(mesh.data[0, 2])
    center = Form(woman).eye * [1.0, 1.0, sign]
    rng = np.random.default_rng(9521 + int(sign))
    zone, top, bottom, cut = orbital(woman)
    position = PchipInterpolator(zone, np.stack([bottom, cut], 1))
    upper = PchipInterpolator(zone, top)
    lid, flank = orbital(woman, depth=True)
    surface = PchipInterpolator(zone, flank)
    ridge = PchipInterpolator(zone, lid)

    def geometry(x, y, z, r, ao):
        path = center + np.stack((x, y, z), 2) * [0.001, 0.001, sign * 0.001]
        shape = strands(path, r, 5, ao=ao)
        base, closed = np.moveaxis(position(z), 2, 0)
        arc = 13.41 - 0.032 * z * z - 0.151 * z - 0.026 * (closed + 1.6) ** 2
        push = (arc - surface(z) + 0.39) * 0.756 * ramp(4.1, 10.4, x)
        lift = (closed - base + 0.427) * ramp(2.4, 6.1, x)
        if ao > 4.5:
            push = (arc - ridge(z) + 0.21) * 0.71 * ramp(4.1, 10.4, x)
            lift = closed - y - 0.28
        # At closure the wet surfaces disappear between the two dry rolls.
        if ao > 1.5:
            push -= 2.67
        a = np.clip(np.rint(32 + 8 * push), 0, 63).astype("i")
        b = np.clip(np.rint(64 + 128 * lift / 22), 0, 127).astype("i")
        shape.data[:, 6] = (HEAD << 19) | (29 << 14) | (127 << 7)
        shape.data[:, 7] = np.repeat((a << 18) | (b << 11), 5)
        return shape

    s = np.linspace(0.0, 1.0, 81)[None, :]
    z = -12.98 + 26.62 * s
    x = surface(z) + (0.191 if woman else 0.31)
    y = position(z)[:, :, 0]
    shaped = np.maximum(0.0, np.sin(np.pi * s)) ** 0.61
    # A thin rounded band joins the sclera to the skin of the lower lid.
    # Its inner edge turns back towards the cornea. Its outer edge enters
    # the tarsus behind the lower lashes. Store arc-length in ambient so
    # the material can grade from clear fluid into opaque tissue.
    tarsal = np.array([-0.91, -0.57, -0.27, 0.016, 0.287, 0.582, 0.731, 0.679, 0.41, -0.29])
    section = np.array([-0.19, -0.044, 0.013, 0.047, 0.061, -0.113, -0.381, -0.72, -1.23, -1.97])
    width = 0.317 + 0.683 * shaped
    lip_x = x + width * tarsal[:, None] - (0.109 if woman else 0.611) * shaped
    lip_y = y + width * section[:, None] * (0.947 if woman else 0.817)
    lip_z = np.broadcast_to(z, lip_x.shape)
    lip = center + np.stack((lip_x, lip_y, lip_z), 2) * [0.001, 0.001, sign * 0.001]
    along = np.arange(lip_x.size).reshape(lip_x.shape)
    row0 = along[:-1, :-1].ravel()
    row1 = along[1:, :-1].ravel()
    triangles = np.vstack(
        (np.stack((row0, row1, row1 + 1), 1), np.stack((row1 + 1, row0 + 1, row0), 1))
    )
    if sign > 0:
        triangles = triangles[:, ::-1]
    arch = 13.41 - 0.032 * lip_z**2 - 0.151 * lip_z - 0.026 * (position(lip_z)[:, :, 1] + 1.6) ** 2
    push = (arch - surface(lip_z) + 0.23) * 0.724 * ramp(4.1, 10.4, lip_x) - 2.84
    lift = (position(z)[:, :, 1] - y + 0.427) * ramp(2.4, 6.1, lip_x)
    a = np.clip(np.rint(32 + 8 * push), 0, 63).astype("i")
    b = np.clip(np.rint(64 + 128 * lift / 22), 0, 127).astype("i")
    uv = np.stack(
        (np.full_like(a, (HEAD << 19) | (29 << 14) | (127 << 7)), (a << 18) | (b << 11)), -1
    )
    tone = 6.0 + np.repeat(np.linspace(0.0, 1.0, len(section)), s.shape[1])
    roll = Shape(lip.reshape(-1, 3), triangles, uv=uv.reshape(-1, 2), ambient=tone)
    width = 0.000217 * (0.109 + 0.91 * shaped)
    shadow = geometry(ridge(z) + 0.083, upper(z) + 0.21, z, width, 5.0)

    # Keep both canthi on the skin mesh. Defining the caruncle on the
    # actual fold lets it enter the aperture and seal with the blink.
    n = 42 if woman else 27
    root = np.linspace(-9.44, 11.13, n)[:, None] + rng.uniform(-0.251, 0.239, (n, 1))
    t = np.linspace(0.0, 1.0, 7)[None, :]
    drop = rng.uniform(1.68, 3.97, (n, 1)) * (1.0 if woman else 0.834)
    lean = rng.uniform(-0.123, 0.386, (n, 1))
    x = surface(root) + (0.234 if woman else 0.137) + drop * t * (1.01 - 0.121 * t)
    y = position(root)[:, :, 0] - 0.397 - drop * t * (0.811 + 0.187 * t)
    z = root + drop * t * (0.051 * root + lean)
    width = rng.uniform(0.000061, 0.000109, (n, 1)) * (1.004 - t) ** 0.81
    return join(mesh, roll, shadow, geometry(x, y, z, width, 0.63))


def _brows(mesh, woman):
    """Step down the shaft width gently from follicle towards the tip."""
    out = _clone(mesh)
    p = out.data.reshape(-1, 7, 4, 9)[:, :, :, :3]
    centre = p.mean(2, keepdims=True)
    u = np.linspace(0.0, 1.0, 7)[None, :, None]
    z = abs(centre[..., 2])
    start = ramp(0.009, 0.021, z)
    end = ramp(0.064, 0.046, z)
    weight = (0.631 + 0.369 * start) * (0.703 + 0.297 * end) * (0.773 + 0.227 * u)
    p[:] = centre + (p - centre) * weight[..., None]
    return out


def _upper(mesh, meadow=False):
    """Individual upper lashes. A few come together near their tips, while
    the embedded lid key keeps every follicle on its original eyelid."""
    out = _clone(mesh)
    p = out.data.reshape(-1, 7, 4, 9)[..., :3]
    c = p.mean(2, keepdims=True)
    s = np.linspace(0.0, 1.0, 7)[None, :, None]
    rng = np.random.default_rng(358 + int(p[0, 0, 0, 2] > 0))
    n = len(p)
    spread = (0.592, 1.116) if meadow else (0.327, 0.682)
    width = rng.uniform(*spread, (n, 1, 1))
    p[:] = c + (p - c) * width[..., None]
    offset = np.sin(c[:, 0:1, :, 2] * 3197.0)
    p[..., 2] += (0.000391 * offset + rng.normal(0.0, 0.000219, (n, 1, 1))) * s**1.5
    p[..., 1] += rng.normal(-0.000074, 0.000214, (n, 1, 1)) * s
    return out


def _front():
    """Short, swept hairs emerge from the actual forehead. Pick triangles
    by surface area, with little islands of density along the leading edge.
    """
    from walker_groom import filaments, guides, hairline
    from walker_portrait import traveller

    skin = traveller()
    p = skin.data[:, :3]
    tri = p[skin.indices]
    mid = tri.mean(1)
    x, y, z = mid.T
    region = (x > 0.081) & (y > 1.591) & (y < 1.662) & (abs(z) < 0.069)
    tri = tri[region]
    x, y, z = mid[region].T
    edge = hairline(mid[region])
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    pulse = (
        0.9
        + 0.29 * np.sin(907 * z + 631 * x)
        + 0.21 * np.cos(2041 * z - 451 * x)
        + 0.23 * np.sin(522 * x)
    )
    pdf = area * pulse * np.exp(-(((edge - 0.0011) / 0.00471) ** 2))
    rng = np.random.default_rng(744)
    n = 1987
    picks = tri[rng.choice(len(pdf), n, p=pdf / pdf.sum())]
    weights = rng.exponential(size=(n, 3))
    roots = (picks * (weights / weights.sum(1, keepdims=True))[:, :, None]).sum(1)
    s = np.linspace(0.0, 1.0, 12)[None, :]
    u = rng.uniform(0.137, 0.382, (n, 1)) * s
    path = guides(roots, rng, u, 0)
    # Fine tips follow the front sweep in small groups. Stagger the
    # sub-cutaneous ends so a low camera never sees a straight row of roots.
    flow = np.sin(241.0 * roots[:, 2:3] + 72.0 * roots[:, 0:1])
    path[:, :, 2] += (0.006 * flow + rng.normal(0.0088, 0.0042, (n, 1))) * s**0.886
    path[:, :, 1] += 0.0021 * s * np.sin(6.7 * s + flow * 7.3)
    path[:, :, 0] -= 0.0031 * ramp(0.043, 0.072, abs(path[:, :, 2]))
    path[:, :, 0] -= rng.uniform(0.0, 0.0013, (n, 1)) * np.exp(-5.3 * s)
    width = (
        rng.uniform(0.000041, 0.000108, (n, 1))
        * (0.54 + 0.53 * np.sin(np.pi * s))
        * (1.01 - s) ** 0.31
    )
    light = rng.uniform(0.63, 0.994, (n, 1)) * (0.63 + 0.37 * s)
    return filaments(path, width, 3, 0.84, light)


def _feather(mesh, group):
    from walker_groom import hairline

    dims = {2: (1014, 16, 5), 3: (991, 16, 4), 4: (1182, 13, 3), 5: (523, 13, 3)}
    if group not in dims or np.prod(dims[group]) != len(mesh.data):
        return mesh
    out = _clone(mesh)
    p = out.data.reshape(*dims[group], 9)[..., :3]
    c = p.mean(2, keepdims=True)
    mask = ramp(0.084, 0.115, c[..., 0]) * ramp(1.589, 1.614, c[..., 1])
    edge = hairline(c.reshape(-1, 3)).reshape(mask.shape)
    weight = mask * (1.0 - ramp(-0.004, 0.012, edge))
    p[:] = c + (p - c) * (1.0 - 0.79 * weight[..., None])
    p[..., 0] -= 0.00138 * weight
    if group == 3:
        return join(out, _front())
    return out


def _nape():
    """Only the rear skull, sampled along its meridians. The ear is excluded
    from this fit. Independent short locks leave the hairline at different
    heights, combed downwards from the occiput and behind the ears.
    """
    from scipy.interpolate import PchipInterpolator
    from walker_groom import filaments

    rng = np.random.default_rng(952)
    n = 2536
    s = np.linspace(0.0, 1.0, 13)[None, :]
    latitudes = np.arange(1490.0, 1650.0, 10.0)
    # Radii in mm on three measured sections of the lead's sculpt.
    profile = PchipInterpolator(
        latitudes,
        np.array(
            [
                [58, 59, 61, 64, 69, 73, 78, 81, 86, 88, 91, 91, 90, 88, 84, 79],
                [58, 59, 60, 63, 67, 72, 75, 78, 81, 84, 84, 85, 84, 82, 78, 76],
                [60, 61, 62, 64, 67, 70, 72, 74, 75, 77, 78, 79, 79, 78, 76, 73],
            ]
        ),
        axis=1,
    )
    angle = rng.uniform(-1.51, 1.51, (n, 1))
    edge = 1519.0 + 59.0 * (abs(angle) / 1.53) ** 3.48 + 1.86 * np.sin(angle * 15.0)
    edge += rng.normal(0.0, 2.46, (n, 1))
    tip = edge + (1602.0 - edge) * rng.uniform(0.0, 0.97, (n, 1)) ** 1.45
    y = tip + (1.0 - s) * rng.uniform(23.0, 49.0, (n, 1))
    angle = (
        angle
        + (1.0 - s) * rng.normal(0.071, 0.077, (n, 1))
        + 0.019 * np.sin(4.0 * s + 13.0 * angle)
    )
    a = abs(angle)
    rr, ss, tt = profile(y)
    r = rr + (ss - rr) * ramp(0.0, 0.778, a) + (tt - ss) * ramp(0.698, 1.325, a)
    rise = 3.46 + 4.93 * ramp(1511.0, 1597.0, y)
    r += rise * ramp(0.0, 0.43, s) * rng.uniform(0.67, 1.24, (n, 1)) * (1.0 - 0.269 * s)
    r += 1.18 * np.sin(3.21 * s + 14.0 * angle) - 4.31 * s**3 * ramp(1567.0, 1518.0, y)
    path = np.stack((35.0 - r * np.cos(angle), y, r * np.sin(angle)), 2) * 0.001
    radius = rng.uniform(0.000171, 0.000753, (n, 1)) * (1.008 - s**2) ** 0.668
    ao = rng.uniform(0.679, 1.023, (n, 1)) * (0.78 + 0.22 * s)
    return filaments(path, radius, 3, 0.83, ao)


def _trim(mesh, group):
    if group == 1.5:
        # This underlayer is already fitted directly to the new scalp.
        return mesh
    out = _clone(mesh)
    x, y, z = out.data[:, :3].T
    fade = ramp(1.61, 1.551, y) * ramp(0.029, -0.001, x)
    x += 0.012 * fade
    z *= 1.0 - 0.116 * fade
    if group == 3:
        return join(out, _nape())
    return out


def _perform(items, dialogue, meadow=False):
    for mesh, transform, material, group, extra in items:
        # Crowd batches may contain exactly twelve complete materials.
        if extra is not None and len(material) == 12 and np.isscalar(material[7]):
            tag, kind, option, who = material[7:11]
            woman = who == -91.0
            if tag == 100.0:
                face = _key(mesh, woman)
                wall = _palate(woman)
                if dialogue and not woman:
                    teeth = _teeth()
                    teeth.data[:, :3] += [0.0063, 0.0341, 0.0]
                    mesh = join(face, wall, teeth)
                else:
                    mesh = join(face, wall)
            if tag == 156.0:
                # The metal is cut from a full-body scan. Faces above the
                # collar are never visible in alloy_surface. Exclude these
                # from the light pass too, or they cast stripes on his skin.
                mesh = _clone(mesh)
                y = mesh.data[mesh.indices, 1]
                mesh.indices = mesh.indices[(y.min(1) <= 1.31) & (y.max(1) > 0.161)]
            if tag == 122.0:
                if meadow:
                    mesh = _upper(mesh, meadow=True)
                mesh = _lower_lid(mesh, woman)
            if tag == 103.0:
                if kind == 0 and option == 1:
                    mesh = _brows(mesh, woman)
                    tint = (0.173, 0.119, 0.087) if woman else (0.108, 0.071, 0.047)
                    material = (*tint, *material[3:])
                elif kind == 0 and not woman:
                    mesh = _key(mesh, False, whiskers=True)
                elif 1 <= kind < 6 and not woman:
                    if meadow:
                        mesh = _feather(mesh, kind)
                    mesh = _trim(mesh, kind)
        yield mesh, transform, material, group, extra


def prepare(name, scene):
    """Produce the two performances in-place, preserving the draw order.
    Use with the matching close-up variant of both walker shader modules.
    """
    scene.items = list(_perform(scene.items, name == "strand", name == "meadow"))
    return scene


def specialize(text, closeup):
    """Compile exactly one version of the face rig.

    A deliberate subset of preprocessor directives. Never send dead mesh,
    iris and mouth code to the GPU when there is no close-up. There are
    no nested branches. An unmatched directive is a build error.
    """
    if "// @" not in text:
        return text
    state = None
    result = []
    for line in text.splitlines(keepends=True):
        keyword = line.strip()
        if keyword == "// @closeup" and state is None:
            state = True
        elif keyword == "// @solo" and state is True:
            state = False
        elif keyword == "// @end" and state is not None:
            state = None
        elif keyword in {"// @closeup", "// @solo", "// @end"}:
            raise ValueError(f"Misplaced shader directive {keyword}")
        elif state is None or state == closeup:
            result.append(line)
    if state is not None:
        raise ValueError("Unterminated closeup shader")
    return "".join(result)
