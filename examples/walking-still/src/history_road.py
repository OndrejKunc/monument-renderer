"""The old gate and the workshop beyond it. Real voussoirs, timber and light."""

from math import pi, sin, tau
from pathlib import Path

import numpy as np
from monument.geometry import (
    Shape,
    arch,
    ball,
    cube,
    drum,
    lathe,
    mat,
    rim,
    solid,
    surface,
)
from monument.space import I, S, T, X, Y, Z, bar, series, v

from history_craft import (
    bead,
    black,
    bronze,
    carrara,
    ebony,
    gilt,
    motes,
    oak,
    patina,
    paving,
    plaster,
    scree,
    shard,
    stone,
    stone_course,
    taper,
    terra,
    timber,
    tint,
    wood,
)
from history_craft import palms as dates

sand = stone("c4a06b")
limestone = stone("e5c193")
earth = stone("977145")
whitewash = plaster("dfc08a")
honey = mat("cf843e", 0.027, 0.612, 1.37, 0.17, 203)
grey = stone("817972", 0.82)
blue = stone("554e48", 0.871)
shell = stone("c4b8ac", 0.73)
cream = carrara("ded9cd")
marble_block = carrara("bcb3a6")


def round_gate(s, x, z, r, spring, thick, depth, surface0):
    """The keystone projects farther than its neighbours."""
    with s.scope(T(x, 0, z)):
        n = 21
        wedge = arch(r, r + thick, depth, 0.006, pi / n - 0.006, 3)
        mats = v([Z(i * pi / n) for i in range(n)])
        mats[n // 2] = mats[n // 2] @ S(1.04, 1.043, 1.13)
        s.add(
            wedge,
            T(y=spring) @ mats,
            tint(surface0, np.random.default_rng(413).uniform(0.73, 1.12, n)),
        )
        for rr, width, step, wall in (
            (r - 0.074, 0.079, 0.049, earth),
            (r + thick, 0.104, 0.019, limestone),
            (r + thick + 0.116, 0.046, 0.039, earth),
        ):
            s.add(arch(rr, rr + width, depth + step * 2, n=41), T(y=spring), wall)
        for side in (-1, 1):
            count = round(spring / 0.37)
            dy = spring / count
            for i in range(count):
                s.box(
                    (side * (r + thick * 0.5), (i + 0.5) * dy, 0.0),
                    (thick + 0.112, dy - 0.007, depth),
                    surface0 if i % 2 else tint(surface0, 0.86),
                    0.026,
                )
            s.box(
                (side * (r + 0.5 * thick), spring, 0.0),
                (thick + 0.48, 0.19, depth + 0.34),
                earth,
                0.019,
            )
            s.box(
                (side * (r + 0.5 * thick), spring + 0.17, 0.0),
                (thick + 0.31, 0.154, depth + 0.27),
                limestone,
                0.018,
            )
            s.box(
                (side * (r + 0.5 * thick), 0.226, 0.0),
                (thick + 0.31, 0.557, depth + 0.18),
                earth,
                0.013,
            )


def city_wall(s):
    from history_gateway import GATE, SPAN, WALL, gateway

    # Three terraces climbing to the ancient town, with individual mortar joints,
    # walkable steps, beams, shutters, upper galleries and cisterns.
    rng = np.random.default_rng(474)
    for i in range(4):
        z = -1.93 - 0.601 * i
        stone_course(s, (3.0, 0.078 + 0.17 * i, z), 32.0, 0.607, 0.192, sand, 0.713, seed=182 + i)
    for j in range(-2, 3):
        round_gate(s, GATE + j * SPAN, WALL, 1.681, 2.88, 0.563, 1.34, limestone)
    gateway(s)
    with s.scope(T(0.0, 0.0, -8.19)):
        for y in range(10):
            stone_course(
                s,
                (0.0, 5.19 + 0.392 * y, 0.0),
                24.0,
                1.372,
                0.387,
                sand if y not in (0, 1, 7) else earth,
                0.931,
                seed=142 + y,
            )
        for x in np.arange(-12.0, 12.1, 0.69):
            s.box((x, 8.949, 0.167), (0.46, 0.591, 0.788), sand, 0.016)
            s.box((x, 9.24, 0.148), (0.502, 0.096, 0.841), limestone, 0.009)
        for x in np.arange(-11.63, 11.4, 2.034):
            s.box((x, 6.627, 0.689), (0.471, 1.33, 0.16), black, 0.014)
            for dx in (-0.127, 0.0, 0.127):
                s.box((x + dx, 6.667, 0.787), (0.037, 1.337, 0.057), wood, 0.0)
            s.box((x, 6.014, 0.834), (0.696, 0.146, 0.551), terra, 0.016)
            s.box((x, 7.36, 0.833), (0.756, 0.19, 0.433), limestone, 0.01)
    for i in range(31):
        x, z = rng.uniform(-24.0, 15.0), rng.uniform(-28.0, -11.0)
        height = rng.uniform(3.43, 9.69)
        width = rng.uniform(1.978, 4.74)
        if z > -16.8 and abs(x) < 4.816:
            x -= 9.17
        with s.scope(T(x, 0.0, z) @ Y(rng.uniform(-0.43, 0.37))):
            s.box((0.0, height * 0.5, 0.0), (width, height, 3.91), whitewash, 0.009)
            s.box((0.0, height - 0.071, 0.0), (width + 0.19, 0.279, 4.12), earth, 0.01)
            s.box((0.0, height + 0.123, 0.0), (width - 0.11, 0.287, 3.91), limestone, 0.009)
            for dx in (-0.27, 0.0, 0.27):
                for y in (height * 0.47, height - 0.91):
                    s.box((width * dx, y, 1.998), (0.292, 0.577, 0.167), black, 0.0)
                s.box((width * dx, height - 0.27, 2.0), (0.068, 0.091, 0.441), ebony, 0.0)
            if i % 3 == 0:
                bead(
                    s,
                    (0.0, height + 0.23, 0.0),
                    (width * 0.417, width * 0.386, width * 0.424),
                    plaster("bea063"),
                    detail=9,
                )


def shadecloth(s):
    # A catenary awning. The seams are in the warp and weft of the fabric.
    for i, (x, y, z, w, stretch, color) in enumerate(
        (
            (-4.221, 4.221, -6.69, 3.67, 2.44, "873624"),
            (-2.391, 4.757, -6.96, 2.443, 2.8, "c18d59"),
            (6.413, 4.589, -6.67, 3.681, 2.39, "97341e"),
            (10.62, 3.954, -5.7, 2.728, 2.59, "285159"),
        )
    ):
        with s.scope(T(x, y, z)):
            t, u = np.meshgrid(np.linspace(0, 1, 22), np.linspace(-0.5, 0.5, 39), indexing="ij")
            q = t * (1.0 - t)
            height = (
                -0.641 * t
                - 1.11 * q
                - 0.143 * (1.0 - 4 * u * u)
                + 0.033 * np.sin(61.52 * u + t * 4.0)
            )
            awning = surface(u * w, height, stretch * t)
            s.add(awning, I, mat(color, 0.014, 0.672, wear=0.31, kind=223, p1=i))
            corners = []
            for sign in (-1, 1):
                anchor = (w * 0.5 * sign, -0.651, stretch)
                s.link((w * 0.5 * sign, -y, stretch), anchor, 0.037, oak, n=7)
                s.link((w * 0.5 * sign, 0.14, 0.0), anchor, 0.016, oak, n=6)
                corners.append(anchor)
            s.link(*corners, 0.027, wood, n=6)
            for dx in (-0.314, 0.311):
                s.link((dx * w, -0.672, stretch), (dx * w, -1.051, stretch), 0.012, ebony, n=5)
                s.add(taper(0.117, 0.086, 8), T(dx * w, -1.12, stretch) @ S(1.0, 0.217, 1.0), honey)
                s.add(drum(8, 0), T(dx * w, -1.251, stretch) @ S(0.118, 0.053, 0.12), patina)


def worshippers(s):
    from history_gate import audience

    audience(s)


def palm_road(s):
    rng = np.random.default_rng(158)
    paving(s, sand, (-8.0, 17.0), (-6.0, 7.0), seed=573)
    s.box((0.0, -0.482, -18.0), (92.0, 0.767, 29.0), earth, 0.0)
    # Broad bands lie just outside the walker's actual contacts. The final low
    # camera looks across the fibres towards the first row of sandals.
    from history_gate import carpet

    carpet(s)
    leaf = Shape(
        [[-0.047, 0.0, 0.0], [0.0, 0.008, -0.011], [0.0, 0.014, 0.014], [0.054, 0.003, 0.0]],
        [0, 1, 2, 1, 2, 3],
    )
    poses = series(
        np.column_stack(
            (rng.uniform(-2.0, 10.0, 911), np.full(911, 0.002), rng.uniform(-1.74, 1.31, 911))
        ),
        rng.uniform(0.21, 1.056, 911),
        rng.uniform(0.0, tau, 911),
    )
    s.add(leaf, poses, tint(mat("ad802e", 0.076, 0.65, wear=0.24), rng.uniform(0.53, 1.31, 911)))
    scree(s, lambda x, z: x * 0.0 - 0.007, sand, 762, 2316, 0.034, (-5.0, 13.0), (-1.7, 1.3))


def palms(s):
    palm_road(s)
    city_wall(s)
    worshippers(s)
    shadecloth(s)
    dates(
        s,
        [
            (-4.91, 0.37, -3.27, 3.68),
            (-1.334, 0.42, -3.66, 4.41),
            (4.382, 0.57, -3.96, 3.988),
            (8.223, 0.35, -3.271, 4.986),
            (9.351, 0.0, -1.981, 3.84),
            (13.447, 0.05, -2.531, 4.11),
        ],
        771,
    )
    dates(
        s,
        [
            (x, 0.0, -11.3, 6.71 + sin(x * 0.76))
            for x in np.arange(-15.0, 13.0, 2.81)
            if abs(x) > 2.57
        ],
        859,
        True,
    )
    # Tall sides of the gateway carry us into stone.
    with s.scope(T(9.697, -0.021, 0.0) @ Y(pi / 2)):
        round_gate(s, 0.0, 0.0, 1.437, 2.88, 0.66, 1.367, limestone)
    motes(s, 1136, 923, "edba72", (0.003, 0.011), (16.0, 6.0, 11.0), (-0.78, -0.217, 0.0), 0.067)


def carved_hand():
    """Let the index finger extend while curling the other three stone fingers.
    Bend along an arc of constant length and rotate each normal section about
    that arc. The webbing and the thenar eminence stay continuous.
    """
    with np.load(Path(__file__).resolve().parents[1] / "assets/history/hand.npz") as data:
        points = data["male_pos"].astype("f") / 16000.0
        tri = data["male_tri"].astype(np.uint32)
    x, y, z = points.T

    def ease(a, b, t):
        u = np.clip((t - a) / (b - a), 0.0, 1.0)
        return u * u * (3.0 - 2.0 * u)

    # In the source the palm is cambered. Centre it on the broad wrist
    # without flattening the tendons crossing into the fingers.
    z -= 0.228 - 0.12 * ease(-0.61, 0.39, y) + 0.087 * ease(0.738, 1.08, y)
    # Work in the straight hand so the carved flexion lines turn around
    # the phalanges with the rest of the stone. The neighbouring pads
    # rise slightly where the chisel left a shallow, rounded valley.
    relief = np.zeros_like(y)
    recess = np.zeros_like(y)

    def channel(t, distance, width, depth):
        reach = ease(0.0, 0.179, t) * ease(1.0, 0.731, t)
        valley = (distance / width) ** 2
        inside = np.exp(-valley)
        relief[:] += depth * reach * (0.32 * np.exp(-0.204 * valley) - 1.31 * inside)
        recess[:] += reach * np.exp(-0.67 * valley) * (depth / 0.014)

    # Radial curve around the base of the thumb, then both transverse
    # arcs, which diverge at the fork near the index metacarpal.
    u = (0.109 - y) / 0.587
    channel(u, x + 0.33 - 0.629 * u + 0.353 * u * u, 0.019, 0.0143)
    u = (x + 0.409) / 0.743
    channel(u, y - 0.051 + u * (0.078 + 0.219 * u), 0.0177, 0.0128)
    u = (x + 0.239) / 0.673
    channel(u, y - 0.217 + u * (0.319 - 0.134 * u), 0.019, 0.0148)
    for knuckle, height, radius in (
        (-0.348, 0.666, 0.09),
        (-0.102, 0.736, 0.087),
        (0.159, 0.699, 0.083),
        (0.438, 0.579, 0.076),
    ):
        u = 0.5 + (x - knuckle) / (radius * 1.87)
        fold = y - height - 0.068 * (u - 0.5) ** 2
        channel(u, fold, 0.013, 0.0105)
        channel(u, fold - 0.037, 0.011, 0.0065)
    palm = ease(-0.113, -0.033, z)
    z += palm * 0.734 * relief
    thumb = ease(-0.322 - 0.247 * y, -0.473 - 0.293 * y, x) * ease(-0.3, 0.14, y)
    out = points.copy()
    a = ease(-0.264, -0.161, x)
    b = ease(0.0, 0.074, x)
    c = ease(0.291, 0.41, x)
    guide = np.linspace(-1.68, 1.29, 1801)
    ds = guide[1] - guide[0]
    for i, weight in enumerate((1.0 - a, a - b, b - c, c)):
        phase = (0.321, 0.384, 0.42, 0.399)[i]
        knuckle = (0.687, 0.784, 0.733, 0.636)[i]
        flex = (0.02, 0.37, 0.63, 0.914)[i]
        tip = (0.052, 0.178, 0.517, 0.63)[i]
        tilt = flex * ease(phase - 0.118, phase + 0.131, guide) + tip * ease(
            knuckle - 0.097, knuckle + 0.117, guide
        )
        theta = np.interp(y, guide, tilt)
        curve_y = np.interp(y, guide, np.cumsum(np.cos(tilt) - 1.0) * ds)
        curve_z = np.interp(y, guide, np.cumsum(np.sin(tilt)) * ds)
        w = weight * (1.0 - thumb)
        out[:, 1] += w * (curve_y - z * np.sin(theta))
        out[:, 2] += w * (curve_z + z * (np.cos(theta) - 1.0))
        out[:, 0] += w * ease(0.299, 0.919, y) * (-0.044 + 0.024 * i)
    out[:, 0] -= 0.079 * thumb
    mesh = Shape(out, tri)
    # Ambient colour deepens the cups of the thumb and valley of the palm.
    cavity = ease(0.17, -0.16, z) * ease(-0.71, -0.34, y) * (1.0 - ease(0.171, 0.49, y))
    mesh.data[:, 8] = 0.979 - 0.22 * cavity - 0.147 * (1.0 - ease(-1.54, -1.03, y))
    mesh.data[:, 8] -= 0.117 * palm * np.minimum(recess, 1.0)
    return mesh


def lancet(w, height, band, depth):
    """Two tangent arcs meeting in a Gothic point, with full depth returns."""

    def contour(d):
        t = np.linspace(0.0, pi / 3, 23)
        right = np.column_stack(
            ((w + d) * (2.0 * np.cos(t) - 1.0), (w + d) * 2.0 * np.sin(t) + height)
        )
        path = np.vstack(([w + d, 0.0], right))
        return np.concatenate((path, path[-2::-1] * [-1.0, 1.0]))

    return solid(np.concatenate((contour(band), contour(0.0)[::-1])), depth)


def columns(s, m, h):
    shaft = lathe(
        [
            (0.741, 0),
            (0.741, 0.301),
            (0.703, 0.363),
            (0.687, 0.461),
            (0.454, 0.57),
            (0.446, 0.739),
            (0.437, h - 0.59),
            (0.483, h - 0.414),
            (0.597, h - 0.37),
            (0.649, h - 0.18),
            (0.664, h),
        ],
        22,
    )
    s.add(shaft, m, grey)
    for k in range(8):
        bundle = m @ Y(k * pi * 0.25) @ T(z=0.464)
        s.add(drum(10, 0), bundle @ T(y=h * 0.5) @ S(0.11, h, 0.11), shell)
        for y in (0.491, h - 0.431):
            s.add(drum(10, 0), bundle @ T(y=y) @ S(0.137, 0.133, 0.137), grey)
    for y, r, tall, stone0 in (
        (0.432, 0.737, 0.119, shell),
        (0.668, 0.62, 0.113, blue),
        (h - 0.639, 0.612, 0.133, blue),
        (h - 0.474, 0.674, 0.143, shell),
        (h - 0.166, 0.747, 0.189, shell),
        (h - 0.084, 0.787, 0.083, grey),
    ):
        s.add(drum(21, 0), m @ T(y=y) @ S(r, tall, r), stone0)


def wheel_window(s, radius):
    """A twelve-petal rose. Nested arches cast real shadows onto the glass."""
    with s.scope(S(radius)):
        s.add(
            drum(96, 0.0),
            T(z=-0.059) @ X(pi / 2) @ S(1.0, 0.049, 1.0),
            mat("d58332", 0.027, 0.417, wear=0.02, kind=224),
        )
        for r, depth, width, stone0 in (
            (1.0, 0.097, 0.094, shell),
            (1.087, 0.069, 0.056, grey),
            (0.947, 0.131, 0.034, cream),
            (0.711, 0.049, 0.024, blue),
            (0.277, 0.063, 0.029, shell),
            (0.239, 0.081, 0.017, gilt),
            (0.109, 0.041, 0.013, grey),
        ):
            s.add(rim(width / r, 64, 7), T(z=depth) @ X(pi / 2) @ S(r), stone0)
        rays = v([Z(i * tau / 12) for i in range(12)])
        centers = rays @ T(y=0.531, z=0.069)
        s.add(rim(0.093, 24, 5), centers @ X(pi / 2) @ S(0.127, 0.147, 0.219), shell)
        s.add(
            rim(0.129, 16, 5),
            rays @ T(y=0.839, z=0.071) @ X(pi / 2) @ S(0.078, 0.074, 0.081),
            cream,
        )
        s.add(
            rim(0.123, 20, 5),
            rays @ Z(pi / 12) @ T(y=0.787, z=0.063) @ X(pi / 2) @ S(0.127, 0.116, 0.127),
            shell,
        )
        s.add(
            cube(0.064, 1), rays @ Z(pi / 12) @ T(y=0.494, z=0.071) @ S(0.031, 0.431, 0.047), cream
        )
        s.add(cube(0.071, 1), rays @ T(y=0.192, z=0.061) @ S(0.014, 0.162, 0.061), gilt)
        s.add(ball(9, 5), rays @ T(y=0.29, z=0.074) @ S(0.032), grey)


def choir(s):
    # The long wall is perforated. Windows, jambs, the air between the ribs
    # and the reverse faces of the glass remain readable from the crane.
    with s.scope(T(0.0, 0.0, -15.73)):
        bays = v([T(x, 0.0, 0.0) for x in (-11.71, -3.873, 3.963, 11.799)])
        columns(s, bays @ T(x=-3.91), 6.411)
        for off, band, depth, m in (
            (0.0, 0.22, 0.93, shell),
            (0.215, 0.12, 1.09, blue),
            (0.326, 0.169, 1.23, shell),
            (0.483, 0.18, 1.14, grey),
        ):
            s.add(lancet(3.374 + off, 6.411, band, depth), bays, m)
        # Rose in the upper centre of every bay. Below, tall lancets with small
        # clustered trefoils and amber shafts between the pilasters.
        for x in (-11.71, -3.873, 3.963, 11.799):
            with s.scope(T(x, 6.942, -0.328)):
                wheel_window(s, 2.273)
        for i in range(5):
            roots = bays @ T((i - 2) * 1.136, 0.0, -0.39)
            s.add(lancet(0.493, 3.221, 0.079, 0.394), roots, grey)
            s.add(
                cube(0),
                roots @ T(y=1.963, z=-0.183) @ S(0.914, 3.997, 0.059),
                mat("b47751", 0.03, 0.49, wear=0.107, kind=225, p1=i),
            )
            s.add(rim(0.137, 16, 5), roots @ T(y=3.46, z=0.097) @ X(pi / 2.0) @ S(0.19), shell)
            for dx in (-0.174, 0.174):
                s.add(cube(0), roots @ T(dx, 1.712, 0.09) @ S(0.031, 3.417, 0.031), grey)
        s.add(cube(0), bays @ T(y=2.554, z=-1.2) @ S(7.84, 5.46, 0.8), blue)
        s.add(cube(0), bays @ T(y=4.316) @ S(6.89, 0.38, 0.55), shell)
        for z in (-8.87, -18.231):
            s.add(lancet(3.581, 7.88, 0.689, 0.86), bays @ T(z=z), blue)
    with s.scope(T(-0.16, -0.013, -8.15)):
        roots = v([T(x, 0.0, 0.0) for x in (-11.76, -4.097, 3.57, 11.231)])
        columns(s, roots, 5.87)
        bays = roots[:-1] @ T(x=3.834)
        s.add(lancet(3.487, 5.87, 0.533, 0.84), bays, grey)
        s.add(lancet(3.343, 5.87, 0.152, 1.094), bays, shell)
        s.add(lancet(3.116, 5.87, 0.201, 0.77), bays, blue)
        s.add(lancet(3.872, 5.87, 0.261, 0.47), roots @ T(z=-3.871) @ Y(pi / 2.0), grey)
    s.box((0.0, 12.41, -18.74), (68.0, 2.34, 21.0), blue, 0.0)
    # Return walls prevent a gap at the outermost bay during the travelling
    # shot. The deeper aisle falls away into a succession of dark arches.
    s.box((0.0, 6.12, -36.74), (83.0, 16.7, 1.41), blue, 0.0)
    for sign in (-1, 1):
        x = 15.87 * sign
        s.box((x, 5.791, -17.34), (1.19, 13.4, 28.0), grey, 0.01)
        line = v(
            [T(x - 0.661 * sign, 0.0, z) @ Y(sign * pi / 2) for z in (-7.81, -15.88, -23.9, -31.81)]
        )
        columns(s, line, 6.411)
        s.add(lancet(3.43, 6.411, 0.415, 0.618), line @ T(x=3.851), shell)
    s.add(
        cube(0.013, 1),
        v([T(x, 0.35, -14.91) @ S(7.84, 0.821, 1.247) for x in (-11.71, -3.873, 3.963, 11.799)]),
        shell,
    )


def scaffold(s, m, rows, levels):
    with s.scope(m):
        h = 2.187 * levels
        r = v([T(x * 1.683, 0.0, z) for x in range(rows + 1) for z in (0.0, -1.183)])
        s.add(cube(0), r @ T(y=h * 0.5) @ S(0.091, h + 0.163, 0.094), wood)
        r = v([T(i * 1.683, j * 2.187, 0.0) for i in range(rows) for j in range(levels)])
        for k in range(5):
            s.add(
                cube(0),
                r @ T(0.836, 2.14, -1.037 + k * 0.229) @ S(1.761, 0.073, 0.208),
                oak if k % 2 else wood,
            )
        for z in (0.0, -1.171):
            s.add(cube(0), r @ T(0.839, 2.081, z) @ S(1.897, 0.129, 0.117), wood)
            s.add(
                cube(0),
                r @ bar((0.0, 0.161, z + 0.049), (1.691, 2.09, z + 0.049), 0.074, 0.042),
                oak,
            )
        for y in (1.991, 2.028, 2.067, 2.104):
            s.add(drum(8, 0), r @ T(y=y) @ S(0.097, 0.024, 0.094), timber("a98152"))
        ladder = v([T(1.698 * i + 0.537, 2.187 * i, 0.31) for i in range(min(rows, levels))])
        for side in (-1, 1):
            s.add(
                cube(0),
                ladder @ bar((0.183 * side, 0.0, 0.317), (0.183 * side, 2.501, -0.364), 0.055),
                oak,
            )
        for i in range(8):
            s.add(
                drum(6, 0),
                ladder
                @ T(0.0, 0.201 + i * 0.273, 0.26 - i * 0.074)
                @ Z(pi / 2)
                @ S(0.027, 0.494, 0.027),
                wood,
            )


def workshop(s):
    """The masons' trestle, a loose length of rope, oil lamps and carving tools."""
    from history_masons import BLOCK, LAMP, toolbench

    with s.scope(BLOCK):
        s.box((-0.211, -0.681, 1.314), (0.461, 0.081, 0.441), wood, 0.017)
        s.link((-0.217, -1.013, 1.119), (-0.217, -0.709, 1.421), 0.047, oak)
    z = -3.052
    for d in (-1, 1):
        x = 2.791 + d * 0.53
        s.beam((x, 0.0, z + 0.289), (x, 0.871, z + 0.029), 0.083, 0.067, wood)
        s.beam((x, 0.0, z - 0.298), (x, 0.871, z - 0.026), 0.083, 0.067, wood)
        s.beam((x, 0.45, z - 0.267), (x, 0.45, z + 0.267), 0.087, 0.079, oak)
    for k in (-1, 0, 1):
        s.box((2.791, 0.869, z + k * 0.17), (1.57, 0.097, 0.164), oak, 0.009)
    toolbench(s, z)
    for k in range(7):
        s.add(
            rim(0.093, 28, 5),
            T(3.601 + 0.014 * sin(k), 0.073 + k * 0.039, z + 0.053 * k)
            @ X(0.047 * sin(k))
            @ S(0.269),
            timber("936741"),
        )
    lamps = [
        (-3.287, 1.029, -2.788),
        (2.921, 0.924, -2.986),
        (6.641, 1.029, -3.38),
        LAMP,
    ]
    roots = series(lamps)
    s.add(
        lathe([(0.069, 0.0), (0.116, 0.051), (0.126, 0.096), (0.073, 0.123), (0.046, 0.137)], 16),
        roots,
        bronze("b56932"),
    )
    s.add(
        lathe([(0.027, 0.0), (0.044, 0.064), (0.011, 0.194), (0.0, 0.269)], 8),
        roots @ T(y=0.111),
        mat("f98421", 0.01, 0.57, 9.42, 0.09, 218),
    )


def marble(s):
    from history_masons import BLOCK, STONE, TABLE, crew

    paving(s, grey, x=(-11.0, 17.0), z=(-14.0, 7.0), seed=814, size=0.931)
    s.box((0.0, -0.327, -23.61), (61.0, 0.61, 23.0), grey, 0.0)
    choir(s)
    bays = (
        T(-5.96, 0.0, -5.24) @ Y(0.127),
        T(7.257, 0.0, -6.76) @ Y(-0.46),
        T(-3.33, 0.0, -11.33) @ Y(0.237),
    )
    for i, bay in enumerate(bays):
        scaffold(s, bay, 4 if i == 1 else 3, 5 if i == 1 else 4)
    workshop(s)
    # The wrist is still attached to its quarried block. A second upright
    # stone supports the extended hand from below.
    center = T(2.571, 3.113, -4.476)
    s.add(carved_hand(), center @ X(-0.22) @ Y(-0.097) @ Z(-1.136) @ S(2.316), cream)
    s.add(cube(0.025, 2), BLOCK @ S(2.593, 2.734, 2.291), marble_block)
    s.box((0.0, 1.514, -4.073), (1.724, 3.016, 1.916), marble_block, 0.037, Y(0.173))
    s.box((2.196, 1.274, -4.67), (1.413, 2.69, 1.223), shell, 0.019)
    for sign in (-1, 1):
        for i in range(3):
            s.box(
                (0.661 + 0.028 * sign, 0.178 + 0.265 * i, -4.61 + sign * 0.94),
                (5.874 - 0.434 * i, 0.263, 0.236),
                oak if i % 2 else wood,
                0.009,
            )
        s.link(
            (0.824, 0.39, -4.47 + sign * 0.94), (1.711, 1.426, -4.47 + sign * 0.593), 0.066, wood
        )
    # The suspended block and pulleys mark an active stone workshop.
    with s.scope(
        lambda c: T(6.144 + 0.084 * sin(1.47 * c.t), 4.364 + 0.23 * c.local, -4.68) @ Y(0.327)
    ):
        s.box((0.0, 0.0, 0.0), (1.811, 1.074, 1.287), marble_block, 0.037)
        for sign in (-1, 1):
            for d in (-1, 1):
                sling = [
                    (sign * 0.534, -0.563, d * 0.684),
                    (sign * 0.534, 0.517, d * 0.684),
                    (sign * 0.524, 0.569, d * 0.659),
                    (0.0, 1.525, 0.0),
                ]
                s.pipe(sling, 0.026, timber("996c49"), 9)
            s.beam(
                (sign * 0.534, -0.577, -0.743), (sign * 0.534, -0.577, 0.743), 0.099, 0.081, wood
            )
        s.cyl((0.0, 1.589, 0.0), 0.133, 0.176, patina, X(pi / 2), n=19, b=0.081)
        for side in (-1, 1):
            s.link((0.137 * side, 1.572, 0.0), (0.137 * side, 10.0, 0.0), 0.026, oak, n=7)
            s.cyl((0.0, 1.589, side * 0.091), 0.066, 0.037, bronze("b09154"), X(pi / 2), n=17)
    crew(s, bays, marble_block)
    for x, z in ((-3.719, -2.97), (6.217, -3.417), (8.523, -4.19)):
        s.box((x, 0.489, z), (1.41, 1.061, 1.012), marble_block, 0.029, Y(-0.323))
    rng = np.random.default_rng(815)
    for i in range(7):
        x, z = rng.uniform(-1.8, 5.364, 84), rng.uniform(-4.3, -1.13, 84)
        y = rng.uniform(-0.019, 0.016, 84)
        scale = (0.027 + rng.power(0.51, 84) * 0.178)[:, None] * rng.uniform(
            [0.47, 0.31, 0.23], [1.26, 0.87, 1.06], (84, 3)
        )
        # Clear the two places where a man stands and works. The last chips
        # can scatter close to the soles, but not through the leather.
        for root in (STONE, TABLE):
            distance = np.hypot(x - root[0, 3], z - root[2, 3])
            scale *= np.where(distance < 0.526, 0.087, 1.0)[:, None]
        s.add(
            shard(932 + i, 7),
            series(np.c_[x, y, z], scale, rng.uniform(0, tau, 84)),
            tint(marble_block, rng.uniform(0.741, 1.14, 84)),
        )
    scree(s, lambda x, z: x * 0.0 - 0.016, shell, 237, 2812, 0.083, (-4.0, 11.0), (-3.0, 2.37))
    motes(s, 3879, 629, "efdecc", (0.002, 0.0123), (17.0, 8.0, 16.0), (-0.311, -0.371, 0.0), 0.379)
