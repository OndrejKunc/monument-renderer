"""Walking Still • wet guard hairs, shoulder hides and the ice mantle."""

from math import pi, tau

import numpy as np

from monument.geometry import Shape, gridcols, ribbon, join, drum, ball
from monument.space import I, T, S, X, Y, Z, unit, v
from walker_face import face, fur
from walker_cloth import dressed, waist, loop, leg_wrap, skirt
from walker_weave import gown, tunic, band, sash
from walker_props import staff, firebrand
from walker_boots import boots
from walker_mesh import rings, strands
from walker_gear import Fittings
from walker_form import ARM, FOREARM, SHIN, THIGH, CHEST, PELVIS, HEAD, OTHER, body_z, side, ramp


def rough_edge(actor, p, shade, swing):
    """Twisted fringe where the coarse edge of the hide is left open."""
    rng = np.random.default_rng(591)
    count = 537
    t = np.linspace(0.0, 1.0, 7)[None, :]
    rows = rng.integers(p.shape[0] - 5, p.shape[0], count)
    cols = rng.integers(p.shape[1], size=count)
    roots = p[rows, cols]
    out = unit(roots * v([1.0, 0.0, 1.0]))
    length = rng.uniform(0.023, 0.077, (count, 1))
    path = roots[:, None] + out[:, None] * (0.013 * t)[:, :, None]
    path[:, :, 1] -= length * t
    path[:, :, 2] += 0.0031 * np.sin(np.arange(count)[:, None] + 4.6 * t)
    path[:, :, 0] -= 0.024 * t * t
    radius = rng.uniform(0.0013, 0.0033, (count, 1)) * (1.013 - t) ** 0.593
    leg_wrap(actor, strands(path, radius, 3), actor.material(104, shade, rough=0.713), swing)


def neckline(body):
    """Fit the hide to the actual curve of his clavicles and shoulders.

    In a polar chart centred below the neck, both sides of the raised
    collar and the front dip are single-valued. Add a few millimetres
    of leather, then return the lip against the surface of his neck.
    """
    from scipy.interpolate import LinearNDInterpolator
    from scipy.ndimage import gaussian_filter

    centre = np.array([0.0, 1.218, 0.0])
    q = body.data[:, :3] - centre
    x, y, z = q.T
    mask = (y > 0.025) & (y < 0.223) & (abs(z) < 0.231)
    theta = np.arctan2(z, x)[mask]
    phi = np.arctan2(y, np.hypot(x, z))[mask]
    radius = np.linalg.norm(q[mask], axis=-1)
    full = theta[:, None] + np.array([-tau, 0.0, tau])
    chart = LinearNDInterpolator((full.ravel(), np.repeat(phi, 3)), np.repeat(radius, 3))
    t = np.linspace(-pi, pi, 187, endpoint=False)[None, :]
    u = np.linspace(0.0, 1.0, 32)[:, None]
    co, si = np.cos(t), np.sin(t)
    lo = 0.737 - 0.247 * co**2 + 0.094 * (1.0 - co)
    hi = 1.126 - 0.098 * np.maximum(co, 0.0) + 0.028 * np.cos(2 * t - 0.472)
    incline = (1.0 - u) * lo + u * hi
    ray = np.stack([np.cos(incline) * co, np.sin(incline), np.cos(incline) * si], axis=2)
    r = gaussian_filter(chart(t, incline), (0.92, 1.34), mode=("nearest", "wrap"))
    thick = (
        0.0078
        + 0.0081 * (1.0 - u) ** 2
        + 0.0024 * np.sin(8 * t + 2 * u)
        + 0.0017 * np.sin(15 * u + si)
    )
    thick *= ramp(1.03, 0.916, u)
    return centre + ray * (r + thick)[:, :, None]


def turned_hide(actor):
    p = neckline(actor.mesh)
    leather = actor.material(106, "845337", rough=0.641, wear=0.214)
    actor.cloth(rings(p), leather)
    actor.cloth(loop(p[-4], 0.0042), leather)
    actor.cloth(loop(p[-8], 0.0016), actor.material(106, "c69969", rough=0.681))
    actor.cloth(loop(p[2], 0.0023), leather)
    # Holes pierced by hand and short dark lengths of sinew. Bind into
    # the leather on either side of the irregular fold.
    thread = actor.material(106, "d9b786", rough=0.73, wear=0.253)

    def spotted(row, i, lift=0.0):
        q = p[row, i]
        return q + unit(q - [0.0, 1.218, 0.0]) * lift

    ties = []
    rng = np.random.default_rng(535)
    for i in range(2, 184, 4):
        if i in (38, 78, 82, 126):
            continue
        row = rng.integers(10, 14)
        pts = [
            spotted(16, i, -0.0031),
            spotted(15, i, 0.0017),
            spotted(row, i + 1, 0.0026),
            spotted(7, i + 2, 0.0019),
            spotted(5, i + 2, -0.004),
        ]
        ties.append(ribbon(pts, rng.uniform(0.00098, 0.00173), 6))
    actor.cloth(join(*ties), thread)


def armhole(actor):
    """Fold a band of hide along the cut edge and whipstitch the lower lip.
    Fit in cylindrical sections of the upper arm. Carry the inside of the
    binding with the sleeve, even where it crosses the ribs in bind space.
    """
    from scipy.interpolate import LinearNDInterpolator
    from scipy.ndimage import gaussian_filter
    from walker_form import skin

    x, y, z = actor.mesh.data[:, :3].T

    def axis(h):
        return -0.004 - 0.129 * (h - 1.11), 0.289 - 0.486 * (h - 1.074)

    # Ignore the neighbouring armpit and trunk.
    sx, sz = axis(y)
    d = np.hypot(x - sx, z - sz)
    mask = (y > 1.077) & (y < 1.202) & (z > 0.195) & (d < 0.081)
    theta = np.arctan2(z[mask] - sz[mask], x[mask] - sx[mask])
    full = theta[:, None] + np.array([-tau, 0.0, tau])
    chart = LinearNDInterpolator((full.ravel(), np.repeat(y[mask], 3)), np.repeat(d[mask], 3))
    u = np.linspace(0.0, 1.0, 31)[:, None]
    t = np.linspace(0.0, tau, 168, endpoint=False)[None, :]
    h = (
        1.139
        + 0.049 * (u - 0.5)
        + 0.0033 * np.sin(2 * t + 0.45)
        + 0.0022 * np.sin(t * 5 + u * 0.44)
    )
    radius = gaussian_filter(chart(t, h), (0.88, 1.42), mode=("nearest", "wrap"))
    lip = ramp(0.0, 0.121, u) * ramp(1.0, 0.839, u)
    radius += -0.0045 + lip * (0.0128 + 0.0023 * np.sin(15 * u + 0.31 * np.sin(t * 3.11)))
    sx, sz = axis(h)
    p = np.stack((sx + radius * np.cos(t), h, sz + radius * np.sin(t)), axis=2)
    leather = actor.material(106, "67432b", rough=0.62, wear=0.253)
    darker = actor.material(106, "452b1e", rough=0.68, wear=0.151)
    sinew = actor.material(106, "c69b66", rough=0.61, wear=0.095)

    def sew(shape, mat):
        pts = shape.data[:, :3]
        actor.sew(shape, mat, skin(pts, actor.form, sleeve=np.ones(len(pts), "f")))

    rng = np.random.default_rng(1165)
    radial = np.stack(np.broadcast_arrays(np.cos(t), np.zeros_like(t), np.sin(t)), 2)[0]
    for k in (1, -1):
        q = p * [1.0, 1.0, k]
        sew(rings(q, flip=k > 0), leather)
        sew(loop(q[6], 0.0021), darker)
        sew(loop(q[-7], 0.0027), darker)
        cord = []
        for i in range(0, len(radial) - 4, 6):
            inc = rng.uniform(-0.002, 0.002)
            out = radial[i] * [1.0, 0.0, k]
            knots = [
                q[13, i] - 0.003 * out,
                q[11, i] + 0.001 * out,
                q[9, i + 1] + 0.0024 * out + [0.0, inc, 0.0],
                q[7, i + 2] + 0.0028 * out,
                q[4, i + 2] + 0.0019 * out,
                q[3, i + 3] - 0.004 * out,
            ]
            cord.append(ribbon(knots, rng.uniform(0.00084, 0.00128), 6))
        sew(join(*cord), sinew)


def keepsakes(actor):
    """Split rawhide cord, flint, ochre and five worn milk-coloured points.
    On the central tooth a copper-red seed echoes the later solar brooch.
    """
    g = Fittings(actor, CHEST)
    ivory = actor.material(109, "e2c99e", 0.034, 0.497, wear=0.117)
    ochre = actor.material(106, "99492c", rough=0.553, wear=0.256)
    stone = actor.material(109, "5b3e31", 0.063, 0.414, wear=0.318)
    pitch = actor.material(109, "292023", 0.156, 0.289, wear=0.111)
    leather = actor.material(106, "633c2b", rough=0.591, wear=0.21)
    twine = actor.material(106, "c59158", rough=0.522, wear=0.17)

    def cord(t):
        return np.stack(
            (
                0.022 + (0.146 + 0.034 * np.cos(t)) * np.cos(t),
                1.343 - 0.095 * np.cos(t) + 0.024 * np.sin(t) ** 2,
                0.158 * np.sin(t),
            ),
            axis=-1,
        )

    u = np.linspace(-1.213, 1.213, 341)
    g.cable(cord(u), 0.00342, leather)
    for k in (-1, 1):
        angle = 78 * u + 0.89 * np.sin(11 * u)
        path = cord(u) + 0.00294 * k * np.stack(
            (np.sin(angle), np.cos(angle), 0.27 * np.cos(u)), axis=-1
        )
        g.cable(path, 0.00128, twine if k == 1 else ochre, 5)
    rng = np.random.default_rng(59136)
    t = np.linspace(0.0, tau, 28, endpoint=False)[None, :]
    fraction = np.linspace(0.0, 1.0, 37)[:, None]
    for i in range(-9, 10):
        anchor = cord(i * 0.094 + rng.uniform(-0.011, 0.011))
        g.stud(anchor, rng.uniform(0.0051, 0.00716), stone if i % 2 else pitch, 16)
        if i % 2 or abs(i) > 4:
            if abs(i) < 7:
                g.stud(anchor + [0.0011, -0.008, 0.0], 0.0042, ochre, 13)
            continue
        length = 0.086 - 0.007 * abs(i) + rng.uniform(-0.005, 0.004)
        broad = 1.09 - 0.048 * abs(i)
        rad = (
            0.00046
            + 0.01016 * (1.0 - fraction) ** 0.634 * (0.86 + 0.16 * np.sin(1.13 + fraction * 4.2))
        ) * broad
        width = rad * (1.015 + 0.044 * np.cos(5 * t + 1.16 * fraction))
        dx = 0.0043 + 0.0194 * fraction - 0.0167 * fraction**2
        dz = (0.0101 + 0.0017 * i) * fraction**2 - 0.00193 * fraction
        curve = anchor + np.stack(np.broadcast_arrays(dx, 0.0018 - length * fraction, dz), axis=2)
        pts = curve + np.stack(
            (0.654 * width * np.cos(t), rad * 0.09 * np.sin(2 * t), width * np.sin(t)), axis=2
        )
        g.mesh(rings(pts, flip=False), ivory)
        for h in (3, 5, 7, 10):
            g.mesh(loop(pts[h], 0.00151 if h <= 7 else 0.00088), leather if h == 5 else twine)
        if i == 0:
            g.mesh(
                ball(20, 12), ochre, T(curve[12, 0] + [0.0056, 0.0, 0.0]) @ S(0.0033, 0.005, 0.005)
            )
            g.stud(curve[12, 0] + [0.0088, 0.0006, 0.0001], 0.00174, pitch)
    g.send()


def settlement(actor):
    first = actor.name in {"pond", "savanna"}
    dressed(actor, "664832", "52331f", bare=True, sleeves=False, skirt_hem=0.591)
    face(actor, "rough")
    # The strip of turned hide covers the raw edge of the shoulder pieces.
    turned_hide(actor)
    if first:
        armhole(actor)
    hem = skirt(
        actor,
        "69432e",
        length=0.317 if first else 0.355,
        sweep=0.74,
        piping=None if first else "a98053",
        flutes=9,
    )
    rough_edge(actor, hem, "614127", 0.74)
    x, y, z = actor.mesh.data[:, :3].T
    mask = (y > 1.113) & (y < 1.413) & (abs(z) < 0.312)
    mask &= (abs(z) > 0.104) | (y < 1.349)
    if first:
        # A cutaway at the throwing shoulder leaves his arm free, even
        # when the sleeve would otherwise foreshorten across his cheek.
        mask &= (z < body_z(y, False) + 0.012) | (y > 1.304 + 0.24 * (z - 0.15))

    def flow(roots, norms):
        x, y, z = roots.T
        return np.stack(
            (
                -0.27 + 0.173 * norms[:, 0],
                -0.9 + 0.143 * norms[:, 1],
                0.261 * z + 0.223 * norms[:, 2],
            ),
            axis=1,
        )

    def cut(roots):
        x, y, z = roots.T
        return (
            0.078
            + 0.011 * np.sin(x * 37.0 + z * 23.0)
            + 0.016 * ramp(0.123, 0.276, abs(z))
            + 0.009 * np.sin(z * 61.0 + 41.0 * y)
        )

    fur(actor, mask, 1704, 0.099, 0.0044, "5d3c26", flow, bone=None, seed=3, shade=104, flare=0.354)
    fur(
        actor, mask, 2687, cut, 0.00202, "886041", flow, bone=None, seed=511, shade=104, flare=0.527
    )
    stripe = mask & (y > 1.233 + 0.041 * np.sin(30.0 * z + 2.1 * np.cos(21.0 * x)))
    fur(
        actor,
        stripe,
        2152,
        cut,
        0.0012,
        "99734f",
        flow,
        bone=None,
        seed=1571,
        shade=104,
        flare=0.62,
        jitter=0.373,
    )
    pale = stripe & (x < 0.116) & (y > 1.286 + 0.046 * np.sin(14.0 * x + 51.0 * z))
    fur(
        actor,
        pale,
        1786,
        cut,
        0.000568,
        "c4a780",
        flow,
        bone=None,
        sides=3,
        seed=423,
        shade=104,
        flare=0.761,
        jitter=0.473,
    )
    waist(actor, dark="4e3527", braid="906b43", knots=not first)
    if not first:
        firebrand(actor)
    keepsakes(actor)


def mantle(actor):
    """Double thickness shoulder guard. Underfur and the longer, pale guard
    hairs share one weighted surface so the courses stay rooted in the wind.
    """
    t = np.linspace(0, tau, 169, endpoint=False)[None, :]
    u = np.linspace(0, 1, 39)[:, None]
    si, co = np.sin(t), np.cos(t)
    st = np.sin(2 * t + 0.627)
    x_radius = 0.105 + 0.096 * (1.0 - u) ** 0.472
    z_radius = 0.119 + 0.192 * (1.0 - u) ** 0.637
    shoulder = np.sin(t) ** 2
    low = 1.162 + 0.036 * co + 0.064 * shoulder + 0.041 * st + 0.016 * np.sin(9 * t)
    high = 1.479 - 0.026 * co - 0.011 * si
    y = low + u * (high - low)
    x = 0.012 + x_radius * np.sign(co) * abs(co) ** 0.717 + 0.011 * np.sin(9 * t + 0.42 + u * 5)
    # The yoke, hair roots and lining share a little ease over the
    # shoulder blades. The lining can swing only below this fold.
    x -= 0.035 * ramp(-0.077, -0.82, co) * ramp(1.397, 1.071, y)
    z = z_radius * np.sign(si) * abs(si) ** 0.86 + 0.007 * np.cos(8 * t - u * 3)
    p = np.stack((x, y, z), axis=-1)
    shape = rings(p)
    actor.sew(shape, actor.material(104, "584132", rough=0.774, wear=0.336), CHEST)
    normal = shape.data[:, 3:6]
    centre = v([0.012, 1.19, 0.0])
    if np.mean(np.sum((shape.data[:, :3] - centre) * normal, axis=1)) < 0.0:
        normal *= -1

    def flow(roots, norms):
        x, y, z = roots.T
        return np.stack(
            (
                -0.341 + 0.276 * norms[:, 0],
                -0.97 + 0.166 * norms[:, 1],
                0.323 * z + 0.241 * norms[:, 2],
            ),
            axis=1,
        )

    def length(roots):
        x, y, z = roots.T
        return 0.076 + 0.043 * ramp(0.167, -0.134, x) + 0.018 * np.sin(67 * z + 16 * x)

    def over_hide(path, root):
        # The lower tufts of the collar are dressed to the outside of
        # the hide. A tapered comb keeps their end tangents continuous
        # and leaves both their roots and the front of the cape alone.
        x, y, z = path.transpose(2, 0, 1)
        back = ramp(-0.044, -0.1, root[:, 0])[:, None]
        lay = ramp(1.364, 1.203, y) * back
        lay *= ramp(0.279, 0.219, abs(z))
        lay *= ramp(0.0, 0.079, root[:, 1, None] - y)
        depth = 0.176 + 0.32 * np.maximum(0.0, 1.24 - y) + 0.294 * np.maximum(0.0, 1.046 - y)
        limit = -depth + 0.071 * (z / 0.225) ** 2
        x -= lay * 0.5 * (x - limit + np.sqrt((x - limit) ** 2 + 0.00016))

    from walker_mantle import guards

    guards(actor, shape)
    all_hair = np.ones(len(shape.data), bool)
    for n, r, col, seed in [
        (1563, 0.0057, "514033", 624),
        (2284, 0.00231, "9e7654", 527),
        (1497, 0.00094, "b69c7b", 981),
    ]:
        fur(
            actor,
            all_hair,
            n,
            length,
            r,
            col,
            flow,
            mesh=shape,
            seed=seed,
            bone=CHEST,
            sides=4,
            jitter=0.321,
            shade=104,
            flare=0.343,
            comb=over_hide,
        )
    # White frost catches on the windward half of the pelt.
    line = shape.data[:, 1] > 1.385 + 0.046 * np.sin(23 * shape.data[:, 2])
    if actor.name == "ice":
        fur(
            actor,
            line,
            1148,
            0.053,
            0.00171,
            "d0c3ac",
            flow,
            mesh=shape,
            bone=CHEST,
            sides=3,
            jitter=0.361,
            shade=104,
            seed=614,
        )


def hood(actor):
    """An off-centre ring at the face draws the hood around the brow."""
    t = np.linspace(0, tau, 131, endpoint=False)[None, :]
    u = np.linspace(0, 1, 42)[:, None]
    ymin = 0.748 + 0.294 * (1.0 - np.cos(t)) + 0.053 * np.sin(4 * t)
    a = ymin + (pi - 0.002 - ymin) * u
    x = 0.011 + 0.163 * np.cos(a) + 0.008 * np.sin(5 * t + 1.6 * u)
    y = 1.549 + 0.183 * np.sin(a) * np.cos(t)
    z = (0.136 + 0.008 * np.sin(7 * t + 3.1 * u)) * np.sin(a) * np.sin(t)
    points = np.stack([x, y, z], axis=2)
    shell = rings(points, flip=False)
    outward = shell.data[:, :3] - v([0.011, 1.549, 0])
    if np.mean(np.sum(outward * shell.data[:, 3:6], axis=1)) < 0:
        shell.data[:, 3:6] *= -1
    actor.sew(shell, actor.material(104, "614a37", rough=0.701, wear=0.221), HEAD)
    actor.sew(loop(points[0], 0.011), actor.material(104, "c3a884", rough=0.718), HEAD)

    def flow(roots, norms):
        return v([-0.603, -0.957, 0.021]) + 0.199 * norms

    fur(
        actor,
        np.ones(len(shell.data), bool),
        1313,
        0.062,
        0.0036,
        "87725e",
        flow,
        mesh=shell,
        bone=HEAD,
        shade=104,
        sides=4,
        jitter=0.381,
        flare=0.331,
        seed=714,
    )
    edge = np.zeros(len(shell.data), bool)
    edge[: points.shape[1] * 6] = True
    fur(
        actor,
        edge,
        1103,
        0.049,
        0.0017,
        "d2b999",
        flow,
        mesh=shell,
        bone=HEAD,
        shade=104,
        sides=4,
        jitter=0.332,
        flare=0.44,
        seed=984,
    )


def hunter(actor):
    ice = actor.name == "ice"
    dressed(actor, "694732", "573c2b", shoes=True, skirt_hem=0.574, bulky=1.173)
    boots(actor, "pelt")
    face(actor, "nomad")
    tunic(actor, "795439", "4e3123")
    gown(actor, 0.341, "6c4934", "ae7a4d", pleats=12, asym=0.039)
    waist(actor, "4d3222", "b88554", height=0.923, width=0.107, coat=True)
    band(actor, 0.944, FOREARM, "60412b", 0.107, -0.008, "b3855c", 0.0019)
    band(actor, 0.900, FOREARM, "492d1d", 0.078, -0.003, "ad7651", 0.0011)
    band(actor, 0.363, SHIN, "69442a", 0.151, 0.009, "a7835c", 0.0031)
    sash(actor, "493225", "c0925c", sign=-1, width=0.067)
    from walker_mantle import hide

    hide(actor)
    mantle(actor)
    if ice:
        hood(actor)
        firebrand(actor)
    staff(actor)
    g = Fittings(actor, CHEST)
    gold = actor.material(109, "c49459", 0.721, 0.399, wear=0.221)
    tooth = actor.material(106, "d5c19d", rough=0.592, wear=0.263)
    dark = actor.material(106, "593721", rough=0.661, wear=0.171)
    wire = v(
        [
            [0.145, 1.347, -0.186],
            [0.199, 1.284, -0.085],
            [0.218, 1.239, -0.019],
            [0.226, 1.229, 0.045],
            [0.212, 1.251, 0.11],
            [0.157, 1.316, 0.177],
        ]
    )
    g.cable(wire, 0.011, dark)
    for i in range(1, len(wire) - 1):
        p = wire[i]
        g.stud(p, 0.014, gold)
        g.mesh(
            ribbon([p, p + [0.008, -0.027, 0], p + [0.005, -0.059, 0]], [0.012, 0.011, 0.0007], 12),
            tooth,
        )
    g.send()


def outfit(actor):
    if actor.name in {"ice", "summit"}:
        hunter(actor)
    else:
        settlement(actor)
