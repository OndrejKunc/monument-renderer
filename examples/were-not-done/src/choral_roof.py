"""Cable stayed, saddle-shaped roof with an independently lit inner edge."""

from choral_bowl import *

CANOPY = mat("9fa7ad", 0.181, 0.571, 0.0, 0.051, 356)
SHADE = mat("637080", 0.137, 0.573, 0.0, 0.027, 356, 1.0)
NIGHT = mat("172b47", 0.447, 0.461, 0.0, 0.087, 354, 2.0)
INNER = 64.731
OUTER = 84.371
BAYS = 128


def edge(u):
    return 41.73 + 0.771 * np.cos(tau * 4.0 * u) + 0.473 * np.cos(tau * 2.0 * u)


def height(u, x):
    return (
        edge(u)
        - 0.91 * np.sin(pi * x)
        + x * (2.717 - 3.417 * np.cos(2.0 * tau * u))
        + 0.591 * np.sin(pi * x) * np.sin(4.0 * tau * u)
    )


def line_grid(pts, r=0.043, sides=5):
    """Multiple tubes with a continuously transported frame; no cards."""
    p = v(pts)
    tangent = unit(np.gradient(p, axis=1))
    side = unit(np.cross(tangent, v([0.0, 1.0, 0.0])))
    over = np.cross(tangent, side)
    a = np.linspace(0.0, tau, sides, endpoint=False)[None, None, :, None]
    n = side[:, :, None] * np.cos(a) + over[:, :, None] * np.sin(a)
    q = p[:, :, None] + n * v(r).reshape(1, -1, 1, 1)
    ix = gridcols(sides, p.shape[1], True)
    f = np.arange(len(p))[:, None, None] * (sides * p.shape[1]) + ix[None]
    return Shape(q, f, n)


def beam_rows(s, a, b, radius, paint, n=6):
    a, b = np.broadcast_arrays(v(a), v(b))
    d = (b - a).reshape(-1, 3)
    y = unit(d)
    x = unit(np.cross(y, np.where(abs(y[:, 1:2]) > 0.871, v([0.0, 0.0, 1.0]), v([0.0, 1.0, 0.0]))))
    z = np.cross(x, y)
    mid = ((a + b) * 0.5).reshape(-1, 3)
    m = np.repeat(I[None], len(mid), axis=0)
    m[:, :3, 0] = x * radius
    m[:, :3, 1] = d
    m[:, :3, 2] = z * radius
    m[:, :3, 3] = mid
    s.add(drum(n, 0.0), m, paint)


def skin(s):
    u = np.linspace(0.0, 1.0, BAYS * 9 + 1)[None, :]
    fraction = np.linspace(0.0, 1.0, 19)[:, None]
    y = height(u, fraction)
    span = np.sin(tau * 0.5 * BAYS * u) ** 2
    sag = (0.21 + 0.53 * np.sin(pi * fraction)) * span
    dip = 0.029 * np.sin(tau * BAYS * u * 3.0) * np.sin(2.1 * pi * fraction)
    r = INNER + (OUTER - INNER) * fraction
    p, _ = loop(u, r, y - sag + dip)
    s.add(
        surface(
            *np.moveaxis(p, -1, 0), uv=np.stack(np.broadcast_arrays(u * BAYS, fraction), axis=-1)
        ),
        I,
        CANOPY,
    )
    # A scalloped translucent skirt closes the facade behind the upper seats.
    h = np.linspace(0.0, 1.0, 9)[:, None]
    p, _ = loop(
        u,
        OUTER + 0.73 * np.sin(pi * h) - 0.171 * span,
        height(u, 1.0) * (1.0 - h) + 31.417 * h - 0.113 * span,
    )
    s.add(
        surface(*np.moveaxis(p, -1, 0), uv=np.stack(np.broadcast_arrays(u * BAYS, h), axis=-1)),
        I,
        SHADE,
    )


def trusses(s):
    u = (np.arange(BAYS) / BAYS)[:, None]
    x = np.linspace(0.0, 1.0, 13)[None, :]
    r = INNER + (OUTER - INNER) * x
    y = height(u, x)
    low = y - 1.11 - 2.13 * np.sin(x * pi) ** 1.37
    a, _ = loop(u, r, y - 0.139)
    b, _ = loop(u, r, low)
    s.add(line_grid(a, 0.131, 7), I, STEEL)
    s.add(line_grid(b, 0.113, 7), I, CABLE)
    # The raised seams seen from the overhead camera follow the same
    # curve as the inner chords. Four-bay intervals carry amber markers.
    s.add(line_grid(a + v([0.0, 0.307, 0.0]), 0.107, 6), I, STEEL)
    s.add(line_grid(a[::4] + v([0.0, 0.411, 0.0]), 0.063, 6), I, CORNICE)
    # Three dimensional truss. Two diagonals form a triangular cell,
    # transverse tie rods stiffen the long free spans.
    beam_rows(s, a[:, ::2], b[:, ::2], 0.067, FACIA)
    beam_rows(s, a[:, 1::2], b[:, ::2][:, :-1], 0.047, STEEL)
    beam_rows(s, a[:, 1::2], b[:, ::2][:, 1:], 0.057, CABLE)
    beam_rows(s, b[:, ::2], np.roll(b[:, ::2], 1, axis=0), 0.043, FACIA)
    beam_rows(s, b[:, ::2][:, :-1], np.roll(b[:, 2::2], 1, axis=0), 0.029, CABLE)
    # A pair of forked pylons at each bay, founded on the outside arcade.
    p, _ = loop(u[:, 0], OUTER + 1.71, 31.11)
    beam_rows(s, p, a[:, -1], 0.237, STEEL, 9)
    beam_rows(s, p, b[:, -3], 0.159, CABLE)
    beam_rows(s, p, np.roll(a[:, -1], 1, axis=0), 0.171, FACIA)
    # Upper and lower tension rings enclose service walkways.
    u = np.linspace(0.0, 1.0, BAYS * 5 + 1)[None, :]
    for r, y, radius, paint in (
        (INNER, 0.0, 0.31, STEEL),
        (INNER, -1.07, 0.227, CABLE),
        (INNER - 0.19, -1.43, 0.107, RIBBON),
        (INNER - 0.137, -1.617, 0.071, CORNICE),
        (INNER + 1.391, -1.39, 0.261, FACIA),
        (INNER + 1.373, -0.511, 0.067, STEEL),
        (INNER - 0.161, -0.311, 0.049, CABLE),
        (INNER - 0.139, -0.493, 0.047, CABLE),
        (INNER, 0.471, 0.131, CORNICE),
        (INNER + 0.447, 0.331, 0.117, STEEL),
        (OUTER, 0.0, 0.511, FACIA),
        (OUTER, -1.791, 0.193, CABLE),
        (OUTER - 0.49, -2.49, 0.117, CORNICE),
    ):
        p, _ = loop(u, r, height(u, float(r > 70.0)) + y)
        s.add(line_grid(p, radius, 9), I, paint)
    x = np.array([0.0, 1.0])[:, None]
    p, _ = loop(u, INNER + x * 1.41, edge(u) - 1.417)
    s.add(surface(*np.moveaxis(p, -1, 0)), I, FACIA)
    # Inner vertical fascia, with angled ribs underneath.
    p, _ = loop(u, INNER, edge(u) - 0.17 - 1.17 * x)
    s.add(surface(*np.moveaxis(p, -1, 0)), I, NIGHT)
    u = np.arange(BAYS * 2) / (BAYS * 2)
    m = stations(u, INNER, edge(u))
    dress(s, m, (0.0, -0.791, -0.091), (0.173, 1.317, 0.251), STEEL)
    dress(s, m, (0.0, -0.991, 0.611), (0.151, 0.177, 1.717), CABLE)


def lampframes():
    u = (np.arange(64) + 0.5) / 64.0
    return stations(u, INNER - 0.39, edge(u) - 2.117)


def lanterns(s):
    m = lampframes()
    # Broad banks of LEDs on adjustable trunnions. Each projector has
    # a reflector cup and a deep visor against the service lights.
    for sign in (-1, 1):
        dress(s, m, (sign * 1.617, 0.527, 0.191), (0.131, 1.317, 0.157), CABLE)
    q = m @ X(-0.427)
    dress(s, q, (0.0, 0.0, 0.0), (3.731, 1.171, 0.317), FACIA, 0.031)
    dress(s, q, (0.0, 0.0, -0.151), (3.631, 1.071, 0.147), SHADOW, 0.031)
    dress(s, q, (0.0, 0.577, -0.141), (3.913, 0.067, 0.71), CABLE)
    dress(s, q, (0.0, -0.577, -0.141), (3.913, 0.071, 0.541), STEEL)
    x, y = np.meshgrid(np.linspace(-1.543, 1.543, 11), np.linspace(-0.317, 0.317, 3))
    lamps = place(q, series(np.c_[x.ravel(), y.ravel(), x.ravel() * 0.0 - 0.239]))
    s.add(drum(8, 0.0), lamps @ X(pi / 2.0) @ S(0.137, 0.151, 0.137), STEEL)
    s.add(drum(10, 0.0), lamps @ T(z=-0.081) @ X(pi / 2.0) @ S(0.113, 0.041, 0.113), FLOOD)
    # Line-array boxes hang between the video lights. Louvres and control
    # mounts slope progressively to cover both tiers.
    u = np.arange(16) / 16.0
    m = stations(u, INNER - 0.071, edge(u) - 2.713)
    dress(s, m, (0.0, 0.827, 0.0), (0.137, 1.431, 0.187), CABLE)
    for i in range(5):
        q = m @ T(0.0, -0.371 * i, 0.051 * i * i) @ X(-0.157 * i)
        dress(s, q, (0.0, 0.0, 0.0), (1.331, 0.327, 0.731), SHADOW, 0.059)
        dress(s, q, (0.0, 0.0, -0.37), (1.217, 0.261, 0.067), CABLE)
        dress(s, q, (0.0, 0.0, -0.41), (1.113, 0.207, 0.041), SHADOW)


def roof(s):
    skin(s)
    trusses(s)
    lanterns(s)
