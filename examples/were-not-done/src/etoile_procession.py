"""Draped allegories in high relief on the faces of the Arc de Triomphe.

Thick stone ties at the back carry the suspended details. The wing tips,
fingers, hands and handles are retained all the way to the silhouette.
Regenerate the per-vertex sky visibility using python src/etoile_procession.py.
"""

from etoile_carving import *


def raised(
    c, x, y, z, h, attitude, kind, head, stance=0, yaw=0.0, tilt=0.0, lean=0.0, az=0.0, seed=1
):
    m = T(x, y, z) @ Z(lean) @ S(h, h, h * 0.767) @ Y(az)
    c.add(human(seed, kind, head, attitude, stance, yaw, tilt), m)
    tips = []
    for j, key in enumerate(attitude):
        a, b = v(ATTITUDES[key]) * v([j * 2.0 - 1.0, 1.0, 1.0])
        tips.append(m[:3, :3] @ (b + 0.036 * unit(b - a)) + m[:3, 3])
    return (*tips, m)


def planted_pike(c, p, axis, length, up, r=0.067):
    axis = unit(v(axis))
    a, b = v(p) + up * axis, v(p) + (up - length) * axis
    c.wire([a, b], [r * 0.71, r], 8)
    q = turn(a, a + axis)
    c.add(
        lathe(
            [
                (0.046, -0.101),
                (0.098, -0.06),
                (0.081, 0.0),
                (0.143, 0.131),
                (0.107, 0.231),
                (0.06, 0.377),
                (0.0, 0.551),
            ],
            8,
        ),
        q,
    )


def wreath(c, m):
    c.add(rim(0.093, 25, 5), m @ X(pi * 0.5))
    for j in range(22):
        for side in (-1, 1):
            c.add(
                ball(7, 4),
                m
                @ Z(tau * j / 22)
                @ T(0.0, 1.0 + side * 0.089, 0.0)
                @ Z(0.721 * side)
                @ S(0.229, 0.106, 0.114),
            )


def ribbon_tie(c, pts, w, delta=0.0):
    # Receding soft folds underneath each group, cut to a scalloped edge.
    grid = np.linspace(0.0, 1.0, 38)
    curve = CubicSpline(np.linspace(0.0, 1.0, len(pts)), v(pts), axis=0)(grid)
    dx = np.gradient(curve[:, 0])
    dy = np.gradient(curve[:, 1])
    width = PchipInterpolator(np.linspace(0.0, 1.0, len(w)), v(w))(grid)
    n = unit(np.column_stack([-dy, dx, np.zeros_like(dx)]))
    a = np.linspace(-1.0, 1.0, 19)[:, None]
    u = grid[None, :]
    along = a * (width[None, :] + 0.11 * np.sin(18.71 * u + delta) * np.sin(pi * u))
    vertex = curve[None, ...] + along[..., None] * n[None, ...]
    vertex[..., 2] += width[None, :] * (
        0.174 * np.cos(8.151 * a - 1.773 * u + delta)
        + 0.087 * np.cos(16.177 * a + 2.73 * u + delta)
    )
    c.add(surface(*vertex.transpose(2, 0, 1)))
    for i in [0, -1]:
        c.wire(vertex[i], np.sin(grid * pi) ** 0.611 * 0.079 + 0.009, 6)


def seat(c, right):
    # Three dimensional links between the cliff and the actors, tapering
    # towards the top and the ragged outer edge of the composition.
    rng = np.random.default_rng(116 + (1 if right else 0))
    prof = v(
        [
            (0.0, 2.911),
            (0.71, 3.073),
            (1.72, 3.44),
            (4.97, 3.712),
            (7.17, 3.051),
            (10.88, 2.792),
            (11.791, 1.917),
            (12.338, 0.527),
        ]
    )
    y = np.linspace(0.0, 12.338, 70)[:, None]
    x = np.linspace(-1.0, 1.0, 52)[None, :]
    f = 1.0 - x * x
    sway = 0.283 * np.cos(y * 1.973) + 0.159 * np.cos(y * 4.113)
    w = PchipInterpolator(prof[:, 0], prof[:, 1])(y)
    z = (
        f**0.34
        * (1.021 + 0.211 * np.sin(6.441 * x + 2.013 * y) + 0.147 * np.sin(19.877 * x + 1.294 * y))
        - 0.217
    )
    c.add(surface(x * (w + sway), y, z))
    for j in range(24):
        x = rng.uniform(-2.87, 2.87)
        c.bead(
            (x, 0.141 + rng.uniform(0.0, 0.132), rng.uniform(0.19, 1.79)),
            (rng.uniform(0.281, 0.753), rng.uniform(0.171, 0.343), rng.uniform(0.273, 0.597)),
            X(rng.uniform(-0.51, 0.33)) @ Y(rng.uniform(-1.0, 1.0)) @ Z(rng.uniform(-0.419, 0.48)),
            8,
            5,
        )
    c.add(cube(0.041, 1), T(0.0, 0.057, 1.094) @ S(6.789, 0.281, 2.717))
    for j in range(13):
        x = (j - 6) * 0.474
        c.add(
            cube(0.161, 1),
            T(x, 0.139 + rng.uniform(-0.041, 0.057), 1.729)
            @ Y(0.287 * sin(3.43 * j))
            @ S(0.779, 0.278, 1.354),
        )


def departure():
    c = Studio()
    seat(c, True)
    # Reverse diagonals, with the banners and pikes falling under the wings.
    pennant(c, T(-2.591, 6.871, 0.331) @ Z(0.224) @ S(4.611, 3.923, 1.857))
    pennant(c, T(3.553, 8.173, 0.483) @ Z(-0.071) @ S(-4.311, 2.697, 1.913))
    for q, r in [
        ((-3.271, 6.081, 0.371), (-0.39, 1.0, -0.01)),
        ((-2.174, 7.292, 0.387), (-0.397, 1.0, 0.017)),
        ((-2.298, 6.441, 0.774), (-0.253, 1.0, 0.063)),
    ]:
        planted_pike(c, q, r, 5.291, 3.517)
    ribbon_tie(
        c,
        [
            (-2.686, 2.731, 0.367),
            (-2.913, 5.73, 0.917),
            (-1.811, 8.73, 1.014),
            (1.413, 6.334, 0.849),
            (3.477, 7.557, 0.417),
            (3.357, 9.127, 0.211),
        ],
        [0.417, 1.013, 1.016, 1.423, 0.69, 0.11],
        1.317,
    )
    # Guardian. Her upper arm disappears into great feathered pinions.
    triumph_wing(c, T(0.811, 9.751, 0.689) @ Z(-0.317) @ S(1.09, 0.881, 1.0))
    triumph_wing(c, T(-0.469, 9.877, 0.871) @ Z(0.071) @ S(-0.933, 0.851, 1.0))
    ribbon_tie(
        c,
        [
            (-2.41, 6.084, 0.51),
            (-1.731, 6.811, 1.213),
            (0.167, 7.393, 1.415),
            (2.291, 6.911, 1.281),
            (3.643, 7.721, 0.633),
            (3.773, 8.611, 0.157),
        ],
        [0.431, 0.861, 0.953, 0.513, 0.281, 0.111],
    )
    left, _, _ = raised(
        c, 0.471, 5.418, 1.479, 6.259, ("sword", "palm"), 0, 2, 1, -0.401, 0.136, 0.041, -0.027, 3
    )
    v0 = left + v([0.048, 0.181, 0.0])
    blade(c, v0, v0 + v([-1.911, 0.373, -0.119]), 0.114)
    # Loose fall of material on the right, one edge crossing the waist.
    ribbon_tie(
        c,
        [
            (0.434, 9.116, 1.769),
            (0.256, 7.561, 2.084),
            (1.891, 6.741, 1.771),
            (3.406, 7.009, 1.153),
            (3.938, 7.913, 0.314),
        ],
        [0.131, 0.722, 0.691, 0.387, 0.03],
        0.531,
    )
    # The outer guard braces the shield. The second row stands on higher ground.
    _, right, _ = raised(
        c, 2.446, 0.313, 0.842, 5.773, ("hold", "shield"), 0, 1, 1, -0.121, 0.094, -0.043, -0.313, 2
    )
    buckler(c, T(right - v([0.0, 0.0, 0.291])) @ Y(0.563) @ X(-0.211), 1.344)
    raised(
        c, 1.568, 1.322, 0.753, 5.28, ("fold", "touch"), 1, 3, 1, -0.517, 0.121, -0.061, 0.124, 7
    )
    left, _, _ = raised(
        c, -2.16, 0.877, 0.691, 5.626, ("standard", "hold"), 0, 1, 4, 0.78, -0.19, 0.079, 0.551, 3
    )
    planted_pike(c, left, (-0.201, 1.0, -0.084), 7.117, 5.49)
    left, _, _ = raised(
        c, -2.437, 0.143, 1.218, 5.377, ("hang", "palm"), 1, 4, 0, 0.544, -0.217, 0.129, 0.143, 3
    )
    blade(c, left + v([-0.171, 0.136, 0.0]), left + v([-0.951, 0.731, 0.0]), 0.107)
    # Body advancing to the left, right leg and projecting shield forward.
    left, right, m = raised(
        c, -0.353, 0.117, 1.937, 6.596, ("call", "touch"), 1, 0, 2, -0.493, -0.094, 0.069, -0.111, 2
    )
    c.add(face(1), T(left) @ Z(0.55) @ Y(-1.511) @ X(0.33) @ S(6.69))
    buckler(c, T(-0.629, 1.56, 0.669) @ Y(-0.33) @ X(0.116), 1.519)
    a, b, _ = raised(
        c, 0.976, 0.081, 1.687, 5.192, ("fold", "touch"), 1, 4, 2, -0.41, -0.49, -0.13, -0.101, 4
    )
    blade(c, b + v([0.204, -0.129, 0.076]), b + v([1.397, -1.043, 0.0]), 0.109)
    # A shield behind the left foot stops short of the plinth.
    buckler(c, T(-1.417, 1.348, 0.971) @ Y(0.117) @ X(0.213), 1.187)
    c.bead((2.3, 0.129, 2.03), (0.913, 0.231, 0.517), n=9, h=6)
    return c.cast()


def triumph():
    c = Studio()
    seat(c, False)
    # A standard, the upper fronds and a folded cloth behind the herald.
    pennant(c, T(-2.83, 6.37, 0.317) @ Z(0.177) @ S(5.41, 4.212, 1.731))
    pennant(c, T(3.471, 7.167, 0.513) @ Z(-0.217) @ S(-4.92, 2.876, 1.771))
    buckler(c, T(1.387, 9.544, 0.481) @ X(-0.319) @ Y(0.439), 1.737)
    for k in range(6):
        palm(c, T(0.377, 9.277, 0.463) @ Z((k - 2.5) * 0.331 + 0.371) @ S(2.891 + 0.207 * sin(k)))
    ribbon_tie(
        c,
        [
            (-2.477, 5.763, 0.331),
            (-2.846, 7.966, 0.631),
            (-1.777, 6.53, 1.493),
            (0.437, 7.27, 1.446),
            (1.876, 8.721, 1.167),
            (3.252, 8.363, 0.663),
        ],
        [0.19, 0.61, 0.983, 1.153, 0.671, 0.123],
    )
    # Wing and flying herald. The long trumpet stretches across the front.
    triumph_wing(c, T(0.077, 10.497, 0.839) @ Z(1.723) @ S(1.0, 0.931, 1.131))
    triumph_wing(c, T(0.753, 10.213, 0.63) @ Z(0.932) @ S(1.0, 0.846, 0.937))
    _, right, herald = raised(
        c, -2.487, 5.864, 1.276, 6.18, ("lyre", "touch"), 0, 2, 4, -1.671, -0.001, -0.483, -0.047, 4
    )
    mouth = herald[:3, :3] @ v([-0.059, 0.883, 0.029]) + herald[:3, 3]
    trumpet(c, turn(mouth, mouth + v([-1.0, 0.053, 0.076])) @ S(3.537))
    planted_pike(c, right, (-0.859, 1.0, -0.036), 5.029, 3.41)
    ribbon_tie(
        c,
        [
            (-3.69, 6.131, 0.481),
            (-2.653, 7.714, 1.544),
            (-1.523, 7.07, 1.816),
            (0.21, 8.406, 1.889),
            (0.071, 9.481, 1.411),
        ],
        [0.071, 0.727, 0.946, 0.617, 0.131],
        0.331,
    )
    # Behind the central orator a scribe and kneeling captive.
    l, _, _ = raised(
        c, -2.714, 0.217, 0.767, 5.891, ("touch", "fold"), 0, 4, 4, -0.413, 0.591, -0.04, -0.58, 1
    )
    c.add(
        cube(0.023, 1), T(l) @ T(0.311, 0.017, 0.031) @ Z(0.337) @ Y(0.877) @ S(1.21, 1.384, 0.176)
    )
    raised(
        c, 2.791, 0.159, 0.776, 4.377, ("hold", "shield"), 2, 3, 3, 0.711, 0.516, -0.131, 0.516, 4
    )
    l, r, _ = raised(
        c, 1.797, 0.037, 1.491, 6.456, ("laurel", "hang"), 0, 2, 1, -0.314, -0.067, 0.006, 0.193, 6
    )
    wreath(c, T(l) @ T(-0.611, 0.0, 0.0) @ X(1.141) @ S(0.617))
    palm(c, T(r) @ Z(0.111) @ S(4.241))
    # A fall of cloth between a kneeling figure and the speaker's sandals.
    ribbon_tie(
        c,
        [
            (2.451, 1.417, 0.433),
            (0.647, 0.883, 1.271),
            (-1.873, 1.261, 1.311),
            (-3.237, 2.272, 0.663),
            (-3.786, 3.271, 0.351),
        ],
        [0.231, 0.817, 0.853, 0.573, 0.071],
        1.127,
    )
    l, r, m = raised(
        c, -0.133, 0.317, 1.741, 7.191, ("staff", "hold"), 0, 4, 1, -0.061, 0.061, 0.041, 0.119, 5
    )
    c.wire([r + v([0.25, -2.911, 0.0]), r + v([-0.126, 1.141, -0.117])], 0.091)
    c.bead(r + v([-0.126, 1.141, -0.117]), (0.176, 0.181, 0.167))
    wreath(c, T(l) @ T(0.101, -0.241, 0.07) @ X(0.871) @ S(0.47))
    raised(
        c, -2.303, 0.139, 1.771, 4.214, ("shield", "fold"), 2, 2, 3, 0.617, 0.58, 0.181, 0.671, 4
    )
    return c.cast()


ARCHIVE = ASSETS / "etoile-procession.npz"


def reduce_shape(model, target):
    """Preserve silhouettes and accessibility of the most exposed surfaces."""
    from scipy.spatial import cKDTree
    import fast_simplification as simplify

    p, f = simplify.simplify(
        model.data[:, :3].copy(), model.indices.astype("i"), target_count=target
    )
    # A thin closed fold can collapse to two coincident, opposite triangles.
    # Their averaged normal vanishes, causing brief overexposed pixels.
    # Retain just one side (all stone surfaces use two-sided shading).
    _, first = np.unique(np.sort(f, axis=1), axis=0, return_index=True)
    q = Shape(p, f[np.sort(first)])
    index = cKDTree(model.data[:, :3]).query(p)[1]
    q.data[:, 8] = model.data[index, 8]
    bad = norm(q.data[:, 3:6])[:, 0] < 0.061
    q.data[bad, 3:6] = model.data[index[bad], 3:6]
    return q


def cast_archive():
    # One common scale also works for the closer shields and spandrels.
    from carve import Bake

    b = Bake()
    arrays = {}
    for i, make in enumerate((triumph, departure)):
        model = make()
        # Bake with a full-width limestone bed directly behind each casting.
        joined = join(model, cube(0.0).place(T(0.0, 6.0, -1.0) @ S(19.0, 19.0, 2.0)))
        visibility = b.ao(joined.place(S(1.0 / 18.0) @ T(0.0, -6.5, -1.0)))
        model.data[:, 8] = visibility[: len(model.data)]
        print(make.__name__, len(model.indices), flush=True)
        for level, target in enumerate((0, 56731)):
            q = reduce_shape(model, target) if target else model
            key = f"m{i}_{level}_"
            arrays[key + "p"] = np.rint((q.data[:, :3] - v([0.0, 6.0, 0.0])) * 3771.0).astype("<i2")
            arrays[key + "n"] = np.rint(q.data[:, 3:6] * 127.0).astype("i1")
            arrays[key + "a"] = np.rint(q.data[:, 8] * 255.0).astype("u1")
            arrays[key + "f"] = np.diff(q.indices.reshape(-1).astype("<i4"), prepend=0).astype(
                "<i4"
            )
    np.savez_compressed(ARCHIVE, **arrays)


@lru_cache(None)
def procession(right, level=0):
    # Signed deltas keep even the close casting under the size of the scan
    # already used for the helmets. Positions are accurate to ±0.14 mm.
    key = f"m{int(right)}_{min(level, 1)}_"
    with np.load(ARCHIVE) as a:
        p = v(a[key + "p"]) / 3771.0 + v([0.0, 6.0, 0.0])
        n = v(a[key + "n"]) / 127.0
        ambient = v(a[key + "a"]) / 255.0
        faces = np.cumsum(a[key + "f"], dtype="<i4")
    return Shape(p, faces, n, ambient=ambient)


if __name__ == "__main__":
    cast_archive()
