"""Walking Still • fitted linen, bias-cut wraps, cords and free hems."""

from functools import lru_cache

import numpy as np

from monument.geometry import Shape, gridcols, normals, ribbon, join, ball
from monument.space import T, S, unit, v
from walker_form import (
    Form,
    PELVIS,
    SPINE,
    CHEST,
    NECK,
    THIGH,
    SHIN,
    ARM,
    FOREARM,
    OTHER,
    COUNT,
    skin,
    body_z,
    ramp,
    along,
    side,
)
from walker_mesh import rings, tube, select, anatomy


def weights(count, mapping):
    w = np.zeros((count, COUNT), "f")
    for bone, values in mapping.items():
        w[:, bone] = v(values).reshape(-1)
    return w


def trunk(actor, mesh, material):
    """Sleeveless fit, without spatial influence from the arms or hands."""
    a = actor.form
    y = mesh.data[:, 1]
    c = ramp(a.rib[1] - 0.116, a.rib[1] + 0.093, y)
    s = ramp(0.848, 1.055, y)
    w = weights(len(y), {PELVIS: 1 - s, SPINE: s * (1 - c), CHEST: s * c})
    actor.sew(mesh, material, w)


def loop(points, r, n=7):
    return ribbon(np.concatenate([points, points[:1]]), r, n)


def edge(actor, path, r, material, closed=False):
    mesh = loop(path, r) if closed else ribbon(path, r, 7)
    trunk(actor, mesh, material)


@lru_cache(maxsize=2)
def cloth_normals(woman):
    """Use a broader underlying cloth normal at densely tessellated edges."""
    from scipy.sparse import coo_matrix

    mesh = anatomy(woman)
    f = mesh.indices
    n = mesh.data[:, 3:6]
    i, j = f.ravel(), f[:, [1, 2, 0]].ravel()
    m = coo_matrix((np.ones(len(i), "f"), (i, j)), shape=(len(n), len(n))).tocsr()
    m = m + m.T
    m = m.multiply(1.0 / np.maximum(1, m.sum(1))).tocsr()
    for _ in range(3):
        n = m @ n
    return unit(n)


def dressed(
    actor,
    cloth="765036",
    hose="493a2d",
    bare=False,
    sleeves=True,
    roll=0.887,
    ankle=0.202,
    bulky=1.0,
    shoes=False,
    armor=False,
    sealed=False,
    skirt_hem=None,
    under_shirt=False,
):
    """Fold direction changes with the grain and tension along each limb.
    The original underlayer connects the hems, cuffs and neckline on all poses.
    """
    a = actor.form
    body = actor.mesh
    x, y, z = body.data[:, :3].T
    az = abs(z)
    offset = a.throat[1] - 1.351
    arm = (az > body_z(y, actor.woman)) & (y > 0.67)
    cuff = roll if sleeves else 1.139 + offset
    hem = (0.606 if bare else ankle) + (0.006 if actor.woman else 0)
    throat = a.throat[1] + 0.031 - 0.025 * ramp(0.027, 0.112, x)
    if bare and actor.name in {"pond", "savanna", "fire"}:
        # Hide the material seam under the folded lip of the neck facing.
        throat -= 0.018 * ramp(0.044, 0.094, x) * ramp(0.102, 0.062, az)
    covered = under_shirt or actor.name in {"street", "city", "bridge", "ring", "meadow", "ascent"}
    exposed = (y > throat + 0.013) & (az < 0.096) if covered else (y > throat) & (az < 0.123)
    if under_shirt:
        # Keep the seam between the neck and linen entirely under the
        # rolled edge, even when the head turns over the back shoulder.
        exposed |= (y > a.throat[1] - 0.027) & (az < 0.144)
    exposed |= arm & (y < cuff)
    if not shoes:
        exposed |= y < hem
    leg = (~exposed) & (~arm) & (y < 0.943)
    mantle = ~(exposed | leg)
    # Oblique crease trains converge on each bent joint. Tension at the
    # waist and the gathers below the cuff motivate their different scales.
    phi = np.arctan2(z, x - 0.017)
    g = np.sin(12 * phi + 6 * y) + 0.45 * np.cos(23 * phi - 9 * y)
    body_fold = (
        0.0026 * g
        + 0.0031 * np.cos(y * 53.2 - phi * 2 + 0.81 * g) * ramp(1.263, 1.007, y)
        + 0.0018 * np.sin(78 * y + 3 * phi + g)
    )
    cuff_depth = y - cuff
    sleeve_bias = y - 0.34 * az - 0.086 * x
    elbow = np.exp(-(((y - a.elbow[1]) / 0.093) ** 2))
    tension = 0.52 + 0.44 * elbow + 0.31 * np.exp(-(((cuff_depth - 0.07) / 0.044) ** 2))
    ripple = np.sin(102 * sleeve_bias + np.sin(43 * az + 65 * x) + 31 * x)
    sleeve_fold = tension * (0.0057 * ripple + 0.0026 * np.cos(67 * sleeve_bias - 33 * x))
    knee = np.exp(-(((y - a.knee[1]) / 0.108) ** 2))
    leg_bias = y + 0.21 * x - 0.34 * az
    leg_fold = (
        0.004 * np.sin(81 * leg_bias + 1.33 * np.sin(16 * y + 17 * x))
        + 0.003 * np.cos(52 * leg_bias - 19 * x - 1.6 * np.cos(34 * az))
    ) * (0.4 + 0.56 * knee) + 0.0027 * np.sin(y * 12 + 67 * az + 18 * x)
    sleeve_fill = (0.008 + 0.004 * elbow + sleeve_fold * 0.68) * ramp(-0.044, 0.077, cuff_depth)
    trunk_fill = (0.004 + body_fold * 0.73) * ramp(-0.037, 0.041, throat - y)
    leg_fill = (0.009 + 0.008 * ramp(0.758, 0.498, y) + leg_fold * 0.87) * ramp(
        -0.023, 0.069, y - hem
    )
    if armor:
        sleeve_fill *= 0.3
        leg_fill *= 0.41
        trunk_fill *= 0.32
    amount = np.where(arm, sleeve_fill, np.where(y < 0.94, leg_fill, trunk_fill)) * bulky
    amount *= np.where(
        arm,
        ramp(-0.031, 0.024, cuff_depth),
        ramp(hem - 0.032, hem + 0.018, y) * ramp(throat + 0.017, throat - 0.023, y),
    )
    if sealed:
        amount += 0.0031 * ramp(0.944, 0.848, y) * ramp(0.271, 0.34, az)
    pos = body.data[:, :3] + cloth_normals(actor.woman) * amount[:, None]
    if actor.name == "palms":
        # The visible cloth lies outside the ribcage. Recess the joined
        # inner lining at the waist, leaving both shoulder caps attached.
        shield = ramp(0.949, 1.043, y) * ramp(1.364, 1.241, y) * (1.0 - ramp(0.156, 0.196, az))
        pos[:, 0] -= 0.166 * (pos[:, 0] - 0.021) * shield
        pos[:, 2] *= 1.0 - 0.139 * shield
        shoulder = ramp(1.271, 1.374, y) * (1.0 - ramp(0.203, 0.262, az)) * ramp(0.066, 0.133, az)
        pos[:, 1] -= 0.024 * shoulder
        pos[:, 2] *= 1.0 - 0.041 * shoulder
    if under_shirt:
        # Keep the continuous base layer well inside the linen overshirt.
        fill = ramp(0.846, 0.949, y) * ramp(a.throat[1] + 0.01, a.throat[1] - 0.116, y) * (~arm)
        pos[:, 0] -= (pos[:, 0] - 0.022) * fill * (0.252 if actor.woman else 0.181)
        pos[:, 2] -= pos[:, 2] * fill * (0.211 if actor.woman else 0.143)
        for k in (-1, 1):
            progress = (pos - side(a.wrist, k)) @ side(a.shoulder - a.wrist, k)
            progress /= np.sum((a.shoulder - a.wrist) ** 2)
            blend = ramp(0.368, 0.621, progress)
            bend = np.linalg.norm(a.elbow - a.wrist) / np.linalg.norm(a.shoulder - a.wrist)
            lo = side(a.wrist, k) + side(a.elbow - a.wrist, k) * (progress / bend)[:, None]
            hi = (
                side(a.elbow, k)
                + side(a.shoulder - a.elbow, k) * ((progress - bend) / (1.0 - bend))[:, None]
            )
            axis = lo + (hi - lo) * blend[:, None]
            resize = (
                arm * (k * z > 0.0) * ramp(0.013, 0.146, progress) * ramp(1.02, 0.781, progress)
            )
            pos -= (pos - axis) * resize[:, None] * 0.193
            # Keep the cap of the fitted under-shirt inside the movable
            # linen sleeve. A raised arm pulls the cowl from underneath.
            cap = arm * (k * z > 0.0) * ramp(0.718, 0.943, progress)
            pos -= (pos - side(a.shoulder, k)) * cap[:, None] * 0.684
        close = ramp(a.throat[1] - 0.099, a.throat[1] + 0.011, y)
        close *= ramp(0.112, 0.186, az) * (~arm)
        pos[:, 2] *= 1.0 - 0.211 * close
        pos[:, 1] -= 0.035 * close
        pos[:, 0] *= 1.0 - 0.291 * close
        # The collar lining narrows below the clavicles. Bring the shoulder
        # of the underlayer back inside the opening before it follows the
        # neck joint upward at the end of the look.
        r = np.linalg.norm(pos[:, [0, 2]] - [0.012, 0.0], axis=1)
        inset = ramp(a.throat[1] - 0.061, a.throat[1] - 0.003, y) * ramp(
            a.throat[1] + 0.067, a.throat[1] + 0.022, y
        )
        inset *= ramp(0.061, 0.112, r) * ramp(0.177, 0.133, az)
        pos[:, 0] -= 0.291 * (pos[:, 0] - 0.012) * inset
        pos[:, 2] *= 1.0 - 0.347 * inset
        pos[:, 1] -= 0.023 * inset
    if skirt_hem is not None:
        # Reduce the underlying trousers inside a robe. Keep an unbroken
        # underlayer for low tracking angles and swinging pleats.
        centre = np.stack(
            [
                np.interp(y, [0.075, 0.458, 0.875], axis)
                for axis in ([-0.052, -0.012, 0.007], [0.075, 0.458, 0.875], [0.176, 0.133, 0.091])
            ],
            axis=1,
        )
        centre[:, 2] *= np.sign(z)
        centre[:, 1] = y
        envelope = ramp(skirt_hem - 0.023, skirt_hem + 0.111, y) * ramp(1.002, 0.86, y) * (~arm)
        pos -= 0.599 * (pos - centre) * envelope[:, None]
    if sealed:
        # Keep the expansion layer inside the milled bearing rings. Project
        # along each limb's own axis, preserving the silhouette between seals.
        for k in (-1, 1):
            limb = z * k > 0
            for root, end, lo, hi, radius, m in [
                (a.knee, a.ankle, 0.043, 0.94, 0.062, limb),
                (a.hip, a.knee, 0.34, 0.946, 0.082, limb),
                (a.shoulder, a.elbow, 0.29, 0.813, 0.07, limb & arm),
                (a.elbow, a.wrist, 0.071, 0.951, 0.052, limb & arm),
            ]:
                origin = side(root, k)
                axis = side(end - root, k)
                t = (pos - origin) @ axis / (axis @ axis)
                rho = pos - (origin + t[:, None] * axis)
                r = np.linalg.norm(rho, axis=1)
                fade = ramp(lo - 0.096, lo, t) * ramp(hi + 0.087, hi, t) * m
                fade *= 1 - ramp(0.149, 0.192, r)
                pos -= rho * (np.maximum(0, r - radius) * fade / np.maximum(0.001, r))[:, None]
    if armor:
        # The pressurised underlayer gives way to fitted cuirass and greaves.
        # Leave only the uninterrupted graphite under-suit at flexible joints.
        legs = (~arm) * ramp(0.102, 0.183, y) * ramp(1.31, 1.02, y)
        torso = (~arm) * ramp(0.87, 1.11, y) * ramp(1.412, 1.296, y)
        sleeve = arm * ramp(0.918, 1.06, y) * ramp(1.37, 1.26, y)
        pos -= cloth_normals(actor.woman) * (0.033 * legs + 0.024 * torso + 0.011 * sleeve)[:, None]
    n = normals(pos, body.indices)
    ambient = np.where(
        arm, 0.92 + 8 * sleeve_fold, np.where(y < 0.94, 0.96 + 9 * leg_fold, 0.96 + 9 * body_fold)
    )
    ambient[exposed] = 1.0
    facets = np.argmax(np.stack([m[body.indices].sum(1) for m in (exposed, leg, mantle)]), axis=0)
    from walker_portrait import complexion

    materials = (
        actor.material(100, complexion(actor), rough=0.47, wear=0.056, arg=actor.woman),
        actor.material(105, hose, rough=0.72, wear=0.23),
        actor.material(105, cloth, rough=0.68, wear=0.19),
    )
    centroid = body.data[body.indices, :3].mean(1)
    # The boot replaces the entire distal foot, including the sole.
    keep = (centroid[:, 1] > 0.124) if shoes else np.ones(len(facets), bool)
    if actor.name == "palms":
        # At the two armholes the invisible lining shares weights with
        # the sleeve. Trim it back under the woven upper panel so the
        # shirt never pulls little loops out through the armpit.
        keep &= (centroid[:, 1] < 0.84) | (centroid[:, 1] > 1.208) | (abs(centroid[:, 2]) > 0.218)
    if under_shirt:
        # The two cut trouser legs replace the old inflated underlayer.
        # Keep the actual foot inside the folded cuff and the seat high
        # under the belt, with no second cloth surface between them.
        # Sleeves and panels meet at the axilla. End the gusset just
        # inside each, as the underlying figure moves independently there.
        keep &= (
            (centroid[:, 1] < 0.207)
            | (centroid[:, 1] > (1.196 if actor.woman else 1.219))
            | ((centroid[:, 1] < 0.923) & (abs(centroid[:, 2]) > 0.25))
        )
    if sealed:
        keep &= (centroid[:, 1] < 1.366) | (abs(centroid[:, 2]) > 0.162)
        trunk_zone = (centroid[:, 1] > 0.986) & (centroid[:, 1] < 1.336)
        keep &= ~trunk_zone | (abs(centroid[:, 2]) > body_z(centroid[:, 1], actor.woman) - 0.022)
        materials = (actor.material(105, "b6bbc3", 0.16, 0.54), *materials[1:])
    for j, m in enumerate(materials):
        piece = select(body, (facets == j) & keep, pos, n, ambient)
        if j == 0 and not sealed:
            from walker_mesh import refined_ends
            from walker_portrait import shutters

            piece = refined_ends(piece)
            from walker_arm import detailed

            piece = detailed(actor, piece)
            shore = under_shirt and actor.name in {"strand", "answer"}
            if not actor.woman and (shore or (bare and actor.name in {"pond", "savanna", "fire"})):
                from walker_sole import barefoot

                piece = barefoot(actor, piece)
            shutters(piece, actor.woman)
        actor.sew(piece, m)


def waist(actor, dark="49301d", braid="b99369", knots=True, height=0.934, width=0.055, coat=False):
    """A woven sash under a braided double cord with one fallen end."""
    s = 0.995 if actor.woman else 1.0
    mat = actor.material(106, dark, rough=0.54, wear=0.31)
    u = np.linspace(0, 1, 16)[:, None]
    t = np.linspace(0, 2 * np.pi, 141)[:-1][None, :]
    radius = 0.0018 * np.sin(17 * u + 0.8 * np.sin(t * 7)) + 0.0021 * np.sin(np.pi * u)
    x = 0.019 + (0.157 * s + radius) * np.cos(t)
    z = (0.196 * s + radius) * np.sin(t)
    if coat:
        x = 0.018 + (0.169 + radius) * np.sign(np.cos(t)) * abs(np.cos(t)) ** 0.692
        z = (
            ((0.196 if actor.woman else 0.217) + radius)
            * np.sign(np.sin(t))
            * abs(np.sin(t)) ** 0.692
        )
    y = height + width * (u - 0.5) + 0.011 * np.sin(t + 0.63) + 0.005 * np.sin(t * 4 + 0.2)
    loops = np.stack((x, y, z), axis=-1)
    trunk(actor, rings(loops), mat)
    thread = actor.material(106, braid, rough=0.57, wear=0.27)
    for i, level in enumerate([0.19, 0.73]):
        path = loops[round(level * 15)].copy()
        path[:, 0] += 0.0031 * np.cos(t[0])
        path[:, 2] += 0.0034 * np.sin(t[0])
        path[:, 1] += 0.004 * np.sin(5 * t[0] + 2 * i) - 0.009 * np.cos(t[0] + i)
        edge(actor, path, 0.0031, thread, True)
    if knots:
        u = np.linspace(0, 1, 31)
        for k in range(2):
            end = np.stack(
                [
                    0.152 - 0.017 * u + 0.036 * np.sin(0.69 * np.pi * u),
                    height + 0.014 - 0.013 * k - (0.102 + 0.046 * k) * u,
                    0.102 + 0.047 * u - 0.029 * k * u,
                ],
                axis=1,
            )
            if coat:
                end[:, 0] += 0.023
            edge(actor, end, 0.0051, thread)
            terminal = ball(20, 12).place(T(end[-1]) @ S(0.0075, 0.014, 0.0075))
            trunk(actor, terminal, actor.material(109, "c19253", 0.76, 0.39))


def leg_wrap(actor, mesh, material, swing=1.0):
    """Soft overlap across *both* thighs. A hard sagittal switch tears a hem
    wide open on each stride. A hip-weighted back panel rides a little higher.
    """
    p = mesh.data[:, :3]
    x, y, z = p.T
    left = ramp(0.122, -0.122, z)
    hip = ramp(0.883, 0.606, y) * swing
    spine = ramp(0.848, 1.055, y)
    weights0 = weights(
        len(y),
        {
            PELVIS: (1 - hip) * (1 - spine),
            SPINE: (1 - hip) * spine,
            THIGH: hip * (1 - left),
            THIGH + OTHER: hip * left,
        },
    )
    actor.sew(mesh, material, weights0)


def skirt(
    actor, color="65432e", length=0.322, rough=True, piping=None, flutes=15, sweep=1.0, width=1.0
):
    u = np.linspace(0, 1, 39)[:, None]
    theta = np.linspace(0, 2 * np.pi, 161)[:-1][None, :]
    co, si = np.cos(theta), np.sin(theta)
    hem = length + 0.035 * co**2 + 0.023 * np.sin(3 * theta + 0.41) + 0.012 * np.sin(7 * theta)
    if rough:
        hem += 0.016 * np.cos(17 * theta) + 0.009 * np.sin(32 * theta)
    y = 0.927 - hem * u
    release = np.sin(np.minimum(1.0, u * 2.7) * np.pi * 0.5)
    gather = (
        np.sin(flutes * theta + 2 * u)
        + 0.53 * np.sin(1.89 * flutes * theta - 3 * u)
        + 0.24 * np.cos(2.71 * flutes * theta + u * 5)
    )
    r = 0.148 + 0.018 * release + 0.136 * u * length + 0.008 * gather * (u + 0.41)
    depth = 0.189 + 0.018 * release + 0.123 * u * length + 0.009 * gather * (u + 0.3)
    p = np.stack([0.013 + r * co - 0.061 * u * u * length, y, depth * si * width], axis=2)
    mesh = rings(p, flip=False)
    leg_wrap(actor, mesh, actor.material(105, color, rough=0.76, wear=0.32), sweep)
    if piping:
        trim = actor.material(106, piping, rough=0.59, wear=0.14)
        for i in [-1, -3]:
            leg_wrap(actor, loop(p[i], 0.003), trim, sweep)
    return p


def collar(actor, color, trim=None, wide=0.0):
    """Relaxed folded neckline with a bias seam following the collarbone."""
    a = actor.form
    u = np.linspace(0, 1, 22)[:, None]
    t = np.linspace(0, 2 * np.pi, 133)[:-1][None, :]
    co, si = np.cos(t), np.sin(t)
    h = a.throat[1]
    depth = (1 - u) ** 1.62
    drop = 0.042 * np.maximum(0, co) ** 2
    r = 0.079 + wide + 0.055 * depth + 0.0038 * np.sin(11 * u + 1.7 * si)
    rz = 0.087 + wide + 0.082 * depth + 0.002 * np.cos(6 * si + u * 4.0)
    x = 0.014 + r * co
    y = h + 0.068 - 0.099 * (1.0 - u) - drop + 0.009 * np.sin(2 * t + 0.45)
    z = rz * si
    q = np.stack((x, y, z), axis=-1)
    trunk(actor, rings(q), actor.material(105, color, rough=0.64, wear=0.16))
    edge(actor, q[-1], 0.0042, actor.material(105, color, rough=0.67), True)
    if trim:
        for i in (-4, 1):
            edge(actor, q[i], 0.0023, actor.material(106, trim, rough=0.52), True)


def cuffs(actor, color, trim, sleeve=0.889, ankle=0.202, legs=True, arms=True):
    """Turned-up cuffs and slim rolled trouser hems."""
    a = actor.form
    w = actor.woman
    mat = actor.material(105, color, rough=0.61, wear=0.182)
    border = actor.material(106, trim, rough=0.57, wear=0.27)
    for k, j in [(1, 0), (-1, OTHER)]:
        for hand in (1, 0):
            if (hand and not arms) or (not hand and not legs):
                continue
            root, end = (a.wrist, a.elbow) if hand else (a.ankle, a.knee)
            at = sleeve if hand else ankle
            width = 0.058 if hand else 0.051
            u = np.linspace(0, 1, 17)[:, None]
            t = np.linspace(0, 2 * np.pi, 73)[:-1][None, :]
            blend = (at - root[1]) / (end[1] - root[1])
            base = side(root + (end - root) * blend, k)
            if not hand:
                base[0] -= 0.014
                base[2] += 0.005 * k
            frame = along(side(end - root, k), [0, 0, 1])
            yy = width * (u - 0.22) + 0.0019 * np.sin(t * 3 + u)
            radius = 0.048 if hand else 0.066
            if hand and at > 0.99:
                radius += 0.020
            radius *= 0.94 if w else 1.0
            radius = radius + 0.005 * np.sin(7 * u + 1.67 * np.cos(t * 2)) + 0.004 * u
            xx, zz = radius * np.cos(t), radius * np.sin(t)
            q = np.stack([xx, yy, zz], axis=2) @ frame.T + base
            ends = np.stack((q[0], q[-1]))
            mid = ends.mean(1, keepdims=True)
            ends = mid + 0.61 * (ends - mid)
            turned = np.concatenate((ends[:1], q, ends[1:]))
            actor.sew(rings(turned), mat, FOREARM + j if hand else SHIN + j)
            actor.sew(loop(q[0], 0.003), border, FOREARM + j if hand else SHIN + j)
            actor.sew(loop(q[13], 0.0017), border, FOREARM + j if hand else SHIN + j)


def scarf(actor, color, piping, *, length=0.723, breeze=0.162):
    """Cross-grain mantle, folded twice over one shoulder, windward tails."""
    h = actor.form.throat[1]
    u = np.linspace(0, 1, 34)[:, None]
    t = np.linspace(0, 2 * np.pi, 161)[:-1][None, :]
    co, si = np.cos(t), np.sin(t)
    lo = h + 0.006 - 0.168 * co**2 - 0.056 * co - 0.032 * si
    hi = h + 0.084 + 0.013 * co - 0.009 * si
    if actor.woman:
        lo += 0.085 * co * co + 0.023 * si
        hi += 0.012 * si + 0.009 * np.sin(2 * t + 0.45)
    y = lo + (hi - lo) * u - 0.041 * u**0.86 * np.maximum(0, co) ** 3 + 0.007 * np.cos(2 * t + 0.65)
    stripe = 0.0064 * np.sin(16 * u + 1.96 * np.sin(t * 2) + 0.55 * co)
    stripe += 0.0028 * np.sin(26 * u - 3.5 * co + 0.65 * si) + 0.0032 * np.sin(7 * t + 2 * u)
    # Superelliptical cross-section wraps the collarbones and lies flatter at
    # centre front. The opening leaves room for the full range of head turns.
    ease = ramp(h + 0.092, h - 0.011, y)
    r = 0.103 + ease * 0.08 + stripe + 0.009 * np.sin(u * np.pi)
    rz = 0.116 + 0.137 * ramp(h + 0.085, h + 0.006, y) + stripe
    x = 0.015 + r * np.sign(co) * abs(co) ** 0.726 - 0.013 * u
    z = rz * np.sign(si) * abs(si) ** 0.81 * (0.934 if actor.woman else 1.0)
    q = np.stack((x, y, z), axis=-1)
    material = actor.material(105, color, rough=0.63, wear=0.19, arg=2 + int(actor.woman))
    border = actor.material(108, piping, 0.28, 0.46, wear=0.11, arg=2 + int(actor.woman))
    trunk(actor, rings(q), material)
    for i in (0, 3, -2):
        edge(actor, q[i], 0.0022 if i == 3 else 0.0033, border, True)
    # A hammered sun disk sits over the left collarbone. The same pin returns
    # at her throat. Each one is attached to the weave at its own angle.
    j = -18 if actor.woman else -23
    mark = q[18, j]
    outward = unit(v([mark[0], 0.58 * abs(mark[2]), mark[2]]))
    orient = np.eye(4, dtype="f")
    orient[:3, :3] = along(outward, [0, 0, 1])
    centre = T(mark + 0.003 * outward) @ orient
    from monument.geometry import drum, rim

    metal = actor.material(109, "dfab6e", 0.82, 0.31)
    trunk(actor, drum(32, 0.1).place(centre @ S(0.023, 0.007, 0.023)), metal)
    trunk(actor, rim(0.092, 38, 7).place(centre @ T(0, 0.004, 0) @ S(0.018)), metal)
    heart = actor.material(109, "2e4756" if actor.woman else "934627", 0.29, 0.19)
    trunk(actor, ball(20, 12).place(centre @ T(0, 0.005, 0) @ S(0.011, 0.005, 0.011)), heart)
    # The ends trail behind the shoulder, in front of the cape's shadow.
    # Position is in bind space for the grain and seams. Animate in the vertex pass.
    for j in range(2):
        t = np.linspace(0, 1, 47)[:, None]
        s = np.linspace(-1, 1, 19)[None, :]
        fl = np.sin(5.47 * t + 3.67 * s + j) + 0.48 * np.cos(9 * s - 5.3 * t + 0.57 * j)
        x = -0.139 - 0.11 * np.sqrt(t) - breeze * t * t - 0.027 * s + 0.02 * fl
        y = h - 0.024 - (length - j * 0.22) * t + 0.025 * s + 0.012 * fl
        z = 0.059 - 0.108 * j + 0.079 * s + 0.031 * np.sin(5 * t + 1.69 * j) + 0.007 * fl
        p = np.stack([x, y, z], axis=2)
        mesh = Shape(p, gridcols(len(s[0]), len(t)))
        tag = actor.material(107, color, rough=0.65, wear=0.236, arg=h)
        trunk(actor, mesh, tag)
        for i in [0, -1]:
            edge(actor, p[:, i], 0.0024, actor.material(107, piping, 0.23, 0.55, wear=0.169, arg=h))
