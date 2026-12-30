"""Walking Still • the clothing carried out of the tide.

The two travellers wear their own emblem on differently cut shawls.
Bias folds run from the throat down to each pin. The cuff, the neck
and the bottom of the shirt fold back into themselves, including at repose.
"""

from math import cos, sin, tau, pi

import numpy as np

from monument.geometry import Shape, gridcols, ribbon, join, drum, ball, rim
from monument.space import I, T, S, X, Y, Z, unit, v
from walker_cloth import dressed, trunk, edge, loop, weights
from walker_tailor import layers
from walker_form import ARM, FOREARM, SHIN, COLLAR, CHEST, SPINE, OTHER, side, ramp, along
from walker_gear import Fittings, basis
from walker_mesh import rings, strands
from walker_face import face


def border(actor, path, material, depth=0.00194, closed=True):
    edge(actor, path, depth, material, closed)


def stitch(actor, path, surface, r=0.00081, closed=True):
    """Short, evenly spaced running stitches. Group into a single draw."""
    q = np.concatenate([path, path[:1]]) if closed else path
    distance = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    cuts = max(6, round(distance[-1] / 0.0081))
    u = np.linspace(0, distance[-1], cuts, endpoint=False)
    t = u[:, None] + np.linspace(0, 0.61 * distance[-1] / cuts, 4)[None, :]
    rows = np.stack([np.interp(t, distance, c) for c in q.T], axis=2)
    arc = np.sin(np.linspace(0, pi, 4))
    normal = unit(rows * v([1.0, 0.0, 1.0]))
    rows += normal * (0.00067 + 0.00089 * arc)[None, :, None]
    radius = np.broadcast_to(r * (0.56 + 0.44 * arc), rows.shape[:2])
    trunk(actor, strands(rows, radius, 4), surface)


def brooch(actor, mark, outward, scale=1.0):
    """Two low hills and a sun. Enamel recessed between the raised wires."""
    frame = basis(mark + 0.0113 * outward, outward, [0, 1, 0]) @ S(scale)
    if actor.woman:
        from walker_nacre import clasp

        clasp(actor, frame)
        return

    def m(*args, **kwargs):
        return actor.material(*args, **kwargs, arg=3 if actor.woman else 2, opt=float(mark[2]))

    bronze = m(109, "b47a3e", 0.876, 0.326, wear=0.131)
    shadow = m(109, "573c2b", 0.829, 0.446, wear=0.237)
    leaf = m(109, "e2bb79", 0.741, 0.274, wear=0.139)
    enamel = m(109, "215962" if actor.woman else "1a3745", 0.381, 0.207, wear=0.11)
    amber = m(109, "b95427", 0.27, 0.214, wear=0.081)
    g = Fittings(actor, CHEST, frame)
    g.disk((0, -0.008, 0), 0.008, 0.016, shadow, n=33)
    g.disk((0, 0, 0), 0.032, 0.006, shadow, n=61)
    g.disk((0, 0.003, 0), 0.031, 0.003, bronze, n=61)
    g.disk((0, 0.005, 0), 0.024, 0.003, enamel, n=48)
    g.hoop((0, 0.005, 0), 0.029, 0.00146, leaf, n=63)
    g.hoop((0, 0.006, 0), 0.024, 0.00111, bronze, n=56)
    s = np.linspace(-1, 1, 31)
    h = (
        -0.008
        + 0.011 * np.exp(-(((s + 0.4) / 0.347) ** 2))
        + 0.003 * np.exp(-(((s - 0.42) / 0.193) ** 2))
    )
    g.cable(np.column_stack((s * 0.022, 0.0069 + s * 0, h)), 0.0013, leaf, 7)
    ridge = -0.012 + 0.0069 * np.exp(-(((s - 0.15) / 0.387) ** 2))
    g.cable(np.column_stack((s * 0.019, 0.0072 + s * 0, ridge)), 0.00121, bronze, 7)
    g.hoop((0.006, 0.007, 0.008), 0.0062, 0.001, leaf)
    g.mesh(ball(20, 12), amber, T(0.006, 0.007, 0.008) @ S(0.0057, 0.0038, 0.0057))
    for k in range(25):
        a = tau * k / 25
        g.stud((0.0264 * cos(a), 0.005, 0.0264 * sin(a)), 0.00106, leaf, 7)
    g.send()


def plate_seat(shawl, woman):
    """Press a shallow, curved seat into the shawl for the back of the pin.

    Adjust only crests standing proud of the seat. The folds directly
    underneath it are still gathered at the rivet. Units are metres.
    """
    row, j = (27, -15) if woman else (27, 16)
    mark = shawl[row, j].copy()
    outward = unit(v([mark[0] - 0.012, 0.067, mark[2] * 0.676]))
    tangent = np.cross(shawl[row + 2, j] - shawl[row - 2, j], shawl[row, j + 5] - shawl[row, j - 5])
    normal = unit(0.77 * outward + 0.23 * unit(tangent))
    rel = shawl - mark
    height = rel @ normal
    radius = np.linalg.norm(rel - height[:, :, None] * normal, axis=2)
    w = ramp(0.073, 0.037, radius) * ramp(0.055, 0.027, abs(height))
    limit = 0.0019 - 0.0029 * ramp(0.002, 0.059, radius)
    pressed = height - np.maximum(0.0, height - limit) * w
    pressed += (-0.00093 - pressed) * ramp(0.012, 0.002, radius) * w
    return shawl + (pressed - height)[:, :, None] * normal, mark, normal


def shawl(actor, tint, trim):
    """Pleated bias wrap with a curved neckline and turned lining."""
    woman = actor.woman
    h = actor.form.throat[1]
    u = np.linspace(0, 1, 61)[:, None]
    t = np.linspace(0, tau, 215, endpoint=False)[None, :]
    co, si = np.cos(t), np.sin(t)
    sign = -1 if woman else 1
    # Cut the top like a rolled collar. The two sides are drawn at different
    # heights across the shoulders. The portion between them falls freely
    # against the chest and clears the back of the raised sleeve.
    front = np.maximum(0.0, co)
    side = abs(si) ** 3
    high = h + 0.062 - 0.042 * front**2 + 0.009 * si * sign + 0.006 * np.sin(3 * t + 1.184)
    # The unpinned side sits on the shoulder and runs high beneath
    # the nape even when the head turns toward the other traveller.
    high += 0.0094 * ramp(0.421, 0.954, -si * sign)
    low = h - 0.042 - 0.097 * co * co - 0.043 * co + 0.057 * si + 0.008 * np.sin(3 * t + 0.18)
    if woman:
        low = h - 0.026 - 0.081 * co * co - 0.026 * co - 0.065 * si + 0.009 * np.cos(3 * t - 0.26)
    # Let the brooch side drape over the hollow above the arm. It
    # gathers below the clasp when the hand comes up, in walker_geo.
    shoulder = ramp(0.43, 0.92, si * sign)
    low -= (0.054 if woman else 0.042) * shoulder
    y = low + (high - low) * u
    # Gather a little slack over the free shoulder. The wrap must
    # cover the shoulder seam even from low, sea-facing angles.
    free = ramp(0.31, 0.91, -si * sign)
    arch = (0.055 - 0.021 * shoulder) * side * np.sin(pi * u) ** 1.17
    arch += 0.013 * free * side * ramp(0.56, 0.143, u)
    y += arch + 0.0046 * np.sin(4 * t + 3.13 * u - 0.7 * si) * (0.73 + 0.24 * np.cos(t * 2))
    peak = np.cos(t - 0.619 * sign)
    groove = np.sin(13.81 * u + 1.71 * si + 0.91 * co + 2.17 * np.sin(t + u))
    rim0 = np.sin(26.63 * u - 1.771 * co + si)
    ripples = 0.00681 * groove + 0.00248 * rim0 + 0.00191 * np.sin(35 * u + 2 * t)
    gathers = 0.0031 * np.sin(t * 8.0 + 1.71 * u) + 0.00191 * np.sin(t * 14.1 + 4.0 * u)
    drape = ramp(h + 0.048, h - 0.051, y)
    ease = ramp(0.977, 0.173, u)
    x_radius = 0.079 + 0.088 * drape + 0.019 * ease + 0.008 * np.sin(pi * u)
    z_radius = 0.093 + 0.089 * drape + 0.044 * ease + 0.011 * np.sin(pi * u)
    # Over the thickest part of the deltoid the top of the wrap describes
    # a smooth arch instead of passing through the sleeve.
    sweep = 0.091 + (0.162 + 0.031 * free) * (1.0 - u) + 0.026 * np.sin(pi * u)
    z_radius += (sweep - z_radius) * ramp(0.44, 0.94, abs(si))
    if woman:
        x_radius += 0.003
        z_radius *= 0.929
    # A raised return on the back of the collar wraps around the nape.
    # The upper shirt falls away underneath it on the bias.
    nape = ramp(0.05, 0.81, -co)
    x_radius += (0.019 + 0.039 * ramp(0.387, 0.93, u)) * nape
    z_radius += (0.014 + 0.012 * ramp(0.41, 0.84, u)) * nape
    wave = (ripples + gathers) * (0.53 + 0.47 * ramp(0.68, 0.95, peak))
    x = 0.015 + 0.004 * si + (x_radius + wave) * np.sign(co) * abs(co) ** 0.754
    z = (z_radius + wave) * np.sign(si) * abs(si) ** 0.827
    q = np.stack([x, y, z], axis=2)
    q, mark, normal = plate_seat(q, woman)
    with actor.pinned(mark):
        wrap(actor, tint, trim, q, mark, normal, t)
    tails(actor, tint, trim)


def wrap(actor, tint, trim, q, mark, normal, t):
    woman = actor.woman
    h = actor.form.throat[1]
    co, si = np.cos(t), np.sin(t)
    u = np.linspace(0, 1, len(q))[:, None]
    code = 3 if woman else 2
    m = actor.material
    main = m(105, tint, rough=0.676, wear=0.153, arg=code, opt=2)
    seam = m(108, trim, 0.263, 0.563, wear=0.163, arg=code, opt=1)
    under = m(105, "053e51" if woman else "1b3341", rough=0.73, wear=0.116, arg=code, opt=1)
    stitch_color = m(
        108, "e2b669" if woman else "c3c4b5", 0.232, 0.559, wear=0.112, arg=code, opt=1
    )
    trunk(actor, rings(q, 0.742 + 0.258 * u), main)
    # Fold the upper edge into a moderately low shadowed neckline. There is
    # no line of sight down the gap between the cowl and a moving shoulder.
    top = q[-1]
    back = v([0.017, h + 0.018, 0]) + (top - v([0.017, h + 0.018, 0])) * v([0.46, 0.11, 0.473])
    k = np.linspace(0, 1, 13)[:, None, None]
    sleeve = top + (back - top) * k
    sleeve[:, :, 1] += 0.0081 * np.sin(k[:, :, 0] * pi)
    trunk(actor, rings(sleeve, ao=1.0 - 0.411 * k[:, :, 0]), under)
    lower = q[0]
    fold = lower * v([0.836, 1.0, 0.817]) + v([0.0, 0.023, 0.0])
    lining = lower + (fold - lower) * k
    lining[:, :, 1] -= 0.0046 * np.sin(pi * k[:, :, 0])
    trunk(actor, rings(lining, ao=0.793 - 0.331 * k[:, :, 0], flip=False), under)
    for i, r in [(0, 0.003), (5, 0.0011), (-1, 0.0024), (-4, 0.00121)]:
        border(actor, q[i], seam, r)
    stitch(actor, q[2], stitch_color, 0.00076)
    stitch(actor, q[-3], stitch_color, 0.00073)
    brooch(actor, mark, normal, 0.836 if woman else 1.0)
    # An undercollar of linen closes the gap between the cowl and neck,
    # including when she raises her hand above her brow.
    w = np.linspace(0, 1, 18)[:, None]
    r = 0.050 + 0.065 * (1.0 - w) ** 1.32 + 0.0031 * np.sin(11 * w + 4 * si)
    low = h - 0.048
    y0 = low + 0.067 * w + 0.006 * si - 0.014 * co + 0.0032 * np.sin(2 * t + 0.832)
    inner = np.stack(
        (0.015 + (r + 0.033 * (1.0 - w)) * co, y0, (r + 0.053 * (1.0 - w)) * si), axis=2
    )
    trunk(actor, rings(inner), under)


def tails(actor, tint, trim):
    h = actor.form.throat[1]
    woman = actor.woman
    length = 0.846 if woman else 0.657
    breeze = 0.271 if woman else 0.187
    for j in range(2):
        t = np.linspace(0, 1, 62)[:, None]
        s = np.linspace(-1, 1, 31)[None, :]
        fl = np.sin(5.47 * t + 3.67 * s + j) + 0.48 * np.cos(9 * s - 5.3 * t + 0.57 * j)
        x = -0.119 - 0.109 * np.sqrt(t) - breeze * t * t - 0.024 * s + 0.016 * fl
        y = h - 0.014 - (length - j * 0.181) * t + 0.023 * s + 0.012 * fl + 0.007 * s * s
        z = 0.059 - 0.108 * j + 0.081 * s + 0.031 * np.sin(5 * t + 1.69 * j) + 0.007 * fl
        # Continue behind the wrap, emerging only underneath the hem.
        hang = 1.0 - ramp(0.033, 0.24, t)
        x += 0.073 * hang
        z *= 1.0 - 0.283 * hang
        p = np.stack([x, y, z], axis=2)
        mesh = Shape(p, gridcols(len(s[0]), len(t)))
        tag = actor.material(107, tint, rough=0.66, wear=0.167, arg=h, opt=2)
        trunk(actor, mesh, tag)
        seam = actor.material(107, trim, 0.241, 0.54, wear=0.127, arg=h, opt=1)
        for i in [0, -1]:
            edge(actor, p[:, i], 0.0023, seam)
        for i in [-2, -4]:
            edge(actor, p[i], 0.0017, seam)
        rng = np.random.default_rng(9073 + j)
        q = p[-1]
        roots = q[rng.integers(len(q), size=95)]
        u = np.linspace(0, 1, 5)[None, :]
        depth = rng.uniform(0.013, 0.052, (len(roots), 1))
        path = roots[:, None] + v([-0.341, -0.8, 0.0]) * (depth * u)[:, :, None]
        path[:, :, 2] += 0.0031 * np.sin(2.17 * u + 74 * roots[:, 2:3])
        radius = rng.uniform(0.00046, 0.00137, (len(roots), 1)) * (1.027 - u) ** 0.497
        trunk(actor, strands(path, radius, 3), seam)


def shirt(actor, tint, trim):
    """Soft gathered sleeves and longer panels, with a twice-bound edge."""
    from walker_sleeve import yoke

    woman = actor.woman
    h = actor.form.throat[1]
    m = actor.material
    cloth = m(105, tint, rough=0.711, wear=0.171, arg=1, opt=1)
    border0 = m(105, trim, rough=0.633, wear=0.154, arg=1, opt=1)
    needle = m(108, "95663f" if woman else "8a7057", 0.094, 0.521, wear=0.116)
    t = np.linspace(0, tau, 233, endpoint=False)[None, :]
    u = np.linspace(0, 1, 102)[:, None]
    co, si = np.cos(t), np.sin(t)
    y = (
        0.913
        + (h + 0.018 - 0.043 * ramp(0.15, 0.83, -co) - 0.913) * u
        + 0.00351 * np.sin(5 * t + 6 * u)
    )
    # Carry the back yoke above the lower edge of the neck facing when
    # it rises with the arm. Keep the existing turn at the front placket.
    nape = ramp(0.073, 0.56, -co)
    if woman:
        y += 0.023 * nape * ramp(0.644, 1.0, u)
    level = [0.89, 0.94, 1.016, 1.126, 1.202, 1.276, 1.323, 1.37]
    if woman:
        cx = np.interp(y, level, [0.014, 0.028, 0.034, 0.037, 0.026, 0.021, 0.018, 0.016])
        xr = np.interp(y, level, [0.137, 0.126, 0.118, 0.138, 0.151, 0.141, 0.096, 0.071])
        zr = np.interp(y, level, [0.163, 0.153, 0.144, 0.158, 0.166, 0.163, 0.119, 0.082])
    else:
        cx = np.interp(y, level, [0.015, 0.021, 0.023, 0.022, 0.017, 0.013, 0.012, 0.014])
        xr = np.interp(y, level, [0.156, 0.151, 0.14, 0.151, 0.162, 0.157, 0.132, 0.096])
        zr = np.interp(y, level, [0.201, 0.196, 0.183, 0.193, 0.195, 0.194, 0.169, 0.104])
    # A bias-cut panel pulls across the ribs from each sleeve, with
    # quieter ripples where the folds tuck into the sash.
    warp = 13.0 * t + 1.6 * u + 0.67 * np.sin(3 * t - 0.52) + 0.76 * np.sin(8.13 * u + 2 * t)
    gather = np.sin(warp) + 0.48 * np.sin(21 * t + 0.43 * np.sin(8 * u - 3 * t) + 6 * u)
    crease = np.cos(19.2 * u + 1.86 * np.sin(3 * t) + 0.56 * gather) + 0.35 * np.cos(41 * u + 4 * t)
    slack = np.sin(38.0 * u + 4.71 * si + 0.67 * np.cos(2 * t - 7.11 * u))
    weight = 0.5 + 0.5 * np.cos(3 * t - 1.6)
    rip = 0.0023 * gather + 0.0041 * crease * (1.0 - ramp(0.213, 0.91, u))
    rip += 0.0031 * slack * (0.3 + 0.7 * weight) * ramp(0.701, 0.357, u)
    rip += 0.0033 * np.sin(26 * u - 3.0 * si + 1.67 * np.cos(t + 7.0 * u)) * si**2
    rip += 0.0035 * np.cos(44.2 * u + 2.7 * np.sin(3 * t) + 0.9 * gather) * ramp(0.246, 0.08, u)
    rip += 0.0073 * np.exp(-(((y - 0.987) / 0.032) ** 2)) * (0.61 + abs(si) * 0.35)
    x = cx + (xr + rip) * np.sign(co) * abs(co) ** 0.777
    z = (zr + rip) * np.sign(si) * abs(si) ** 0.793
    fitted = ramp(h - 0.073, h + 0.014, y)
    x = 0.009 + (x - 0.009) * (1.0 - 0.209 * fitted)
    z *= 1.0 - 0.166 * fitted
    if woman:
        return_fold = nape * ramp(h - 0.126, h - 0.054, y) * ramp(h + 0.023, h - 0.023, y)
        x += return_fold * (0.015 + 0.154 * co - x)
        z += return_fold * (0.175 * si - z)
    panel = np.stack((x, y, z), axis=2)
    yoke(actor, panel, t, cloth)
    mid = int(15 if woman else 3)
    for i in [mid, mid + 1]:
        border(actor, panel[:, i], border0, 0.0029, False)
    stitch(actor, panel[:, mid + 2], needle, 0.00094, False)


def sleeves(actor, tint, edge_tint):
    from walker_sleeve import fit

    # Submit the cap controls after the main bone bank and drapery.
    actor.mount(lambda: fit(actor, tint, edge_tint))


def outfit(actor):
    woman = actor.woman
    shirt0 = "e9eee2" if woman else "d3c09d"
    shade = "357886" if woman else "8d754f"
    hose = "285560" if woman else "35455b"
    dressed(actor, shirt0, hose, bulky=0.787, skirt_hem=0.779, under_shirt=True)
    face(actor, "return")
    if woman:
        from walker_nacre import auricle

        auricle(actor)
    shirt(actor, shirt0, shade)
    sleeves(actor, shirt0, shade)
    layers(actor, hose, shirt0, shade)
    shawl(actor, "087f98" if woman else "24445d", "e1be73" if woman else "8babb1")
